import json
import logging
import re
import time
from pathlib import Path

from patchright.sync_api import (
    BrowserContext,
    Error as PlaywrightError,
    Page,
    Response,
    TimeoutError as PlaywrightTimeoutError,
    sync_playwright,
)

import config
from storage import JsonlStorage

logger = logging.getLogger(__name__)

SELL_ORDERS_RE = re.compile(config.SELL_ORDERS_PATTERN)


class ScraperError(RuntimeError):
    pass


class MarketScraper:
    """
    Collects CS.MONEY market items for one search URL.

    How the site delivers data:
      1. The first page (60 items) is server-side rendered into <script id="__page-params">.
      2. Further pages are loaded on scroll from /3.0/market/sell-orders with a `cursor`;
         the last page has nextCursor = null.
    """

    def __init__(
        self,
        storage: JsonlStorage,
        headless: bool = config.HEADLESS,
        proxy: dict | None = config.PROXY,
        profile_dir: Path = config.PROFILE_DIR,
    ):
        self.storage = storage
        self.headless = headless
        self.proxy = proxy
        self.profile_dir = Path(profile_dir)
        self._reset_state()

    def _reset_state(self) -> None:
        self.response_count = 0
        self.item_count = 0
        self.last_page_reached = False
        self.consecutive_errors = 0
        self.seen_ids: set = set()
        self.duplicate_count = 0

    # ---------- public API ----------

    def run(self, url: str, pause_before_close: bool = False) -> int:
        """Scrape the given URL. Returns the number of saved items."""
        self._reset_state()

        with sync_playwright() as p:
            context = self._open_context(p)
            try:
                page = context.pages[0] if context.pages else context.new_page()
                page.on("response", self._on_response)

                logger.info("Opening %s", url)
                page.goto(url, wait_until="domcontentloaded", timeout=config.GOTO_TIMEOUT_MS)

                self._wait_for_challenge(page)
                self._collect_first_page(page)

                if self.last_page_reached:
                    logger.info("All results fit on the first page")
                else:
                    self._scroll_until_exhausted(page)

                if pause_before_close:
                    input("Press Enter to close the browser...")
            finally:
                context.close()

        logger.info(
            "Done: %d API pages, %d unique items saved, %d duplicates ignored",
            self.response_count, self.item_count, self.duplicate_count,
        )
        return self.item_count

    # ---------- setup ----------

    def _open_context(self, p) -> BrowserContext:
        """Launch Chromium with a persistent profile, so cookies survive between runs."""
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        logger.info(
            "Browser profile: %s, proxy: %s",
            self.profile_dir, self.proxy["server"] if self.proxy else "none",
        )
        try:
            return p.chromium.launch_persistent_context(
                user_data_dir=str(self.profile_dir),
                headless=self.headless,
                proxy=self.proxy,
            )
        except PlaywrightError as e:
            if "ProcessSingleton" in str(e) or "SingletonLock" in str(e):
                raise ScraperError(
                    f"Browser profile {self.profile_dir} is in use by another run. "
                    "Close the other browser window and try again."
                ) from None
            raise

    # ---------- data sources ----------

    def _collect_first_page(self, page: Page) -> None:
        """Read the server-rendered first page from <script id="__page-params">."""
        script = page.locator(config.PAGE_PARAMS_SELECTOR)
        try:
            script.wait_for(state="attached", timeout=config.PAGE_READY_TIMEOUT_MS)
            params = json.loads(script.text_content() or "{}")
        except PlaywrightTimeoutError:
            raise ScraperError(
                f"Market data not found on page (title: {self._safe_title(page)!r}). "
                "Probably blocked or the page layout changed."
            ) from None
        except json.JSONDecodeError as e:
            raise ScraperError(f"Could not parse page data: {e}") from None

        inventory = params.get("inventory") or {}
        items = inventory.get("items") or []
        self._save(items, source="first page")
        self.last_page_reached = not inventory.get("nextCursor")

    def _on_response(self, response: Response) -> None:
        if not SELL_ORDERS_RE.search(response.url):
            return

        self.response_count += 1
        if not response.ok:
            # 400 = bad filter params, 403/429 = blocked or rate limited
            self._api_error(f"HTTP {response.status}")
            return

        try:
            data = response.json()
        except Exception as e:  # body may be unavailable or not JSON
            self._api_error(f"invalid JSON: {e}")
            return

        if not isinstance(data, dict):
            self._api_error(f"unexpected response type {type(data).__name__}")
            return

        self.consecutive_errors = 0
        if "cursor=" not in response.url:
            # The site sometimes reloads the list from page 1 and replays all pages
            logger.warning("Site reloaded the list from the start; repeated items will be skipped")
        self._save(data.get("items") or [], source="API")
        if not data.get("nextCursor"):
            self.last_page_reached = True

    def _api_error(self, reason: str) -> None:
        self.consecutive_errors += 1
        logger.error(
            "Sell-orders request failed: %s (%d/%d)",
            reason, self.consecutive_errors, config.MAX_API_ERRORS,
        )

    def _save(self, items: list, source: str) -> None:
        new_items = []
        for item in items:
            item_id = item.get("id") if isinstance(item, dict) else None
            if item_id is not None and item_id in self.seen_ids:
                self.duplicate_count += 1
                continue
            self.seen_ids.add(item_id)
            new_items.append(item)

        saved = self.storage.write_many(new_items)
        self.item_count += saved
        skipped = len(items) - saved
        logger.info(
            "Saved %d items from %s%s (total %d)",
            saved, source, f", {skipped} already seen" if skipped else "", self.item_count,
        )

    # ---------- page steps ----------

    def _scroll_until_exhausted(self, page: Page) -> None:
        empty_scrolls = 0

        while not self.last_page_reached and empty_scrolls < config.MAX_EMPTY_SCROLLS:
            if self.consecutive_errors >= config.MAX_API_ERRORS:
                raise ScraperError("Too many failed API responses in a row, stopping")
            self._wait_for_challenge(page)
            previous = self.response_count

            self._scroll_grid(page)

            if self._wait_for_new_response(page, previous, config.SCROLL_RESPONSE_TIMEOUT_MS):
                empty_scrolls = 0
            else:
                empty_scrolls += 1
                logger.info("No new data after scroll (%d/%d)", empty_scrolls, config.MAX_EMPTY_SCROLLS)

        if self.last_page_reached:
            logger.info("Reached the last page")

    @staticmethod
    def _scroll_grid(page: Page) -> None:
        """Put the mouse over the last rendered card (this also scrolls it into view), then wheel."""
        cards = page.locator(config.CARD_SELECTOR)
        try:
            cards.last.hover(timeout=3000)
        except PlaywrightError:
            size = page.viewport_size or {"width": 1280, "height": 720}
            page.mouse.move(size["width"] * 0.6, size["height"] * 0.6)
        page.mouse.wheel(0, config.SCROLL_STEP_PX)

    def _wait_for_new_response(self, page: Page, previous_count: int, timeout_ms: int) -> bool:
        """Poll until a new sell-orders response arrives. Events are dispatched while we wait."""
        deadline = time.monotonic() + timeout_ms / 1000
        while time.monotonic() < deadline:
            if self.response_count > previous_count:
                return True
            page.wait_for_timeout(250)
        return self.response_count > previous_count

    # ---------- Cloudflare ----------

    def _wait_for_challenge(self, page: Page) -> None:
        """Wait while a Cloudflare challenge page is shown (it may pass by itself or be solved by hand)."""
        waits = 0
        while self._is_challenge(page):
            if waits >= config.MAX_CHALLENGE_WAITS:
                raise ScraperError("Stuck on Cloudflare challenge, giving up")
            waits += 1
            logger.warning("Challenge detected, waiting (%d/%d)...", waits, config.MAX_CHALLENGE_WAITS)
            page.wait_for_timeout(5000)

    def _is_challenge(self, page: Page) -> bool:
        title = self._safe_title(page).lower()
        if any(marker in title for marker in config.CHALLENGE_TITLES):
            return True
        try:
            return page.locator(config.CHALLENGE_SELECTOR).count() > 0
        except PlaywrightError:
            return True  # page is navigating (e.g. challenge redirect); check again later

    @staticmethod
    def _safe_title(page: Page) -> str:
        try:
            return page.title()
        except PlaywrightError:
            return ""
