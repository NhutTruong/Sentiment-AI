"""
Webhook Service - Support for webhook integrations
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import requests
import json

logger = logging.getLogger(__name__)


class WebhookService:
    """Service for sending webhooks to external systems"""
    
    def __init__(self):
        self.webhooks = []  # List of registered webhooks
    
    def register_webhook(self, url: str, events: List[str], 
                        secret: Optional[str] = None) -> str:
        """
        Register a webhook URL
        
        Args:
            url: Webhook URL
            events: List of events to subscribe to (e.g., ['product.analyzed', 'alert.created'])
            secret: Optional secret for signing webhooks
        
        Returns:
            Webhook ID
        """
        webhook_id = f"wh_{datetime.now().timestamp()}"
        webhook = {
            "id": webhook_id,
            "url": url,
            "events": events,
            "secret": secret,
            "active": True,
            "created_at": datetime.now().isoformat()
        }
        self.webhooks.append(webhook)
        logger.info(f"Registered webhook {webhook_id} for {len(events)} events")
        return webhook_id
    
    def unregister_webhook(self, webhook_id: str) -> bool:
        """Unregister a webhook"""
        for i, webhook in enumerate(self.webhooks):
            if webhook["id"] == webhook_id:
                self.webhooks.pop(i)
                logger.info(f"Unregistered webhook {webhook_id}")
                return True
        return False
    
    def send_webhook(self, event: str, data: Dict[str, Any]) -> int:
        """
        Send webhook for an event
        
        Args:
            event: Event name (e.g., 'product.analyzed')
            data: Event data
        
        Returns:
            Number of webhooks sent
        """
        sent_count = 0
        
        for webhook in self.webhooks:
            if not webhook.get("active", True):
                continue
            
            if event not in webhook.get("events", []):
                continue
            
            try:
                payload = {
                    "event": event,
                    "timestamp": datetime.now().isoformat(),
                    "data": data
                }
                
                # Add signature if secret is provided
                if webhook.get("secret"):
                    import hmac
                    import hashlib
                    signature = hmac.new(
                        webhook["secret"].encode(),
                        json.dumps(payload).encode(),
                        hashlib.sha256
                    ).hexdigest()
                    payload["signature"] = signature
                
                response = requests.post(
                    webhook["url"],
                    json=payload,
                    timeout=10,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code in [200, 201, 202]:
                    sent_count += 1
                    logger.info(f"Webhook sent successfully to {webhook['url']}")
                else:
                    logger.warning(f"Webhook failed: {response.status_code} - {webhook['url']}")
            except Exception as e:
                logger.error(f"Error sending webhook to {webhook['url']}: {e}")
        
        return sent_count
    
    def trigger_product_analyzed(self, product_data: Dict[str, Any], 
                                recommendation: Optional[Dict[str, Any]] = None) -> int:
        """Trigger webhook when product is analyzed"""
        data = {
            "product": product_data,
            "recommendation": recommendation
        }
        return self.send_webhook("product.analyzed", data)
    
    def trigger_alert_created(self, alert: Dict[str, Any]) -> int:
        """Trigger webhook when alert is created"""
        return self.send_webhook("alert.created", alert)
    
    def trigger_batch_completed(self, batch_result: Dict[str, Any]) -> int:
        """Trigger webhook when batch analysis is completed"""
        return self.send_webhook("batch.completed", batch_result)
    
    def get_webhooks(self) -> List[Dict[str, Any]]:
        """Get all registered webhooks"""
        return [
            {
                "id": w["id"],
                "url": w["url"],
                "events": w["events"],
                "active": w.get("active", True),
                "created_at": w.get("created_at")
            }
            for w in self.webhooks
        ]


# Singleton instance
_webhook_service = None

def get_webhook_service() -> WebhookService:
    """Get singleton instance"""
    global _webhook_service
    if _webhook_service is None:
        _webhook_service = WebhookService()
    return _webhook_service

