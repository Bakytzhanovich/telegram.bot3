"""
Модуль для работы с ИИ-чатом через Ollama
Обеспечивает адаптацию под уровень CEFR, исправление ошибок и управление контекстом
"""
import logging
import json
from typing import Optional, List, Dict
from datetime import datetime
import ollama
from ai_chat_config import (
    OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT,
    GENERATION_TEMPERATURE, GENERATION_MAX_TOKENS, GENERATION_TOP_P,
    MAX_HISTORY_MESSAGES, MAX_MESSAGE_LENGTH, ENABLE_ERROR_CORRECTION,
    CEFR_LEVELS
)
from ai_chat_prompts import (
    get_system_prompt, get_error_correction_prompt, 
    get_conversation_prompt, get_topic_suggestion_prompt
)

logger = logging.getLogger(__name__)

class OllamaClient:
    """Клиент для работы с Ollama API"""
    
    def __init__(self):
        self.base_url = OLLAMA_BASE_URL
        self.model = OLLAMA_MODEL
        self.timeout = OLLAMA_TIMEOUT
        self.client = ollama.Client(host=self.base_url)
    
    def check_connection(self) -> bool:
        """Проверка подключения к Ollama"""
        try:
            models_response = self.client.list()
            # API может вернуть dict с ключом 'models' или список напрямую
            if isinstance(models_response, dict):
                models_list = models_response.get('models', [])
            else:
                models_list = models_response
            
            model_names = [m.get('name', m) if isinstance(m, dict) else str(m) for m in models_list]
            logger.info(f"Ollama connection successful. Available models: {model_names}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Ollama: {e}")
            return False
    
    def generate_response(
        self, 
        prompt: str, 
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Optional[str]:
        """
        Генерация ответа от модели
        
        Args:
            prompt: Промпт для модели
            model: Модель (если не указана, используется по умолчанию)
            temperature: Температура генерации
            max_tokens: Максимальное количество токенов
        
        Returns:
            Ответ модели или None в случае ошибки
        """
        try:
            model = model or self.model
            temperature = temperature or GENERATION_TEMPERATURE
            max_tokens = max_tokens or GENERATION_MAX_TOKENS
            
            response = self.client.generate(
                model=model,
                prompt=prompt,
                options={
                    'temperature': temperature,
                    'num_predict': max_tokens,
                    'top_p': GENERATION_TOP_P
                }
            )
            
            # Извлекаем текст ответа
            if isinstance(response, dict):
                return response.get('response', '').strip()
            elif hasattr(response, 'response'):
                return response.response.strip()
            else:
                return str(response).strip()
                
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return None
    
    def stream_response(self, prompt: str, model: Optional[str] = None):
        """
        Потоковая генерация ответа (для будущего использования)
        
        Args:
            prompt: Промпт для модели
            model: Модель
        
        Yields:
            Части ответа по мере генерации
        """
        try:
            model = model or self.model
            stream = self.client.generate(
                model=model,
                prompt=prompt,
                stream=True,
                options={
                    'temperature': GENERATION_TEMPERATURE,
                    'num_predict': GENERATION_MAX_TOKENS,
                    'top_p': GENERATION_TOP_P
                }
            )
            
            for chunk in stream:
                if isinstance(chunk, dict):
                    yield chunk.get('response', '')
                elif hasattr(chunk, 'response'):
                    yield chunk.response
                else:
                    yield str(chunk)
                    
        except Exception as e:
            logger.error(f"Error streaming response: {e}")
            yield None


class ErrorCorrector:
    """Класс для обнаружения и исправления ошибок"""
    
    def __init__(self, ollama_client: OllamaClient):
        self.client = ollama_client
    
    def detect_and_correct(self, user_message: str, level: str) -> Dict:
        """
        Обнаружение и исправление ошибок в сообщении пользователя
        
        Args:
            user_message: Сообщение пользователя
            level: CEFR уровень
        
        Returns:
            Словарь с исправлениями и объяснениями
        """
        if not ENABLE_ERROR_CORRECTION:
            return {
                'has_errors': False,
                'corrected': user_message,
                'explanation': None
            }
        
        try:
            prompt = get_error_correction_prompt(user_message, level)
            response = self.client.generate_response(prompt)
            
            if not response:
                return {
                    'has_errors': False,
                    'corrected': user_message,
                    'explanation': None
                }
            
            # Парсим ответ
            corrected = None
            explanation = None
            
            if 'CORRECTED:' in response:
                corrected = response.split('CORRECTED:')[1].split('EXPLANATION:')[0].strip()
            if 'EXPLANATION:' in response:
                explanation = response.split('EXPLANATION:')[1].strip()
            
            has_errors = corrected and corrected.lower() != user_message.lower()
            
            return {
                'has_errors': has_errors,
                'corrected': corrected or user_message,
                'explanation': explanation
            }
            
        except Exception as e:
            logger.error(f"Error in error correction: {e}")
            return {
                'has_errors': False,
                'corrected': user_message,
                'explanation': None
            }


class ChatManager:
    """Управление чатом и контекстом разговора"""
    
    def __init__(self, ollama_client: OllamaClient, db_operations):
        self.client = ollama_client
        self.db = db_operations
        self.error_corrector = ErrorCorrector(ollama_client)
    
    def get_conversation_history(self, user_id: int, limit: int = MAX_HISTORY_MESSAGES) -> List[Dict]:
        """
        Получение истории разговора пользователя
        
        Args:
            user_id: ID пользователя
            limit: Максимальное количество сообщений
        
        Returns:
            Список сообщений из истории
        """
        try:
            history = self.db.get_chat_history(user_id, limit)
            return history or []
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []
    
    def generate_chat_response(
        self, 
        user_message: str, 
        user_id: int, 
        level: str, 
        topic: str = "general"
    ) -> Dict:
        """
        Генерация ответа на сообщение пользователя
        
        Args:
            user_message: Сообщение пользователя
            user_id: ID пользователя
            level: CEFR уровень
            topic: Тема разговора
        
        Returns:
            Словарь с ответом и метаданными
        """
        # Ограничение длины сообщения
        if len(user_message) > MAX_MESSAGE_LENGTH:
            user_message = user_message[:MAX_MESSAGE_LENGTH] + "..."
        
        # Получаем историю разговора
        history = self.get_conversation_history(user_id)
        
        # Проверяем ошибки
        error_info = self.error_corrector.detect_and_correct(user_message, level)
        
        # Формируем промпт
        prompt = get_conversation_prompt(
            user_message=error_info.get('corrected', user_message),
            conversation_history=history,
            level=level,
            topic=topic
        )
        
        # Генерируем ответ
        response = self.client.generate_response(prompt)
        
        if not response:
            return {
                'response': "I'm sorry, I'm having trouble responding right now. Please try again later.",
                'errors': error_info,
                'success': False
            }
        
        return {
            'response': response,
            'errors': error_info,
            'success': True
        }
    
    def save_message(
        self, 
        user_id: int, 
        message: str, 
        response: str, 
        level: str, 
        topic: str,
        errors: Optional[Dict] = None
    ) -> bool:
        """
        Сохранение сообщения в историю
        
        Args:
            user_id: ID пользователя
            message: Сообщение пользователя
            response: Ответ ИИ
            level: CEFR уровень
            topic: Тема разговора
            errors: Информация об ошибках
        
        Returns:
            True если успешно сохранено
        """
        try:
            errors_detected = None
            corrections = None
            
            if errors and errors.get('has_errors'):
                errors_detected = json.dumps({
                    'original': message,
                    'corrected': errors.get('corrected'),
                    'explanation': errors.get('explanation')
                })
                corrections = errors.get('corrected')
            
            self.db.save_chat_message(
                user_id=user_id,
                message=message,
                response=response,
                cefr_level=level,
                topic=topic,
                errors_detected=errors_detected,
                corrections=corrections
            )
            return True
        except Exception as e:
            logger.error(f"Error saving chat message: {e}")
            return False
    
    def suggest_topic(self, level: str) -> Optional[str]:
        """
        Предложение темы для разговора
        
        Args:
            level: CEFR уровень
        
        Returns:
            Предложенная тема или None
        """
        try:
            prompt = get_topic_suggestion_prompt(level)
            response = self.client.generate_response(prompt)
            return response.strip() if response else None
        except Exception as e:
            logger.error(f"Error suggesting topic: {e}")
            return None

