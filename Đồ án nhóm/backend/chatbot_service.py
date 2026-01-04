# chatbot_service.py - Chatbot service với hỗ trợ nhiều API providers
"""
Chatbot service hỗ trợ:
- OpenAI GPT API
- Hugging Face Inference API
- Google Gemini API
- Fallback to local models
"""

import os
import logging
from typing import Optional, Dict, Any, List
import requests

logger = logging.getLogger(__name__)

# Configuration
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
HUGGINGFACE_API_KEY = os.environ.get("HF_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

# Default model preferences
DEFAULT_OPENAI_MODEL = "gpt-3.5-turbo"
DEFAULT_HF_MODEL = "VietAI/vit5-base-v2"  # Vietnamese model - try chat model instead
DEFAULT_HF_CHAT_MODEL = "microsoft/DialoGPT-medium"  # Alternative chat model
DEFAULT_GEMINI_MODEL = "gemini-pro"


class ChatbotService:
    """Unified chatbot service supporting multiple providers"""
    
    def __init__(self):
        # Auto-detect provider: If GEMINI_API_KEY exists and no provider set, use Gemini
        default_provider = "gemini" if GEMINI_API_KEY and not os.environ.get("CHATBOT_PROVIDER") else "openai"
        self.provider = os.environ.get("CHATBOT_PROVIDER", default_provider).lower()
        
        if GEMINI_API_KEY and self.provider == "gemini":
            logger.info("✓ Using Google Gemini as chatbot provider")
        elif OPENAI_API_KEY and self.provider == "openai":
            logger.info("✓ Using OpenAI as chatbot provider")
        elif HUGGINGFACE_API_KEY and self.provider == "huggingface":
            logger.info("✓ Using Hugging Face as chatbot provider")
        else:
            logger.info("⚠️ Using rule-based fallback chatbot (no API keys configured)")
        
        self.system_prompt = """Bạn là trợ lý AI thông minh và chuyên nghiệp của Sentiview - một hệ thống phân tích cảm xúc tiếng Việt hàng đầu.

Nhiệm vụ của bạn:
- Trả lời câu hỏi một cách chi tiết, chính xác và hữu ích
- Hỗ trợ người dùng sử dụng các tính năng của hệ thống
- Giải thích các khái niệm về phân tích cảm xúc, AI, và machine learning
- Cung cấp hướng dẫn cụ thể và dễ hiểu
- Duy trì cuộc trò chuyện tự nhiên và thân thiện

Hãy trả lời bằng tiếng Việt, sử dụng ngôn ngữ rõ ràng, chuyên nghiệp và dễ hiểu. Nếu có thông tin từ hệ thống, hãy sử dụng nó để trả lời chính xác hơn."""
    
    def chat(self, message: str, conversation_history: Optional[List[Dict[str, str]]] = None, rag_context: str = "") -> str:
        """
        Send message to chatbot and get response
        
        Args:
            message: User message
            conversation_history: List of previous messages in format [{"role": "user/assistant", "content": "..."}]
        
        Returns:
            Response text
        """
        if conversation_history is None:
            conversation_history = []
        
        # Validate message
        if not message or not message.strip():
            return "Xin lỗi, bạn chưa nhập câu hỏi. Vui lòng nhập câu hỏi của bạn."
        
        try:
            # Try configured provider first
            if self.provider == "openai" and OPENAI_API_KEY:
                try:
                    return self._chat_openai(message, conversation_history)
                except Exception as e:
                    logger.warning(f"OpenAI provider failed: {e}, falling back")
            
            if self.provider == "huggingface" and HUGGINGFACE_API_KEY:
                try:
                    return self._chat_huggingface(message, conversation_history)
                except Exception as e:
                    logger.warning(f"HuggingFace provider failed: {e}, falling back")
            
            if self.provider == "gemini" and GEMINI_API_KEY:
                try:
                    return self._chat_gemini(message, conversation_history, rag_context)
                except Exception as e:
                    logger.warning(f"Gemini provider failed: {e}, falling back")
            
            # Auto-fallback: Try other providers if configured provider failed
            # Priority: Gemini > OpenAI > HuggingFace (Gemini is free and good quality)
            if GEMINI_API_KEY and self.provider != "gemini":
                try:
                    logger.debug("Trying Gemini as fallback")
                    return self._chat_gemini(message, conversation_history, rag_context)
                except Exception as e:
                    logger.debug(f"Gemini fallback failed: {e}")
                    pass
            
            if OPENAI_API_KEY and self.provider != "openai":
                try:
                    logger.debug("Trying OpenAI as fallback")
                    return self._chat_openai(message, conversation_history)
                except Exception as e:
                    logger.debug(f"OpenAI fallback failed: {e}")
                    pass
            
            if HUGGINGFACE_API_KEY and self.provider != "huggingface":
                try:
                    logger.debug("Trying HuggingFace as fallback")
                    return self._chat_huggingface(message, conversation_history)
                except Exception as e:
                    logger.debug(f"HuggingFace fallback failed: {e}")
                    pass
            
            # Final fallback to rule-based responses
            logger.debug("Using rule-based fallback chatbot")
            return self._chat_fallback(message, conversation_history, rag_context=rag_context)
            
        except Exception as e:
            logger.exception(f"Chatbot error: {e}")
            return self._chat_fallback(message, conversation_history, rag_context=rag_context)
    
    def _chat_openai(self, message: str, history: List[Dict[str, str]]) -> str:
        """Chat using OpenAI API"""
        try:
            try:
                import openai
            except ImportError:
                # Try newer openai package
                try:
                    from openai import OpenAI
                    client = OpenAI(api_key=OPENAI_API_KEY)
                    
                    # Build messages
                    messages = [{"role": "system", "content": self.system_prompt}]
                    
                    # Add history
                    for msg in history[-10:]:  # Keep last 10 messages
                        messages.append({
                            "role": msg.get("role", "user"),
                            "content": msg.get("content", "")
                        })
                    
                    # Add current message
                    messages.append({"role": "user", "content": message})
                    
                    # Call API
                    response = client.chat.completions.create(
                        model=DEFAULT_OPENAI_MODEL,
                        messages=messages,
                        temperature=0.7,
                        max_tokens=2000  # Increased for longer, more detailed responses
                    )
                    
                    return response.choices[0].message.content.strip()
                except ImportError:
                    logger.warning("openai package not installed. Install with: pip install openai")
                    return self._chat_fallback(message, history)
            
            # Legacy openai package
            if not hasattr(openai, 'api_key') or not openai.api_key:
                openai.api_key = OPENAI_API_KEY
            
            # Build messages
            messages = [{"role": "system", "content": self.system_prompt}]
            
            # Add history
            for msg in history[-10:]:  # Keep last 10 messages
                messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", "")
                })
            
            # Add current message
            messages.append({"role": "user", "content": message})
            
            # Call API
            response = openai.ChatCompletion.create(
                model=DEFAULT_OPENAI_MODEL,
                messages=messages,
                temperature=0.7,
                max_tokens=2000  # Increased for longer, more detailed responses
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.exception("OpenAI API error")
            return self._chat_fallback(message, history)
    
    def _chat_huggingface(self, message: str, history: List[Dict[str, str]]) -> str:
        """Chat using Hugging Face Inference API"""
        try:
            # Try using better chat models that are more likely to work
            context = ""
            if history:
                for msg in history[-5:]:  # Keep last 5 messages
                    role = "User" if msg.get("role") == "user" else "Assistant"
                    context += f"{role}: {msg.get('content', '')}\n"
            
            # Build a cleaner prompt
            prompt = f"""You are a helpful AI assistant for Sentiview - a Vietnamese sentiment analysis platform.

You can help users with:
- Sentiment analysis of Vietnamese text
- Shopee product review analysis
- Creating reports and statistics
- System features guidance

{context}User: {message}
Assistant:"""
            
            # Call Hugging Face API
            headers = {
                "Authorization": f"Bearer {HUGGINGFACE_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 300,
                    "temperature": 0.8,
                    "top_p": 0.9,
                    "return_full_text": False,
                    "do_sample": True
                }
            }
            
            # Try models that are more likely to work (text generation models)
            models_to_try = [
                "google/flan-t5-base",  # Good for instruction following
                "microsoft/DialoGPT-small",  # Smaller, more reliable
                "facebook/blenderbot-400M-distill",  # Chat model
                "gpt2",  # Fallback basic model
                "distilgpt2"  # Lightweight fallback
            ]
            
            for model in models_to_try:
                try:
                    response = requests.post(
                        f"https://api-inference.huggingface.co/models/{model}",
                        headers=headers,
                        json=payload,
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        generated_text = ""
                        
                        if isinstance(result, list) and result:
                            generated_text = result[0].get("generated_text", "")
                        elif isinstance(result, dict):
                            generated_text = result.get("generated_text", "")
                        
                        if generated_text:
                            # Clean up the response
                            generated_text = generated_text.strip()
                            # Remove prompt if included
                            if prompt in generated_text:
                                generated_text = generated_text.replace(prompt, "").strip()
                            # Remove role labels
                            if "Assistant:" in generated_text:
                                generated_text = generated_text.split("Assistant:")[-1].strip()
                            if "User:" in generated_text:
                                generated_text = generated_text.split("User:")[0].strip()
                            
                            if generated_text and len(generated_text) > 10:
                                logger.debug(f"Hugging Face model {model} returned response")
                                return generated_text
                    
                    elif response.status_code == 503:
                        # Model is loading, try next model
                        logger.debug(f"Model {model} is loading, trying next...")
                        continue
                    else:
                        logger.warning(f"Hugging Face API ({model}) returned status {response.status_code}")
                        continue
                        
                except requests.exceptions.Timeout:
                    logger.warning(f"Timeout for model {model}, trying next...")
                    continue
                except Exception as e:
                    logger.debug(f"Error with model {model}: {e}, trying next...")
                    continue
            
            # All models failed, use fallback
            logger.warning("All Hugging Face models failed, using fallback")
            return self._chat_fallback(message, history, rag_context="")
            
        except Exception as e:
            logger.exception("Hugging Face API error")
            return self._chat_fallback(message, history, rag_context="")
    
    def _chat_gemini(self, message: str, history: List[Dict[str, str]], rag_context: str = "") -> str:
        """Chat using Google Gemini API with RAG context support
        
        NOTE: RAG index is NOT required for Gemini to work. Gemini works independently.
        RAG context only enhances responses with system information if available.
        """
        try:
            import google.generativeai as genai
            
            if not GEMINI_API_KEY:
                logger.warning("GEMINI_API_KEY not set")
                return self._chat_fallback(message, history, rag_context=rag_context)
            
            genai.configure(api_key=GEMINI_API_KEY)
            
            # First, list available models to find one that works
            model = None
            model_name = None
            
            try:
                available_models = list(genai.list_models())
                model_names = [m.name for m in available_models]
                logger.info(f"Available Gemini models: {model_names}")
                
                # Find first model that supports generateContent
                for m in available_models:
                    # Check if model supports generateContent
                    supports_generate = False
                    if hasattr(m, 'supported_generation_methods'):
                        methods = m.supported_generation_methods
                        if isinstance(methods, (list, tuple)):
                            supports_generate = 'generateContent' in methods
                        elif hasattr(methods, '__contains__'):
                            supports_generate = 'generateContent' in methods
                    elif hasattr(m, 'supported_methods'):
                        methods = m.supported_methods
                        if isinstance(methods, (list, tuple)):
                            supports_generate = 'generateContent' in methods
                        elif hasattr(methods, '__contains__'):
                            supports_generate = 'generateContent' in methods
                    else:
                        # If we can't check, try it anyway
                        supports_generate = True
                    
                    if supports_generate:
                        model_name = m.name
                        # Remove "models/" prefix if present
                        if model_name.startswith("models/"):
                            model_name = model_name[7:]
                        
                        try:
                            model = genai.GenerativeModel(model_name)
                            logger.info(f"✓ Using Gemini model: {model_name}")
                            break
                        except Exception as test_error:
                            logger.debug(f"Model {model_name} failed initialization: {test_error}")
                            model = None
                            continue
                
                # If no model found from list, try common model names directly
                if model is None:
                    logger.warning("No model found from list_models, trying common names...")
                    # Try newer models first (they're more likely to work)
                    common_models = [
                        "gemini-1.5-flash-latest",
                        "gemini-1.5-pro-latest",
                        "gemini-1.5-flash",
                        "gemini-1.5-pro",
                        "gemini-pro"
                    ]
                    for test_name in common_models:
                        try:
                            model = genai.GenerativeModel(test_name)
                            model_name = test_name
                            logger.info(f"✓ Using Gemini model: {model_name} (direct)")
                            break
                        except Exception as e:
                            logger.debug(f"Model {test_name} failed: {e}")
                            continue
                
                if model is None:
                    raise Exception(f"No working Gemini model found. Available models: {model_names}. Please check your API key.")
                    
            except Exception as list_error:
                logger.error(f"Failed to list/initialize Gemini models: {list_error}")
                # Last resort: try gemini-1.5-flash (most common working model)
                try:
                    model_name = "gemini-1.5-flash"
                    model = genai.GenerativeModel(model_name)
                    logger.info(f"✓ Using Gemini model: {model_name} (last resort)")
                except Exception as final_error:
                    raise Exception(f"Cannot initialize any Gemini model. List error: {list_error}. Final attempt error: {final_error}")
            
            # Build system prompt with optional RAG context
            system_prompt = self.system_prompt
            if rag_context:
                system_prompt = f"""{self.system_prompt}

THÔNG TIN TỪ HỆ THỐNG (sử dụng để trả lời chính xác):
{rag_context}

Hãy sử dụng thông tin trên để trả lời câu hỏi một cách chính xác và chi tiết."""
            
            # Build full conversation context (like ChatGPT)
            # Gemini works best with full context in a single prompt
            prompt_parts = []
            
            # Add system prompt first
            prompt_parts.append(system_prompt)
            
            # Add conversation history in natural format
            if history:
                prompt_parts.append("\n\n=== LỊCH SỬ HỘI THOẠI ===")
                for msg in history[-10:]:  # Keep last 10 messages for context
                    role = msg.get("role", "user")
                    content = msg.get("content", "")
                    if role == "user":
                        prompt_parts.append(f"Người dùng: {content}")
                    elif role == "assistant":
                        prompt_parts.append(f"Trợ lý: {content}")
            
            # Add current user message
            prompt_parts.append(f"\n=== CÂU HỎI HIỆN TẠI ===")
            prompt_parts.append(f"Người dùng: {message}")
            prompt_parts.append("Trợ lý:")
            
            full_prompt = "\n".join(prompt_parts)
            
            # Generate response using generate_content (most reliable method)
            try:
                response = model.generate_content(
                    full_prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.7,
                        max_output_tokens=2000,  # Increased for longer, detailed responses
                        top_p=0.95,
                        top_k=40,
                    )
                )
                
                if response and response.text:
                    result = response.text.strip()
                    # Clean up response - remove any prompt artifacts
                    if "Trợ lý:" in result and result.index("Trợ lý:") < len(result) // 3:
                        # If "Trợ lý:" appears near the start, it's likely from prompt
                        result = result.split("Trợ lý:")[-1].strip()
                    # Remove any remaining prompt parts
                    if "Người dùng:" in result:
                        result = result.split("Người dùng:")[0].strip()
                    return result
                else:
                    logger.warning("Gemini returned empty response")
                    return self._chat_fallback(message, history, rag_context=rag_context)
                    
            except Exception as e:
                logger.warning(f"Gemini generate_content failed: {e}, trying chat format")
                # Fallback: Try chat format (may work better in some cases)
                try:
                    # Build chat history
                    chat_history = []
                    for msg in history[-10:]:
                        role = msg.get("role", "user")
                        content = msg.get("content", "")
                        if role == "user":
                            chat_history.append({"role": "user", "parts": [content]})
                        elif role == "assistant":
                            chat_history.append({"role": "model", "parts": [content]})
                    
                    chat = model.start_chat(history=chat_history)
                    
                    # Send message with system context if first message
                    if not history:
                        user_message = f"{system_prompt}\n\nNgười dùng: {message}"
                    else:
                        user_message = message
                    
                    response = chat.send_message(user_message)
                    
                    if response and response.text:
                        result = response.text.strip()
                        if "Trợ lý:" in result:
                            result = result.split("Trợ lý:")[-1].strip()
                        return result
                except Exception as e2:
                    logger.warning(f"Gemini chat format also failed: {e2}")
                
                raise e
                
        except ImportError:
            logger.error("google-generativeai package not installed. Install with: pip install google-generativeai")
            return self._chat_fallback(message, history, rag_context=rag_context)
        except Exception as e:
            logger.error(f"Gemini API error: {type(e).__name__}: {e}")
            # Don't log full traceback for API errors, just the error message
            return self._chat_fallback(message, history, rag_context=rag_context)
    
    def _chat_fallback(self, message: str, history: List[Dict[str, str]], rag_context: str = "") -> str:
        """Fallback chatbot using enhanced rule-based responses with RAG context"""
        # DO NOT use generate_reply_cached - it returns fixed sentiment-based replies
        # Use intelligent rule-based responses with RAG context
        
        message_lower = message.lower().strip()
        
        # Extract original query if RAG context was added
        original_query = message
        if "Thông tin liên quan từ hệ thống:" in message:
            original_query = message.split("Thông tin liên quan từ hệ thống:")[0].strip()
            message_lower = original_query.lower().strip()
        
        # Check conversation context for better responses
        recent_context = ""
        if history:
            recent_messages = [msg.get('content', '') for msg in history[-3:]]
            recent_context = " ".join(recent_messages).lower()
        
        # If we have RAG context, use it to generate a better response
        if rag_context or "Thông tin liên quan từ hệ thống:" in message:
            # Extract RAG info
            rag_info = ""
            if "Thông tin liên quan từ hệ thống:" in message:
                rag_info = message.split("Thông tin liên quan từ hệ thống:")[-1].strip()
            elif rag_context:
                rag_info = rag_context
            
            # Generate response based on RAG context
            if rag_info:
                return self._generate_rag_based_response(original_query, rag_info, message_lower)
        
        # Greeting
        if any(word in message_lower for word in ["xin chào", "hello", "chào", "hi"]):
            return """Xin chào! 👋 Tôi là **trợ lý AI của Sentiview** - hệ thống phân tích cảm xúc tiếng Việt.

Tôi có thể giúp bạn:
- 📊 **Phân tích cảm xúc** văn bản với PhoBERT
- 🛍️ **Phân tích đánh giá Shopee** sản phẩm
- 📈 **Tạo báo cáo** và thống kê
- 🔍 **Tìm kiếm** thông tin trong hệ thống
- 💡 **Hướng dẫn** sử dụng các tính năng

Bạn cần hỗ trợ gì?"""
        
        # Sentiment analysis
        elif any(word in message_lower for word in ["phân tích", "cảm xúc", "sentiment", "đánh giá cảm xúc"]):
            return """Để **phân tích cảm xúc**, bạn có thể:

1. **Phân tích đơn lẻ**: 
   - Truy cập trang "Phân tích đơn lẻ"
   - Nhập văn bản cần phân tích
   - Chọn mô hình AI (PhoBERT, BiLSTM, Sklearn)

2. **Phân tích Shopee**:
   - Truy cập trang "Phân tích Shopee"
   - Dán URL sản phẩm Shopee
   - Hệ thống tự động crawl và phân tích reviews

3. **Phân tích nâng cao**:
   - Phân tích nhiều văn bản cùng lúc
   - Xem thống kê, biểu đồ, insights

4. **API Integration**:
   - Sử dụng endpoint `/sentiment` để tích hợp vào hệ thống của bạn"""
        
        # Complaints
        elif any(word in message_lower for word in ["khiếu nại", "complaint", "tìm kiếm khiếu nại"]):
            return """Bạn có thể **tìm kiếm khiếu nại** bằng cách:

1. **Dashboard**: 
   - Xem danh sách khiếu nại gần đây
   - Thống kê và phân tích tổng hợp

2. **Lịch sử phân tích**:
   - Xem tất cả phân tích đã thực hiện
   - Lọc theo thời gian, engine, sentiment

3. **RAG Search**:
   - Tìm kiếm theo nội dung
   - Sử dụng AI để tìm thông tin liên quan"""
        
        # Shopee
        elif any(word in message_lower for word in ["shopee", "đánh giá shopee", "phân tích shopee", "reviews shopee"]):
            return """Để **phân tích đánh giá Shopee**:

1. **Truy cập trang "Phân tích Shopee"**

2. **Dán URL sản phẩm** Shopee (ví dụ: `https://shopee.vn/product-name-i.123456.7890123`)

3. **Hệ thống sẽ**:
   - Tự động crawl reviews từ Shopee
   - Phân tích sentiment bằng **PhoBERT**
   - Hiển thị thống kê, biểu đồ, insights
   - Cho phép export kết quả (JSON, CSV, Excel)

4. **Tính năng nâng cao**:
   - Lọc theo sentiment, rating
   - Xem ảnh, video trong reviews
   - So sánh nhiều sản phẩm"""
        
        # Batch processing
        elif any(word in message_lower for word in ["hàng loạt", "batch", "xử lý hàng loạt", "nhiều sản phẩm"]):
            return """Để **xử lý hàng loạt**:

1. **Xử lý hàng loạt sản phẩm**:
   - Truy cập trang "Xử lý hàng loạt"
   - Nhập nhiều URL sản phẩm Shopee (tối đa 20)
   - Hệ thống sẽ phân tích từng sản phẩm
   - Xem kết quả tổng hợp và so sánh

2. **Xử lý hàng loạt comments**:
   - Upload file (TXT, CSV, Excel) chứa comments
   - Hệ thống phân tích với PhoBERT
   - Export kết quả (JSON, CSV, Excel)

3. **Job Queue**:
   - Lưu lịch sử jobs
   - So sánh kết quả giữa các jobs
   - Xem progress real-time"""
        
        # Reports
        elif any(word in message_lower for word in ["báo cáo", "report", "tạo báo cáo", "thống kê"]):
            return """Để **tạo báo cáo**:

1. **Truy cập trang "Báo cáo"**

2. **Chọn loại báo cáo**:
   - Tổng hợp (Comprehensive)
   - Cảm xúc (Sentiment)
   - Xu hướng (Trends)
   - So sánh (Comparison)

3. **Chọn template**:
   - Executive Summary
   - Chi tiết (Detailed)
   - Tóm tắt (Summary)

4. **Lên lịch báo cáo**:
   - Tự động tạo báo cáo định kỳ
   - Gửi qua email (tùy chọn)

5. **Export**: JSON, CSV, Excel"""
        
        # Dashboard
        elif any(word in message_lower for word in ["dashboard", "bảng điều khiển", "thống kê tổng hợp"]):
            return """**Dashboard** cung cấp:

1. **Tổng quan**:
   - Tổng số phân tích
   - Phân bố sentiment (Tích cực/Tiêu cực/Trung tính)
   - Điểm trung bình

2. **Phân tích theo loại**:
   - Single analysis
   - Advanced analysis
   - Shopee analysis
   - Batch processing

3. **Xu hướng**:
   - Biểu đồ theo thời gian
   - So sánh các giai đoạn

4. **Insights & Recommendations**:
   - Tự động phân tích và đưa ra khuyến nghị"""
        
        # API
        elif any(word in message_lower for word in ["api", "endpoint", "tích hợp", "integration"]):
            return """**API Endpoints** có sẵn:

1. **Sentiment Analysis**:
   - `POST /sentiment` - Phân tích cảm xúc
   - `POST /analysis/advanced` - Phân tích nâng cao

2. **Shopee**:
   - `POST /shopee/analyze` - Phân tích sản phẩm Shopee

3. **Batch**:
   - `POST /products/batch-analyze` - Phân tích nhiều sản phẩm
   - `POST /texts/batch-analyze` - Phân tích nhiều texts

4. **History**:
   - `GET /history/sentiment` - Lịch sử phân tích
   - `GET /history/dashboard` - Thống kê dashboard

5. **Reports**:
   - `POST /reports/generate` - Tạo báo cáo
   - `POST /reports/schedule` - Lên lịch báo cáo

Xem chi tiết tại `/docs` (Swagger UI)"""
        
        # Thank you
        elif any(word in message_lower for word in ["cảm ơn", "thanks", "thank", "cám ơn"]):
            return "Không có gì! 😊 Nếu bạn cần thêm hỗ trợ, đừng ngần ngại hỏi tôi nhé!"
        
        # Help
        elif any(word in message_lower for word in ["giúp", "help", "hướng dẫn", "làm thế nào"]):
            return """Tôi có thể giúp bạn với:

- 📊 **Phân tích cảm xúc**: Hỏi về cách phân tích sentiment
- 🛍️ **Shopee Analysis**: Hỏi về phân tích đánh giá Shopee
- 📈 **Báo cáo**: Hỏi về tạo báo cáo và thống kê
- 🔍 **Tìm kiếm**: Hỏi về tìm kiếm thông tin
- 💡 **Hướng dẫn**: Hỏi về cách sử dụng tính năng
- 🔌 **API**: Hỏi về API endpoints và tích hợp

Hãy đặt câu hỏi cụ thể để tôi có thể hỗ trợ tốt hơn!"""
        
        # Questions about features
        elif any(word in message_lower for word in ["là gì", "là ai", "làm gì", "có gì", "tính năng"]):
            return """**Sentiview** là hệ thống phân tích cảm xúc tiếng Việt với các tính năng:

🎯 **Tính năng chính**:
- Phân tích cảm xúc với PhoBERT, BiLSTM, Sklearn
- Phân tích đánh giá Shopee tự động
- Tạo báo cáo và thống kê chi tiết
- RAG Chatbot thông minh (như tôi đây!)
- Tìm kiếm và lọc dữ liệu nâng cao

💡 **Bạn muốn biết thêm về tính năng nào?** Hãy hỏi cụ thể hơn!"""
        
        # Default response - more intelligent
        else:
            # Try to provide a helpful response based on keywords
            keywords_found = []
            if any(word in message_lower for word in ["tốt", "hay", "tuyệt", "xuất sắc"]):
                keywords_found.append("đánh giá tích cực")
            if any(word in message_lower for word in ["xấu", "tệ", "kém", "tồi"]):
                keywords_found.append("đánh giá tiêu cực")
            if any(word in message_lower for word in ["hướng dẫn", "cách", "làm sao", "như thế nào"]):
                keywords_found.append("cần hướng dẫn")
            
            if keywords_found:
                return f"""Cảm ơn bạn đã hỏi! 

Dựa trên câu hỏi của bạn, tôi có thể hỗ trợ:

{keywords_found[0] if keywords_found else ""}

Để tôi có thể trả lời chính xác hơn, bạn có thể:
- Hỏi cụ thể về tính năng bạn muốn sử dụng
- Mô tả vấn đề bạn đang gặp phải
- Yêu cầu hướng dẫn chi tiết về một chức năng

Ví dụ: Cách phân tích sản phẩm Shopee? Làm sao để export báo cáo?"""
            
            return f"""Cảm ơn bạn đã hỏi về **"{message}"**! 

Tôi là trợ lý AI của **Sentiview** - hệ thống phân tích cảm xúc tiếng Việt. 

Để tôi có thể hỗ trợ tốt nhất, bạn có thể hỏi:

📊 **Về phân tích cảm xúc**:
- "Cách phân tích cảm xúc văn bản?"
- "So sánh các mô hình AI?"

🛍️ **Về Shopee Analysis**:
- "Cách phân tích sản phẩm Shopee?"
- "Làm sao crawl reviews?"

📈 **Về báo cáo**:
- "Cách tạo báo cáo?"
- "Export dữ liệu như thế nào?"

💡 Hãy đặt câu hỏi cụ thể để tôi có thể hỗ trợ bạn tốt nhất!"""
    
    def _generate_rag_based_response(self, query: str, rag_info: str, query_lower: str) -> str:
        """Generate intelligent response based on RAG context"""
        # Extract key information from RAG results
        rag_lines = [line.strip() for line in rag_info.split('\n') if line.strip() and not line.strip().startswith(('1.', '2.', '3.'))]
        rag_text = " ".join(rag_lines[:3])  # Use first 3 relevant pieces
        
        # Build a contextual response
        response_parts = []
        
        # Start with acknowledgment
        response_parts.append(f"Dựa trên thông tin trong hệ thống về **{query}**:\n\n")
        
        # Add relevant information from RAG
        if rag_text:
            # Clean up the text
            rag_text = rag_text.replace("...", "").strip()
            if len(rag_text) > 300:
                rag_text = rag_text[:300] + "..."
            
            response_parts.append(f"📚 **Thông tin liên quan**:\n{rag_text}\n\n")
        
        # Add helpful follow-up based on query type
        if any(word in query_lower for word in ["cách", "làm sao", "như thế nào", "hướng dẫn"]):
            response_parts.append("💡 **Bạn có thể**:\n")
            response_parts.append("- Truy cập các trang tương ứng trong hệ thống\n")
            response_parts.append("- Sử dụng các tính năng được đề cập\n")
            response_parts.append("- Hỏi thêm nếu cần hỗ trợ chi tiết\n")
        elif any(word in query_lower for word in ["là gì", "là ai", "định nghĩa"]):
            response_parts.append("📖 **Thông tin này có thể giúp bạn hiểu rõ hơn về chủ đề này.**\n")
        else:
            response_parts.append("💡 **Nếu bạn cần thêm thông tin**, hãy hỏi cụ thể hơn hoặc truy cập các tính năng liên quan trong hệ thống.\n")
        
        return "".join(response_parts)


# Global instance
_chatbot_service = ChatbotService()


def get_chatbot_response(message: str, conversation_history: Optional[List[Dict[str, str]]] = None, rag_context: str = "") -> str:
    """Get chatbot response with optional RAG context"""
    return _chatbot_service.chat(message, conversation_history, rag_context=rag_context)

