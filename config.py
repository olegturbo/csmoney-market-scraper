import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

BASE_URL = "https://cs.money/market/buy/?{params}"

SAVE_PATH = DATA_DIR / "skins.jsonl"
CLEAR_PATH = DATA_DIR / "clear_skins.jsonl"

# No proxy by default (Tor exit IPs get Cloudflare challenges almost every time).
# To use Tor: CSM_PROXY="socks5://127.0.0.1:9050"
_proxy_server = os.getenv("CSM_PROXY", "")
PROXY = {"server": _proxy_server} if _proxy_server else None

# Persistent browser profile: cookies (incl. Cloudflare's cf_clearance) survive between runs
PROFILE_DIR = Path(os.getenv("CSM_PROFILE_DIR", BASE_DIR / "browser_profile"))

# Browser behaviour (override with environment variables)
HEADLESS = os.getenv("CSM_HEADLESS", "0") == "1"
PAUSE_BEFORE_CLOSE = os.getenv("CSM_PAUSE", "0") == "1"

# Scraper tuning
# Matches the market list endpoint of any API version (/2.0/, /3.0/ ...),
# but not item details (/sell-orders/<id>) or /sell-orders-ids.
SELL_ORDERS_PATTERN = r"/\d+\.\d+/market/sell-orders/?(\?|$)"

# The first page of items is server-side rendered into this script tag
PAGE_PARAMS_SELECTOR = "script#__page-params"
# One item card in the market grid (stable data attribute, not a hashed class)
CARD_SELECTOR = "[data-card-item-id]"

# Cloudflare challenge markers
CHALLENGE_TITLES = ("just a moment", "attention required", "un moment")
CHALLENGE_SELECTOR = (
    "#challenge-form, #challenge-running, #cf-wrapper, .cf-turnstile, "
    "iframe[src*='challenges.cloudflare.com']"
)

GOTO_TIMEOUT_MS = 60_000
PAGE_READY_TIMEOUT_MS = 30_000
SCROLL_RESPONSE_TIMEOUT_MS = 5_000
SCROLL_STEP_PX = 1800
MAX_EMPTY_SCROLLS = 3
MAX_API_ERRORS = 3
MAX_CHALLENGE_WAITS = 12  # x 5 seconds = 1 minute
