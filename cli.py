from typing import Optional

from filters.categories import CATEGORIES
from filters.exterior import EXTERIOR
from filters.knives import KNIVES
from filters.phases import PHASES
from filters.rarity import RARITY
from filters.weapons import WEAPONS
from models import SearchFilters

# Categories where wear/float related filters make sense
NO_EXTERIOR = {"Agents", "Charms", "Stickers"}
# Fade exists on knives and some guns, never on gloves/agents/charms/stickers
FADE_CATEGORIES = {"Knives"} | set(WEAPONS)
# Stickers can be applied only to guns
STICKER_CATEGORIES = set(WEAPONS)


class FilterPrompt:
    """Interactive command-line questionnaire that produces SearchFilters."""

    def run(self) -> SearchFilters:
        self._print_header()

        min_price, max_price = self._ask_price_range()
        category = self._select(CATEGORIES, "CATEGORY", optional=False)

        return SearchFilters(
            category=category,
            min_price=min_price,
            max_price=max_price,
            subtype=self._ask_subtype(category),
            exterior=None if category in NO_EXTERIOR else self._select(EXTERIOR, "EXTERIOR"),
            phase=self._select(PHASES, "DOPPLER PHASE") if category == "Knives" else None,
            rarity=self._select(RARITY, "RARITY"),
            fade=self._ask_float("\nFade % (Press Enter to skip): ", 0, 100)
            if category in FADE_CATEGORIES else None,
            has_stickers=self._ask_stickers() if category in STICKER_CATEGORIES else False,
        )

    # ---------- questions ----------

    def _ask_price_range(self) -> tuple[Optional[float], Optional[float]]:
        min_price = self._ask_float("\nMinimum price (Press Enter to skip): ", 0)
        while True:
            max_price = self._ask_float("Maximum price (Press Enter to skip): ", 0)
            if min_price is None or max_price is None or max_price >= min_price:
                return min_price, max_price
            print("Maximum price must be greater than or equal to the minimum price!")

    def _ask_subtype(self, category: str) -> Optional[str]:
        if category == "Knives":
            return self._select(KNIVES, "KNIFE TYPE")
        if category in WEAPONS:
            return self._select(WEAPONS[category], "WEAPON MODEL")
        return None

    def _ask_stickers(self) -> bool:
        choice = self._select({"1": "With stickers", "2": "Without filter"}, "STICKERS", optional=False)
        return choice == "With stickers"

    # ---------- helpers ----------

    @staticmethod
    def _print_header() -> None:
        print("=" * 45)
        print("          CS.MONEY SCRAPER")
        print("=" * 45)

    @staticmethod
    def _select(options: dict[str, str], title: str, optional: bool = True) -> Optional[str]:
        print("\n" + "-" * 30)
        print(title)
        print("-" * 30)
        for key, value in options.items():
            print(f"{key}. {value}")
        if optional:
            print("0. Skip")

        while True:
            choice = input("\nSelect: ").strip()
            if optional and choice == "0":
                return None
            if choice in options:
                return options[choice]
            print("Invalid option!")

    @staticmethod
    def _ask_float(prompt: str, lo: float, hi: Optional[float] = None) -> Optional[float]:
        """Ask for a number in [lo, hi]; empty input means skip (None)."""
        while True:
            raw = input(prompt).strip()
            if not raw:
                return None
            try:
                value = float(raw)
            except ValueError:
                print("Invalid value! Enter a number.")
                continue
            if value < lo or (hi is not None and value > hi):
                bound = f"between {lo:g} and {hi:g}" if hi is not None else f"at least {lo:g}"
                print(f"Value must be {bound}!")
                continue
            return value
