from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

BASE_URL = "https://cs.money/market/buy/?{params}"

SAVE_PATH = DATA_DIR / "skins.jsonl"
CLEAR_PATH = DATA_DIR / "clear_skins.jsonl"

PROXY = {
    "server": "socks5://127.0.0.1:9050"
}