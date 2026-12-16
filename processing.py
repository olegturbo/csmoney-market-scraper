import logging
from typing import Any, Iterable, Iterator

from models import SkinItem

logger = logging.getLogger(__name__)


def clean_items(raw_items: Iterable[dict[str, Any]]) -> Iterator[SkinItem]:
    """Turn raw sell-orders into SkinItems, skipping malformed records and duplicates."""
    seen_ids: set = set()
    skipped = duplicates = 0

    for raw in raw_items:
        try:
            item = SkinItem.from_raw(raw)
        except (KeyError, TypeError) as e:
            item_id = raw.get("id", "unknown") if isinstance(raw, dict) else "unknown"
            logger.warning("Skipping item %s: missing or invalid field %s", item_id, e)
            skipped += 1
            continue

        if item.id in seen_ids:
            duplicates += 1
            continue

        seen_ids.add(item.id)
        yield item

    logger.info(
        "Cleaning done: %d unique, %d duplicates, %d skipped",
        len(seen_ids), duplicates, skipped,
    )
