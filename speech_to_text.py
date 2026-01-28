"""
Speech-to-Text утилиты для распознавания голосовых сообщений
Использует Whisper для преобразования речи в текст
"""
import logging
import tempfile
import os
from io import BytesIO
from typing import Optional

logger = logging.getLogger(__name__)

WHISPER_AVAILABLE = False
_whisper_model = None

try:
    import whisper
    WHISPER_AVAILABLE = True
    logger.info("Whisper library available")
except ImportError:
    logger.warning("Whisper library not available. Install with: pip install openai-whisper")

try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False
    logger.warning("pydub library not available. Audio conversion will be disabled.")


def get_whisper_model(model_name: str = "base"):
    """
    Загружает модель Whisper (кэширует для повторного использования)
    
    Args:
        model_name: Название модели ('tiny', 'base', 'small', 'medium', 'large')
    
    Returns:
        Загруженная модель или None при ошибке
    """
    global _whisper_model
    
    if not WHISPER_AVAILABLE:
        return None
    
    if _whisper_model is None:
        try:
            logger.info(f"Loading Whisper model: {model_name}")
            _whisper_model = whisper.load_model(model_name)
            logger.info(f"Whisper model {model_name} loaded successfully")
        except Exception as e:
            logger.error(f"Error loading Whisper model: {e}", exc_info=True)
            return None
    
    return _whisper_model


def transcribe_voice_message(voice_data: bytes, language: str = 'en', model_name: str = "base") -> Optional[str]:
    """
    Преобразует голосовое сообщение в текст
    
    Args:
        voice_data: Байты аудио файла (OGG формат от Telegram)
        language: Язык для распознавания ('en' для английского)
        model_name: Модель Whisper для использования
    
    Returns:
        Распознанный текст или None при ошибке
    """
    if not WHISPER_AVAILABLE:
        logger.error("Whisper library not available")
        return None
    
    ogg_temp_path = None
    
    try:
        # Загружаем модель
        model = get_whisper_model(model_name)
        if model is None:
            return None
        
        # Создаем временный файл для OGG
        with tempfile.NamedTemporaryFile(suffix='.ogg', delete=False) as ogg_file:
            ogg_file.write(voice_data)
            ogg_temp_path = ogg_file.name
        
        # Whisper может работать напрямую с OGG через ffmpeg
        # Если pydub доступен, используем его для конвертации
        if PYDUB_AVAILABLE:
            try:
                audio = AudioSegment.from_ogg(ogg_temp_path)
                # Создаем временный WAV файл
                with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as wav_file:
                    wav_temp_path = wav_file.name
                
                # Экспортируем в WAV (моно, 16kHz для лучшей совместимости с Whisper)
                audio = audio.set_channels(1).set_frame_rate(16000)
                audio.export(wav_temp_path, format="wav")
                
                # Распознаем речь из WAV
                audio_path = wav_temp_path
            except Exception as e:
                logger.warning(f"Error converting with pydub, using OGG directly: {e}")
                audio_path = ogg_temp_path
        else:
            # Используем OGG напрямую - Whisper поддерживает его через ffmpeg
            audio_path = ogg_temp_path
        
        # Распознаем речь
        result = model.transcribe(
            audio_path,
            language=language,
            task="transcribe",
            fp16=False  # Используем fp32 для совместимости
        )
        
        transcribed_text = result["text"].strip()
        
        if transcribed_text:
            logger.info(f"Successfully transcribed voice message: {transcribed_text[:50]}...")
            return transcribed_text
        else:
            logger.warning("Transcription returned empty text")
            return None
            
    except Exception as e:
        logger.error(f"Error transcribing voice message: {e}", exc_info=True)
        return None
        
    finally:
        # Удаляем временные файлы
        temp_files = [ogg_temp_path]
        if PYDUB_AVAILABLE and 'wav_temp_path' in locals():
            temp_files.append(wav_temp_path)
            
        for temp_path in temp_files:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except Exception as e:
                    logger.warning(f"Error deleting temp file {temp_path}: {e}")


def transcribe_voice_file(file_path: str, language: str = 'en', model_name: str = "base") -> Optional[str]:
    """
    Преобразует голосовой файл в текст
    
    Args:
        file_path: Путь к аудио файлу
        language: Язык для распознавания
        model_name: Модель Whisper для использования
    
    Returns:
        Распознанный текст или None при ошибке
    """
    if not WHISPER_AVAILABLE:
        return None
    
    try:
        model = get_whisper_model(model_name)
        if model is None:
            return None
            
        result = model.transcribe(file_path, language=language, task="transcribe", fp16=False)
        return result["text"].strip()
    except Exception as e:
        logger.error(f"Error transcribing voice file: {e}", exc_info=True)
        return None

