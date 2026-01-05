"""Language detection and identification module.

Detects the language of input text using local HuggingFace transformers
and provides multilingual support for Indian languages.
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

from .model_manager import get_model_manager
from src.utils import get_logger

logger = get_logger(__name__)

# Language code mappings
LANGUAGE_CODES = {
    "en": "English",
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu",
    "ml": "Malayalam",
    "kn": "Kannada",
    "ur": "Urdu",
    "gu": "Gujarati",
    "bn": "Bengali",
    "pa": "Punjabi",
}


@dataclass
class LanguageDetectionResult:
    """Result of language detection."""
    detected_language: str
    language_code: str
    confidence: float
    alternatives: List[Tuple[str, str, float]] = None  # (code, name, score)


class LanguageDetector:
    """Detects the language of input text."""

    def __init__(self, supported_languages: Optional[List[str]] = None):
        """
        Initialize LanguageDetector.

        Args:
            supported_languages: List of language codes to focus on.
        """
        self.model_manager = get_model_manager()
        self.supported_languages = supported_languages or [
            "en", "hi", "ta", "te", "ml", "kn", "ur", "gu", "bn", "pa"
        ]
        logger.info(
            f"LanguageDetector initialized with languages: {self.supported_languages}"
        )

    def detect(
        self,
        text: str,
        top_k: int = 3,
    ) -> LanguageDetectionResult:
        """
        Detect the language of the input text.

        Args:
            text: Input text to detect language for.
            top_k: Number of top language predictions to return.

        Returns:
            LanguageDetectionResult with detected language and alternatives.
        """
        if not text or len(text.strip()) < 3:
            logger.warning("Text too short for language detection")
            return LanguageDetectionResult(
                detected_language="unknown",
                language_code="unknown",
                confidence=0.0,
                alternatives=[],
            )

        try:
            detector = self.model_manager.get_language_detector()
            result = detector(text[:512])  # Limit to first 512 chars for performance

            # Process results
            detected_code = result[0]["label"]
            confidence = result[0]["score"]

            detected_name = LANGUAGE_CODES.get(detected_code, detected_code)

            # Collect alternatives
            alternatives = []
            if len(result) > 1:
                for alt in result[1:top_k]:
                    alt_code = alt["label"]
                    alt_name = LANGUAGE_CODES.get(alt_code, alt_code)
                    alternatives.append((alt_code, alt_name, alt["score"]))

            logger.info(
                f"Language detected: {detected_code} ({detected_name}) "
                f"with confidence {confidence:.2f}"
            )

            return LanguageDetectionResult(
                detected_language=detected_name,
                language_code=detected_code,
                confidence=confidence,
                alternatives=alternatives,
            )
        except Exception as e:
            logger.error(f"Failed to detect language: {e}")
            raise

    def detect_batch(
        self,
        texts: List[str],
    ) -> List[LanguageDetectionResult]:
        """
        Detect languages for multiple texts.

        Args:
            texts: List of texts to detect languages for.

        Returns:
            List of LanguageDetectionResult objects.
        """
        results = []
        for text in texts:
            try:
                result = self.detect(text)
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to detect language for text: {e}")
                results.append(
                    LanguageDetectionResult(
                        detected_language="unknown",
                        language_code="unknown",
                        confidence=0.0,
                        alternatives=[],
                    )
                )
        return results

    def is_supported_language(self, language_code: str) -> bool:
        """
        Check if a language is supported.

        Args:
            language_code: Language code to check.

        Returns:
            True if language is supported, False otherwise.
        """
        return language_code in self.supported_languages

    def get_supported_languages(self) -> Dict[str, str]:
        """
        Get all supported languages.

        Returns:
            Dictionary mapping language codes to names.
        """
        return {code: LANGUAGE_CODES.get(code, code) for code in self.supported_languages}
