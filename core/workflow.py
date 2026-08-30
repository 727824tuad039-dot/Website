"""
Main application workflow.
"""

from __future__ import annotations

from core.capture import ScreenCapture
from core.image_processing import ImageProcessor
from core.ocr.rapidocr_engine import RapidOCREngine
from core.ai.openrouter import OpenRouterAI
from core.ai.prompts import SYSTEM_PROMPT, PROMPTS
from core.clipboard import ClipboardManager
from core.history import HistoryManager


class Workflow:
    """Coordinates OCR and AI operations."""

    def __init__(self):
        self.capture = ScreenCapture()
        self.processor = ImageProcessor()
        self.ocr = RapidOCREngine()
        self.ai = OpenRouterAI()
        self.clipboard = ClipboardManager()
        self.history = HistoryManager()

    # ==========================================================
    # OCR
    # ==========================================================

    def capture_and_extract(
        self,
        left: int,
        top: int,
        width: int,
        height: int,
    ):
        """
        Capture a screen region and extract text only.
        """

        image = self.capture.capture_region(
            left,
            top,
            width,
            height,
        )

        processed = self.processor.preprocess(image)

        extracted_text = self.ocr.extract_text(processed)

        if not extracted_text.strip():
            return {
                "success": False,
                "error": "No text detected.",
                "ocr_text": "",
            }

        return {
            "success": True,
            "ocr_text": extracted_text,
        }

    # ==========================================================
    # OCR FROM IMAGE
    # ==========================================================

    def extract_from_image(self, image):
        """
        Extract text from an existing OpenCV image.
        """

        processed = self.processor.preprocess(image)

        extracted_text = self.ocr.extract_text(processed)

        if not extracted_text.strip():
            return {
                "success": False,
                "error": "No text detected.",
                "ocr_text": "",
            }

        return {
            "success": True,
            "ocr_text": extracted_text,
        }

    # ==========================================================
    # AI
    # ==========================================================

    def generate_response(
        self,
        text: str | list,
        mode: str = "explain",
    ):
        """
        Generate an AI response from text or conversation history list.
        """

        if isinstance(text, list):
            if not text:
                return {
                    "success": False,
                    "error": "Conversation history is empty.",
                    "ai_response": "",
                }
            
            ai_response = self.ai.generate(
                prompt=text,
            )
        else:
            if not text.strip():
                return {
                    "success": False,
                    "error": "Text is empty.",
                    "ai_response": "",
                }

            template = PROMPTS.get(
                mode.lower(),
                PROMPTS["explain"],
            )

            prompt = template.format(
                text=text,
            )

            ai_response = self.ai.generate(
                prompt=prompt,
                system_prompt=SYSTEM_PROMPT,
            )

            self.history.save(
                text,
                ai_response,
            )

        self.clipboard.copy(ai_response)

        return {
            "success": True,
            "ai_response": ai_response,
        }

    # ==========================================================
    # FULL PIPELINE
    # ==========================================================

    def process_region(
        self,
        left: int,
        top: int,
        width: int,
        height: int,
        mode: str = "explain",
    ):
        """
        Run the complete OCR → AI pipeline.

        Useful for testing or when Auto Generate is enabled.
        """

        ocr_result = self.capture_and_extract(
            left,
            top,
            width,
            height,
        )

        if not ocr_result["success"]:
            return ocr_result

        ai_result = self.generate_response(
            ocr_result["ocr_text"],
            mode,
        )

        if not ai_result["success"]:
            return ai_result

        return {
            "success": True,
            "ocr_text": ocr_result["ocr_text"],
            "ai_response": ai_result["ai_response"],
        }