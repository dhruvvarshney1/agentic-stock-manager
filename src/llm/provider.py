import os
import logging
from typing import Any, Dict, Optional
import google.generativeai as genai
import ollama

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMProvider:
    def __init__(self, use_llm: bool = True):
        self.use_llm = use_llm
        self.gemini_api_key = os.environ.get("GEMINI_API_KEY")

    def generate_prose(self, prompt: str, fallback_text: str) -> str:
        """
        Chain: Gemini -> Ollama -> Deterministic Template (fallback)
        """
        if not self.use_llm:
            return fallback_text

        # 1. Try Gemini
        if self.gemini_api_key:
            try:
                genai.configure(api_key=self.gemini_api_key)
                model = genai.GenerativeModel('gemini-1.5-flash')
                response = model.generate_content(prompt)
                if response.text:
                    return response.text.strip()
            except Exception as e:
                logger.warning(f"Gemini failed: {e}")

        # 2. Try Ollama
        try:
            response = ollama.chat(model='llama3', messages=[{'role': 'user', 'content': prompt}])
            if response['message']['content']:
                return response['message']['content'].strip()
        except Exception as e:
            logger.warning(f"Ollama failed: {e}")

        # 3. Fallback to deterministic template
        return fallback_text

    def create_justification(self, payload: Dict[str, Any]) -> str:
        """
        Turns justification_payload into narrative.
        """
        reason = payload.get('reason', 'unknown')
        sku = payload.get('sku', 'Unknown SKU')

        fallback = f"Order for {sku} requires manual approval due to: {reason}."

        prompt = (
            f"You are a supply chain assistant. Convert the following technical justification "
            f"into a professional, concise narrative for a Demand Planner.\n\n"
            f"SKU: {sku}\n"
            f"Reason: {reason}\n"
            f"Constraint: Do not change the facts. Be professional and brief."
        )

        return self.generate_prose(prompt, fallback)

    def create_notification_body(self, tier: str, sku: str, details: str) -> str:
        """
        Rephrases a deterministic body based on the AutonomyTier tone.
        """
        tones = {
            "AUTO_ISSUE": "Informative and routine",
            "DRAFT": "Urgent and requiring action",
            "SUPPRESS": "Low priority notice"
        }
        tone = tones.get(tier, "Professional")

        fallback = f"Notification for {sku}: {details}. Tier: {tier}."

        prompt = (
            f"Rephrase the following supply chain notification based on the tone: {tone}.\n\n"
            f"SKU: {sku}\n"
            f"Details: {details}\n"
            f"Tier: {tier}\n"
            f"Constraint: Keep it concise and professional."
        )

        return self.generate_prose(prompt, fallback)

# Singleton instance for the POC
provider = LLMProvider(use_llm=os.environ.get("USE_LLM", "true").lower() == "true")
