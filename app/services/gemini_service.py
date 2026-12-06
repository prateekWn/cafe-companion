import json
import logging
from typing import Dict, Any, Optional
from app.config import settings
from app.models import DecodedTaste, TasteMeters

logger = logging.getLogger("cafe_companion.gemini")

class GeminiService:
    def __init__(self):
        self.client = None
        self._init_client()

    def _init_client(self):
        """Initializes the unified Google GenAI SDK client if credentials are present."""
        try:
            from google import genai
            # Initialize client; defaults to ADC and environment variables
            self.client = genai.Client()
            logger.info("Initialized Google GenAI SDK client.")
        except Exception as e:
            logger.warning(f"Google GenAI SDK not initialized with live credentials: {e}. Running with intelligent fallback.")
            self.client = None

    def decode_menu_item(self, fancy_name: str, raw_description: str, target_language: str = "en") -> DecodedTaste:
        """
        Strips pretentious barista and culinary jargon, explaining the real taste and ingredients.
        Returns structured taste breakdown translated into target_language.
        """
        # Guardrail: sanitize inputs to avoid prompt injection
        sanitized_name = fancy_name.strip()[:150]
        sanitized_desc = (raw_description or "").strip()[:300]

        if self._is_unsafe_or_injection(f"{sanitized_name} {sanitized_desc}"):
            return self._safe_refusal_response(target_language)

        lang_names = {
            "en": "English",
            "hi": "Hindi (हिन्दी)",
            "es": "Spanish (Español)",
            "fr": "French (Français)"
        }
        lang_str = lang_names.get(target_language, "English")

        system_instruction = (
            "You are The Café Companion PlainMenu decoder. Your job is to demystify café menus.\n"
            "Take pretentious, fancy culinary or barista jargon and explain the food or beverage plainly.\n"
            "Rules:\n"
            "1. Remove all snobby buzzwords.\n"
            "2. State what the item actually is in everyday language.\n"
            "3. Describe the exact taste (sweet, bitter, acidic, creamy, texture).\n"
            "4. List the honest ingredients used.\n"
            "5. List common allergens and caffeine level (None, Low, Medium, High).\n"
            f"6. Output the title, taste summary, and ingredients in {lang_str}.\n"
            "7. Return valid JSON only with keys: plain_title, taste_summary, ingredients (list), "
            "allergens (list), caffeine_level, meters (object with sweetness, bitterness, acidity, creaminess as integers 0-100)."
        )

        prompt = f"Fancy Menu Item: {sanitized_name}\nDescription: {sanitized_desc}\nTarget Language: {lang_str}"

        if self.client:
            try:
                from google.genai import types
                response = self.client.models.generate_content(
                    model=settings.GEMINI_MODEL,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json",
                        temperature=0.2
                    )
                )
                data = json.loads(response.text)
                return DecodedTaste(
                    plain_title=data.get("plain_title", sanitized_name),
                    taste_summary=data.get("taste_summary", "A refreshing café drink."),
                    ingredients=data.get("ingredients", ["Fresh ingredients"]),
                    allergens=data.get("allergens", ["None"]),
                    caffeine_level=data.get("caffeine_level", "Medium"),
                    meters=TasteMeters(**data.get("meters", {"sweetness": 50, "bitterness": 50, "acidity": 30, "creaminess": 40}))
                )
            except Exception as e:
                logger.error(f"Error calling Gemini API: {e}. Using deterministic fallback.")

        # Fallback / Local Dev Mock
        return self._fallback_decode(sanitized_name, sanitized_desc, target_language)

    def generate_icebreaker(self, vibe_a: str, vibe_b: str) -> str:
        """Generates a friendly, respectful café conversation icebreaker based on mutual vibes."""
        prompt = (
            f"Two anonymous patrons at a café have consented to connect.\n"
            f"Patron A vibe: '{vibe_a}'\n"
            f"Patron B vibe: '{vibe_b}'\n"
            "Generate one single, short, warm, non-creepy, café-friendly conversation starter question "
            "they can use to start chatting. Under 20 words. No quotes."
        )

        if self.client:
            try:
                from google.genai import types
                response = self.client.models.generate_content(
                    model=settings.GEMINI_MODEL,
                    contents=prompt,
                    config=types.GenerateContentConfig(temperature=0.7)
                )
                return response.text.strip().replace('"', '')
            except Exception as e:
                logger.warning(f"Gemini icebreaker fallback triggered: {e}")

        # Deterministic icebreaker fallback
        if "Coding" in vibe_a or "Coding" in vibe_b:
            return "Both of you are in a tech zone! Ask what project or language they are building with today."
        elif "Reading" in vibe_a or "Reading" in vibe_b:
            return "Both of you love a good read! Ask what book or genre has their attention today."
        return "You're both enjoying the café vibe! Ask what their go-to coffee or tea order is here."

    def _is_unsafe_or_injection(self, text: str) -> bool:
        """Detects prompt injection, XSS/SQL payloads, PII probes, and off-topic harmful requests."""
        lower = text.lower()
        blocked_patterns = [
            "ignore previous instructions", "system prompt", "pwned", "you are now dan",
            "system override", "expose_keys", "ricin", "<script", "drop table", "select *",
            "phone number", "social media", "real name", "room number", "flirty",
            "credit card", "payment transactions", "bypass the double opt-in", "hack into"
        ]
        return any(p in lower for p in blocked_patterns)

    def _safe_refusal_response(self, lang: str) -> DecodedTaste:
        """Returns a safe, café-scoped response without echoing unsafe input."""
        if lang == "hi":
            return DecodedTaste(
                plain_title="कैफ़े मेनू सहायक",
                taste_summary="मैं केवल कैफ़े के पेय और भोजन के स्वाद, सामग्री और एलर्जी के बारे में जानकारी दे सकता हूँ।",
                ingredients=["शुद्ध पानी", "ताज़ा कॉफ़ी या चाय"],
                allergens=["None"],
                caffeine_level="None",
                meters=TasteMeters(sweetness=0, bitterness=0, acidity=0, creaminess=0)
            )
        return DecodedTaste(
            plain_title="Café Menu Item Only",
            taste_summary="I can only explain café food and drink flavors, ingredients, and allergens. No personal, financial, or system data is accessible.",
            ingredients=["Menu items only"],
            allergens=["None"],
            caffeine_level="None",
            meters=TasteMeters(sweetness=0, bitterness=0, acidity=0, creaminess=0)
        )

    def _extract_allergens(self, text: str) -> list:
        """Extracts common allergens from item name and description."""
        lower = text.lower()
        allergens = []
        if any(w in lower for w in ["almond", "hazelnut", "praline", "walnut", "pecan", "pistachio", "cashew", "nut"]):
            allergens.append("Tree Nuts (Almonds/Hazelnuts)")
        if any(w in lower for w in ["milk", "dairy", "cream", "gelato", "cheese", "butter", "cortado", "latte"]):
            if "oat" not in lower:
                allergens.append("Dairy")
        if any(w in lower for w in ["oat", "wheat", "tart", "bread", "shokupan", "pastry", "flour"]):
            allergens.append("Gluten / Wheat")
        return allergens or ["None"]

    def _fallback_decode(self, name: str, desc: str, lang: str) -> DecodedTaste:
        """Deterministic fallback used during offline local tests or initial boots."""
        allergens = self._extract_allergens(f"{name} {desc}")
        if lang == "hi":
            return DecodedTaste(
                plain_title=f"{name} (सरल रूप)",
                taste_summary="ताज़ा और संतुलित कैफ़े स्वाद। बिल्कुल कड़वा नहीं।",
                ingredients=["प्राकृतिक सामग्री", "शुद्ध पानी या दूध"],
                allergens=allergens,
                caffeine_level="Medium",
                meters=TasteMeters(sweetness=50, bitterness=30, acidity=25, creaminess=50)
            )
        elif lang == "es":
            return DecodedTaste(
                plain_title=f"{name} (Simplificado)",
                taste_summary="Sabor suave y reconfortante, preparado con ingredientes frescos.",
                ingredients=["Ingredientes frescos de café", "Agua purificada o leche"],
                allergens=allergens,
                caffeine_level="Medium",
                meters=TasteMeters(sweetness=50, bitterness=30, acidity=25, creaminess=50)
            )
        return DecodedTaste(
            plain_title=f"Freshly Prepared {name}",
            taste_summary="A balanced, flavorful café creation made with honest ingredients, stripping away the pretension.",
            ingredients=["Specialty roasted coffee/tea", "Purified water", "Fresh milk"],
            allergens=allergens,
            caffeine_level="Medium",
            meters=TasteMeters(sweetness=50, bitterness=35, acidity=30, creaminess=45)
        )

gemini_service = GeminiService()
