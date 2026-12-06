import json
import os
from typing import List, Optional
from app.models import MenuItem, DecodedTaste
from app.services.gemini_service import gemini_service

class MenuService:
    def __init__(self, seed_path: str = "data/seed_menu.json"):
        self.seed_path = seed_path
        self.menu_items: List[MenuItem] = []
        self.load_menu()

    def load_menu(self):
        """Loads menu catalog from seed JSON."""
        if os.path.exists(self.seed_path):
            with open(self.seed_path, "r", encoding="utf-8") as f:
                raw_items = json.load(f)
                self.menu_items = [MenuItem(**item) for item in raw_items]
        else:
            self.menu_items = []

    def get_all(self, target_lang: str = "en", query: Optional[str] = None) -> List[dict]:
        """Returns all menu items with plain taste decoding in target language."""
        results = []
        query_clean = (query or "").lower().strip()

        for item in self.menu_items:
            # Check translation cache or decode on demand if needed
            taste_info = item.preset_taste
            if target_lang != "en":
                if target_lang in item.translations:
                    taste_info = item.translations[target_lang]
                else:
                    # Dynamically decode via Gemini and cache
                    taste_info = gemini_service.decode_menu_item(
                        item.fancy_name,
                        item.raw_description,
                        target_lang
                    )
                    item.translations[target_lang] = taste_info

            # Filter search
            if query_clean:
                matches_fancy = query_clean in item.fancy_name.lower()
                matches_plain = query_clean in taste_info.plain_title.lower()
                matches_desc = query_clean in taste_info.taste_summary.lower()
                if not (matches_fancy or matches_plain or matches_desc):
                    continue

            results.append({
                "id": item.id,
                "fancy_name": item.fancy_name,
                "category": item.category,
                "price": item.price,
                "plain_title": taste_info.plain_title,
                "taste_summary": taste_info.taste_summary,
                "ingredients": taste_info.ingredients,
                "allergens": taste_info.allergens,
                "caffeine_level": taste_info.caffeine_level,
                "meters": taste_info.meters.dict()
            })

        return results

    def decode_custom_item(self, fancy_name: str, description: str, target_lang: str = "en") -> DecodedTaste:
        """Decodes any arbitrary fancy menu text submitted by customer."""
        return gemini_service.decode_menu_item(fancy_name, description, target_lang)

menu_service = MenuService()
