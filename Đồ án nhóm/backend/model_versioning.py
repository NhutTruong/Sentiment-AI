"""
AI Model Versioning and Management
Handles model versioning, A/B testing, and performance monitoring
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from dataclasses import dataclass, asdict
from enum import Enum
import json
import os
from pathlib import Path

from backend.logging_config import get_logger

logger = get_logger(__name__)


class ModelType(str, Enum):
    """Model type enumeration"""
    SENTIMENT = "sentiment"
    TOPIC = "topic"
    KEYWORD = "keyword"
    SUMMARIZATION = "summarization"


@dataclass
class ModelVersion:
    """Model version metadata"""
    name: str
    version: str
    model_type: ModelType
    path: str
    accuracy: Optional[float] = None
    f1_score: Optional[float] = None
    created_at: Optional[datetime] = None
    is_active: bool = False
    is_default: bool = False
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        if self.created_at:
            data["created_at"] = self.created_at.isoformat()
        return data


class ModelRegistry:
    """Model registry for version management"""
    
    def __init__(self, registry_file: Optional[str] = None):
        self.registry_file = registry_file or os.path.join(
            os.path.dirname(__file__), "..", "AI_models", "model_registry.json"
        )
        self.models: Dict[str, List[ModelVersion]] = {}
        self.load_registry()
    
    def load_registry(self) -> None:
        """Load model registry from file"""
        registry_path = Path(self.registry_file)
        if registry_path.exists():
            try:
                with open(registry_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for model_type, versions in data.items():
                        self.models[model_type] = [
                            ModelVersion(**v) for v in versions
                        ]
                logger.info(f"Loaded model registry: {len(self.models)} model types")
            except Exception as e:
                logger.error(f"Failed to load model registry: {e}")
                self.models = {}
        else:
            logger.info("Model registry not found, creating new one")
            self.models = {}
    
    def save_registry(self) -> None:
        """Save model registry to file"""
        registry_path = Path(self.registry_file)
        registry_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            data = {}
            for model_type, versions in self.models.items():
                data[model_type] = [v.to_dict() for v in versions]
            
            with open(registry_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved model registry to {registry_path}")
        except Exception as e:
            logger.error(f"Failed to save model registry: {e}")
    
    def register_model(self, model: ModelVersion) -> None:
        """Register a new model version"""
        model_type = model.model_type.value
        if model_type not in self.models:
            self.models[model_type] = []
        
        # Check if version already exists
        existing = next(
            (m for m in self.models[model_type] 
             if m.name == model.name and m.version == model.version),
            None
        )
        
        if existing:
            logger.warning(f"Model {model.name} v{model.version} already exists, updating")
            index = self.models[model_type].index(existing)
            self.models[model_type][index] = model
        else:
            self.models[model_type].append(model)
        
        # If this is the default, unset others
        if model.is_default:
            for m in self.models[model_type]:
                if m.name != model.name or m.version != model.version:
                    m.is_default = False
        
        self.save_registry()
    
    def get_model(
        self, 
        model_type: ModelType, 
        name: Optional[str] = None,
        version: Optional[str] = None
    ) -> Optional[ModelVersion]:
        """Get a model by type, name, and version"""
        model_type_str = model_type.value
        if model_type_str not in self.models:
            return None
        
        models = self.models[model_type_str]
        
        # If name specified, filter by name
        if name:
            models = [m for m in models if m.name == name]
        
        # If version specified, get that version
        if version:
            return next((m for m in models if m.version == version), None)
        
        # Otherwise, get default or active
        default = next((m for m in models if m.is_default), None)
        if default:
            return default
        
        active = next((m for m in models if m.is_active), None)
        if active:
            return active
        
        # Return latest if no default/active
        if models:
            return sorted(models, key=lambda m: m.version, reverse=True)[0]
        
        return None
    
    def list_models(self, model_type: Optional[ModelType] = None) -> Dict[str, List[ModelVersion]]:
        """List all registered models"""
        if model_type:
            return {model_type.value: self.models.get(model_type.value, [])}
        return self.models.copy()
    
    def set_default(self, model_type: ModelType, name: str, version: str) -> bool:
        """Set a model as default"""
        model = self.get_model(model_type, name, version)
        if not model:
            return False
        
        # Unset other defaults
        model_type_str = model_type.value
        for m in self.models.get(model_type_str, []):
            m.is_default = (m.name == name and m.version == version)
        
        model.is_default = True
        self.save_registry()
        return True


# Global model registry instance
model_registry = ModelRegistry()


class ModelPerformanceMonitor:
    """Monitor model performance metrics"""
    
    def __init__(self):
        self.metrics: Dict[str, List[Dict[str, Any]]] = {}
    
    def record_prediction(
        self,
        model_name: str,
        model_version: str,
        prediction_time_ms: float,
        input_length: int,
        success: bool = True,
        error: Optional[str] = None
    ) -> None:
        """Record a prediction metric"""
        key = f"{model_name}:{model_version}"
        if key not in self.metrics:
            self.metrics[key] = []
        
        self.metrics[key].append({
            "timestamp": datetime.utcnow().isoformat(),
            "prediction_time_ms": prediction_time_ms,
            "input_length": input_length,
            "success": success,
            "error": error
        })
        
        # Keep only last 1000 records per model
        if len(self.metrics[key]) > 1000:
            self.metrics[key] = self.metrics[key][-1000:]
    
    def get_stats(self, model_name: str, model_version: str) -> Dict[str, Any]:
        """Get performance statistics for a model"""
        key = f"{model_name}:{model_version}"
        if key not in self.metrics or not self.metrics[key]:
            return {}
        
        records = self.metrics[key]
        successful = [r for r in records if r["success"]]
        
        if not successful:
            return {
                "total_predictions": len(records),
                "success_rate": 0.0,
                "error_rate": 1.0
            }
        
        prediction_times = [r["prediction_time_ms"] for r in successful]
        
        return {
            "total_predictions": len(records),
            "successful_predictions": len(successful),
            "failed_predictions": len(records) - len(successful),
            "success_rate": len(successful) / len(records),
            "error_rate": (len(records) - len(successful)) / len(records),
            "avg_prediction_time_ms": sum(prediction_times) / len(prediction_times),
            "min_prediction_time_ms": min(prediction_times),
            "max_prediction_time_ms": max(prediction_times),
            "p95_prediction_time_ms": sorted(prediction_times)[int(len(prediction_times) * 0.95)] if prediction_times else 0
        }


# Global performance monitor
performance_monitor = ModelPerformanceMonitor()

