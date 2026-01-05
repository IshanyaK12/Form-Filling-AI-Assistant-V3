"""NLP entity extraction module for form field recognition.

Extracts entities and relevant information from text using local
Spacy and HuggingFace transformer models for form filling automation.
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

from .model_manager import get_model_manager
from src.utils import get_logger

logger = get_logger(__name__)

# Indian form entity types
INDIAN_FORM_ENTITY_TYPES = {
    "NAME": "Person name",
    "MOBILE": "Mobile phone number",
    "EMAIL": "Email address",
    "ADHAAR": "Adhaar ID number",
    "PAN": "PAN number",
    "ADDRESS": "Physical address",
    "DATE": "Date",
    "GENDER": "Gender",
    "OCCUPATION": "Occupation",
    "INCOME": "Income amount",
    "BANK_ACCOUNT": "Bank account number",
    "IFSC": "IFSC code",
    "PINCODE": "Postal code",
    "VEHICLE_NO": "Vehicle registration number",
}


@dataclass
class Entity:
    """Represents an extracted entity."""
    text: str
    entity_type: str
    confidence: float
    start_char: int
    end_char: int
    normalized_value: Optional[str] = None


class NLPExtractor:
    """Extracts named entities and form-relevant information from text."""

    def __init__(self, language: str = "en"):
        """
        Initialize NLP extractor.

        Args:
            language: Language code ('en' or Indian language codes).
        """
        self.language = language
        self.model_manager = get_model_manager()
        logger.info(f"NLPExtractor initialized with language: {language}")

    def extract_entities(
        self,
        text: str,
        entity_types: Optional[List[str]] = None,
    ) -> List[Entity]:
        """
        Extract named entities from text.

        Args:
            text: Input text to extract entities from.
            entity_types: Optional list of entity types to extract.
                         If None, extracts all entity types.

        Returns:
            List of Entity objects.
        """
        try:
            nlp_model = self.model_manager.get_spacy_model()
            doc = nlp_model(text)

            entities = []
            for ent in doc.ents:
                # Filter by entity type if specified
                if entity_types and ent.label_ not in entity_types:
                    continue

                entity = Entity(
                    text=ent.text,
                    entity_type=ent.label_,
                    confidence=0.95,  # Spacy doesn't provide confidence
                    start_char=ent.start_char,
                    end_char=ent.end_char,
                )
                entities.append(entity)

            logger.info(f"Extracted {len(entities)} entities from text")
            return entities
        except Exception as e:
            logger.error(f"Failed to extract entities: {e}")
            raise

    def extract_form_fields(
        self,
        text: str,
    ) -> Dict[str, Any]:
        """
        Extract information likely to be form fields.

        Args:
            text: Input text to extract form fields from.

        Returns:
            Dictionary with extracted form fields.
        """
        entities = self.extract_entities(text)
        form_fields = {}

        # Organize entities by type
        for entity in entities:
            entity_type = entity.entity_type
            if entity_type not in form_fields:
                form_fields[entity_type] = []
            form_fields[entity_type].append({
                "value": entity.text,
                "normalized": entity.normalized_value,
                "confidence": entity.confidence,
            })

        return {
            "raw_text": text[:200],  # First 200 chars
            "entities_found": len(entities),
            "form_fields": form_fields,
        }

    def extract_indian_form_entities(
        self,
        text: str,
    ) -> List[Entity]:
        """
        Extract Indian government form-specific entities.

        Args:
            text: Input text to extract from.

        Returns:
            List of recognized Indian form entities.
        """
        # This is a placeholder for advanced Indian form entity extraction
        # Would typically use custom trained NER models
        entities = self.extract_entities(text)
        return entities

    def get_entity_label(
        self,
        entity_type: str,
    ) -> str:
        """
        Get human-readable label for entity type.

        Args:
            entity_type: Entity type code.

        Returns:
            Human-readable label.
        """
        return INDIAN_FORM_ENTITY_TYPES.get(entity_type, entity_type)

    def validate_entity(
        self,
        entity: Entity,
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate extracted entity (e.g., phone number format).

        Args:
            entity: Entity to validate.

        Returns:
            Tuple of (is_valid, error_message).
        """
        # Basic validation rules for Indian form fields
        if entity.entity_type == "MOBILE":
            # Indian mobile number: 10 digits
            digits = "".join(filter(str.isdigit, entity.text))
            if len(digits) == 10:
                entity.normalized_value = digits
                return True, None
            return False, "Mobile number must be 10 digits"
        elif entity.entity_type == "PINCODE":
            # Indian pincode: 6 digits
            digits = "".join(filter(str.isdigit, entity.text))
            if len(digits) == 6:
                entity.normalized_value = digits
                return True, None
            return False, "Pincode must be 6 digits"
        elif entity.entity_type == "PAN":
            # PAN format validation
            if len(entity.text) == 10:
                entity.normalized_value = entity.text.upper()
                return True, None
            return False, "PAN must be 10 characters"

        return True, None
