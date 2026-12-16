from dataclasses import dataclass
from typing import Any, Optional
from urllib.parse import urlencode

from config import BASE_URL


@dataclass
class SearchFilters:
    category: str
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    subtype: Optional[str] = None
    exterior: Optional[str] = None
    phase: Optional[str] = None
    rarity: Optional[str] = None
    fade: Optional[float] = None
    has_stickers: bool = False

    def __post_init__(self):
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError("min_price cannot be greater than max_price")

    def to_params(self) -> list[tuple[str, str]]:
        params: list[tuple[str, str]] = []

        if self.min_price is not None:
            params.append(("minPrice", _fmt(self.min_price)))
        if self.max_price is not None:
            params.append(("maxPrice", _fmt(self.max_price)))

        params.append(("type", self.category))

        optional = [
            ("subType", self.subtype),
            ("exterior", self.exterior),
            ("phase", self.phase),
            ("rarity", self.rarity),
        ]
        params.extend((key, value) for key, value in optional if value)

        if self.fade is not None:
            params.append(("minFade", _fmt(self.fade)))
            params.append(("maxFade", _fmt(self.fade)))

        if self.has_stickers:
            params.append(("hasStickers", "true"))

        return params

    def to_url(self) -> str:
        return BASE_URL.format(params=urlencode(self.to_params()))


@dataclass
class SkinItem:
    id: int
    asset_id: int
    name: str
    quality: Optional[str]
    rarity: Optional[str]
    float: Optional[float]
    pattern: Optional[int]
    stat_trak: bool
    price: float
    discount: Optional[float]
    collection: Optional[str]
    phase: Optional[str] = None

    @classmethod
    def from_raw(cls, raw: dict[str, Any]) -> "SkinItem":
        """Build a SkinItem from a raw sell-order. Raises KeyError/TypeError on malformed input."""
        asset = raw["asset"]
        pricing = raw["pricing"]
        collection = asset.get("collection") or {}

        return cls(
            id=raw["id"],
            asset_id=asset["id"],
            name=asset["names"]["full"],
            quality=asset.get("quality"),
            rarity=asset.get("rarity"),
            float=asset.get("float"),
            pattern=asset.get("pattern"),
            stat_trak=bool(asset.get("isStatTrak")),
            price=pricing["computed"],
            discount=pricing.get("discount"),
            collection=collection.get("name"),
            phase=asset.get("phase"),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "asset_id": self.asset_id,
            "name": self.name,
            "quality": self.quality,
            "rarity": self.rarity,
            "float": self.float,
            "pattern": self.pattern,
            "stat_trak": self.stat_trak,
            "price": self.price,
            "discount": self.discount,
            "collection": self.collection,
            "phase": self.phase,
        }


def _fmt(value: float) -> str:
    """Format numbers without a trailing '.0' (100.0 -> '100', 12.5 -> '12.5')."""
    text = str(value)
    return text[:-2] if text.endswith(".0") else text
