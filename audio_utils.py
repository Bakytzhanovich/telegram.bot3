"""
Утилиты для работы с аудио в боте
Генерация аудио из текста с помощью Google Text-to-Speech
"""
import logging
import tempfile
import os
from io import BytesIO
from typing import Optional

logger = logging.getLogger(__name__)

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False
    logger.warning("gTTS library not available. Audio features will be disabled.")

try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False
    logger.warning("pydub library not available. OGG conversion will be disabled.")


def generate_audio_bytes(text: str, lang: str = 'en', slow: bool = False) -> Optional[BytesIO]:
    """
    Генерирует аудио файл из текста в формате BytesIO
    
    Args:
        text: Текст для озвучивания
        lang: Язык ('en' для английского, 'ru' для русского)
        slow: Медленное произношение (для обучения)
    
    Returns:
        BytesIO объект с аудио данными в формате MP3, или None при ошибке
    """
    if not GTTS_AVAILABLE:
        logger.error("gTTS library not available")
        return None
    
    if not text or not text.strip():
        logger.warning("Empty text provided for audio generation")
        return None
    
    try:
        # Создаем TTS объект
        tts = gTTS(text=text.strip(), lang=lang, slow=slow)
        
        # Генерируем аудио в память
        audio_buffer = BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        
        logger.info(f"Successfully generated audio for text: {text[:50]}...")
        return audio_buffer
    
    except Exception as e:
        logger.error(f"Error generating audio: {e}", exc_info=True)
        return None


def generate_audio_file(text: str, lang: str = 'en', slow: bool = False, format: str = 'ogg') -> Optional[str]:
    """
    Генерирует аудио файл и сохраняет его во временный файл
    
    Args:
        text: Текст для озвучивания
        lang: Язык ('en' для английского, 'ru' для русского)
        slow: Медленное произношение
        format: Формат файла ('ogg' для голосовых сообщений, 'mp3' для аудио)
    
    Returns:
        Путь к временному файлу или None при ошибке
    """
    if not GTTS_AVAILABLE:
        return None
    
    try:
        audio_bytes = generate_audio_bytes(text, lang, slow)
        if not audio_bytes:
            return None
        
        # Создаем временный файл MP3 сначала
        temp_mp3 = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        audio_bytes.seek(0)
        temp_mp3.write(audio_bytes.read())
        temp_mp3.close()
        
        # Если нужен OGG формат (для голосовых сообщений Telegram)
        if format == 'ogg' and PYDUB_AVAILABLE:
            try:
                # Конвертируем MP3 в OGG
                audio = AudioSegment.from_mp3(temp_mp3.name)
                temp_ogg = tempfile.NamedTemporaryFile(delete=False, suffix='.ogg')
                audio.export(temp_ogg.name, format="ogg")
                temp_ogg.close()
                
                # Удаляем временный MP3 файл
                cleanup_temp_file(temp_mp3.name)
                
                logger.info(f"Converted MP3 to OGG: {temp_ogg.name}")
                return temp_ogg.name
            except Exception as e:
                logger.warning(f"Failed to convert to OGG, using MP3: {e}")
                # Если конвертация не удалась, используем MP3
                return temp_mp3.name
        else:
            # Возвращаем MP3 файл
            return temp_mp3.name
    
    except Exception as e:
        logger.error(f"Error creating audio file: {e}", exc_info=True)
        return None


def cleanup_temp_file(file_path: str):
    """
    Удаляет временный файл
    
    Args:
        file_path: Путь к файлу для удаления
    """
    try:
        if file_path and os.path.exists(file_path):
            os.unlink(file_path)
            logger.debug(f"Cleaned up temp file: {file_path}")
    except Exception as e:
        logger.warning(f"Error cleaning up temp file {file_path}: {e}")

