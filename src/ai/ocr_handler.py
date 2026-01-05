"""OCR handler for document image processing.

Provides optical character recognition for scanned documents,
forms, and images using EasyOCR and Tesseract.
"""

import logging
from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass
import json

from .model_manager import get_model_manager
from src.utils import get_logger

logger = get_logger(__name__)


@dataclass
class OCRResult:
    """Represents OCR extraction results from a document."""
    text: str
    confidence: float
    language: str
    raw_results: List[Any]
    bounding_boxes: List[Dict[str, Any]]


class OCRHandler:
    """Handles optical character recognition for document images."""

    def __init__(self, language: str = "en"):
        """
        Initialize OCR handler.

        Args:
            language: Language code for OCR (e.g., 'en', 'hi', 'ta').
        """
        self.language = language
        self.model_manager = get_model_manager()
        logger.info(f"OCRHandler initialized with language: {language}")

    def extract_text_from_image(
        self,
        image_path: str,
        return_boxes: bool = True,
    ) -> OCRResult:
        """
        Extract text from an image using EasyOCR.

        Args:
            image_path: Path to the image file.
            return_boxes: Whether to return bounding boxes for detected text.

        Returns:
            OCRResult containing extracted text and metadata.
        """
        try:
            reader = self.model_manager.get_ocr_reader(self.language)
            results = reader.readtext(image_path)

            # Process results
            extracted_text = []
            bounding_boxes = []
            confidences = []

            for (bbox, text, confidence) in results:
                extracted_text.append(text)
                confidences.append(confidence)
                if return_boxes:
                    bounding_boxes.append({
                        "bbox": bbox.tolist() if hasattr(bbox, "tolist") else bbox,
                        "text": text,
                        "confidence": confidence,
                    })

            full_text = " ".join(extracted_text)
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0

            logger.info(
                f"OCR extraction completed for {image_path}: "
                f"confidence={avg_confidence:.2f}, language={self.language}"
            )

            return OCRResult(
                text=full_text,
                confidence=avg_confidence,
                language=self.language,
                raw_results=results,
                bounding_boxes=bounding_boxes,
            )
        except Exception as e:
            logger.error(f"Failed to extract text from {image_path}: {e}")
            raise

    def extract_structured_text(
        self,
        image_path: str,
    ) -> Dict[str, Any]:
        """
        Extract structured text with line-by-line information.

        Args:
            image_path: Path to the image file.

        Returns:
            Dictionary with structured text data.
        """
        try:
            reader = self.model_manager.get_ocr_reader(self.language)
            results = reader.readtext(image_path, detail=1)

            lines = []
            for (bbox, text, confidence) in results:
                lines.append({
                    "text": text,
                    "confidence": confidence,
                    "bbox": bbox.tolist() if hasattr(bbox, "tolist") else bbox,
                })

            return {
                "image_path": image_path,
                "language": self.language,
                "lines": lines,
                "total_lines": len(lines),
            }
        except Exception as e:
            logger.error(f"Failed to extract structured text from {image_path}: {e}")
            raise

    def batch_extract(
        self,
        image_paths: List[str],
    ) -> List[OCRResult]:
        """
        Extract text from multiple images.

        Args:
            image_paths: List of image file paths.

        Returns:
            List of OCRResult objects.
        """
        results = []
        for image_path in image_paths:
            try:
                result = self.extract_text_from_image(image_path)
                results.append(result)
            except Exception as e:
                logger.error(f"Skipped failed extraction for {image_path}: {e}")
                continue

        logger.info(f"Batch extraction completed: {len(results)}/{len(image_paths)} successful")
        return results

    def set_language(self, language: str) -> None:
        """
        Change the OCR language.

        Args:
            language: Language code (e.g., 'en', 'hi', 'ta').
        """
        if language not in self.model_manager.supported_languages:
            raise ValueError(
                f"Language '{language}' not supported. "
                f"Supported: {self.model_manager.supported_languages}"
            )
        self.language = language
        logger.info(f"OCR language changed to: {language}")
