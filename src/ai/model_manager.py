"""AI Model Manager for local model handling.

This module provides a centralized interface for loading and managing
local AI models including OCR, NLP, and embedding models.
"""

import logging
import os
from pathlib import Path
from typing import Optional, Dict, Any
import threading

try:
    import easyocr
except ImportError:
    easyocr = None

try:
    import spacy
except ImportError:
    spacy = None

try:
    from transformers import pipeline
except ImportError:
    pipeline = None

from src.utils import get_logger

logger = get_logger(__name__)


class ModelManager:
    """Centralized manager for loading and caching local AI models."""

    def __init__(
        self,
        model_cache_dir: Optional[str] = None,
        supported_languages: Optional[list] = None,
        use_gpu: bool = False,
    ):
        """
        Initialize ModelManager.

        Args:
            model_cache_dir: Directory to cache downloaded models.
            supported_languages: List of language codes (e.g., ['en', 'hi', 'ta']).
            use_gpu: Whether to use GPU for model inference.
        """
        self.model_cache_dir = Path(model_cache_dir or "./models")
        self.model_cache_dir.mkdir(parents=True, exist_ok=True)

        self.supported_languages = supported_languages or ["en", "hi", "ta", "te", "ml", "kn"]
        self.use_gpu = use_gpu

        # Model cache storage
        self._ocr_readers: Dict[str, Any] = {}
        self._nlp_models: Dict[str, Any] = {}
        self._embedding_model = None
        self._language_detector = None

        # Thread lock for safe model loading
        self._lock = threading.RLock()

        logger.info(
            f"ModelManager initialized with cache dir: {self.model_cache_dir}, "
            f"GPU: {self.use_gpu}, Languages: {self.supported_languages}"
        )

    def get_ocr_reader(self, language: str = "en") -> Any:
        """
        Get or create an EasyOCR reader for the specified language.

        Args:
            language: Language code (e.g., 'en', 'hi', 'ta').

        Returns:
            EasyOCR Reader object.

        Raises:
            ImportError: If EasyOCR is not installed.
            ValueError: If language is not supported.
        """
        if easyocr is None:
            raise ImportError("EasyOCR not installed. Install with: pip install easyocr")

        if language not in self.supported_languages:
            raise ValueError(
                f"Language '{language}' not supported. "
                f"Supported: {self.supported_languages}"
            )

        with self._lock:
            if language not in self._ocr_readers:
                logger.info(f"Loading EasyOCR reader for language: {language}")
                try:
                    reader = easyocr.Reader(
                        [language],
                        model_storage_directory=str(self.model_cache_dir / "easyocr"),
                        gpu=self.use_gpu,
                    )
                    self._ocr_readers[language] = reader
                    logger.info(f"Successfully loaded EasyOCR reader for {language}")
                except Exception as e:
                    logger.error(f"Failed to load EasyOCR reader for {language}: {e}")
                    raise

            return self._ocr_readers[language]

    def get_spacy_model(self, model_name: str = "en_core_web_sm") -> Any:
        """
        Get or load a Spacy NLP model.

        Args:
            model_name: Spacy model name (e.g., 'en_core_web_sm').

        Returns:
            Loaded Spacy model.

        Raises:
            ImportError: If Spacy is not installed.
        """
        if spacy is None:
            raise ImportError("Spacy not installed. Install with: pip install spacy")

        with self._lock:
            if model_name not in self._nlp_models:
                logger.info(f"Loading Spacy model: {model_name}")
                try:
                    nlp = spacy.load(model_name)
                    self._nlp_models[model_name] = nlp
                    logger.info(f"Successfully loaded Spacy model: {model_name}")
                except OSError as e:
                    logger.error(
                        f"Spacy model '{model_name}' not found. "
                        f"Download with: python -m spacy download {model_name}"
                    )
                    raise

            return self._nlp_models[model_name]

    def get_language_detector(self):
        """
        Get or load a language detection model using HuggingFace Transformers.

        Returns:
            Loaded language detection model.

        Raises:
            ImportError: If Transformers is not installed.
        """
        if pipeline is None:
            raise ImportError(
                "Transformers not installed. Install with: pip install transformers"
            )

        with self._lock:
            if self._language_detector is None:
                logger.info("Loading language detection model")
                try:
                    self._language_detector = pipeline(
                        "text-classification",
                        model="papluca/xlm-roberta-base-language-detection",
                        device=0 if self.use_gpu else -1,
                    )
                    logger.info("Successfully loaded language detection model")
                except Exception as e:
                    logger.error(f"Failed to load language detection model: {e}")
                    raise

            return self._language_detector

    def clear_cache(self, model_type: Optional[str] = None) -> None:
        """
        Clear cached models from memory.

        Args:
            model_type: Type of model to clear ('ocr', 'nlp', 'embeddings', or None for all).
        """
        with self._lock:
            if model_type is None or model_type == "ocr":
                self._ocr_readers.clear()
                logger.info("Cleared OCR model cache")
            if model_type is None or model_type == "nlp":
                self._nlp_models.clear()
                logger.info("Cleared NLP model cache")
            if model_type is None or model_type == "embeddings":
                self._embedding_model = None
                logger.info("Cleared embedding model cache")

    def get_status(self) -> Dict[str, Any]:
        """
        Get current status of loaded models.

        Returns:
            Dictionary with status information.
        """
        return {
            "ocr_languages_loaded": list(self._ocr_readers.keys()),
            "nlp_models_loaded": list(self._nlp_models.keys()),
            "language_detector_loaded": self._language_detector is not None,
            "embedding_model_loaded": self._embedding_model is not None,
            "cache_directory": str(self.model_cache_dir),
            "gpu_enabled": self.use_gpu,
        }


# Global instance
_model_manager: Optional[ModelManager] = None


def get_model_manager() -> ModelManager:
    """Get or create the global ModelManager instance."""
    global _model_manager
    if _model_manager is None:
        from src.utils import settings

        _model_manager = ModelManager(
            model_cache_dir=settings.AI_MODEL_CACHE_DIR,
            supported_languages=settings.SUPPORTED_LANGUAGES.split(","),
            use_gpu=settings.USE_GPU,
        )
    return _model_manager
