<div align="center">

# CS.MONEY Market Scraper

A modular Python web scraper for collecting and processing CS2 skin market data from CS.MONEY.

</div>

---

## 📖 Overview

The project provides an interactive command-line interface for building market queries, automates a Chromium browser using **Patchright**, intercepts relevant market API responses, stores collected records in **JSONL** format, and processes the raw data into a cleaner dataset.

## 📑 Table of Contents

- [Features](#-features)
- [How It Works](#-how-it-works)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Module Responsibilities](#-module-responsibilities)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [Output](#-output)
- [Data Format](#-data-format)
- [Design Approach](#-design-approach)
- [Limitations](#-limitations)
- [Disclaimer](#-disclaimer)

---

## ✨ Features

- Interactive command-line filter selection
- Dynamic CS.MONEY market URL generation
- Minimum and maximum price filtering
- Category filtering
- Knife subtype filtering
- Exterior filtering
- Doppler phase filtering
- Fade percentage filtering
- Rarity filtering
- Sticker filtering
- Context-aware questions (e.g. Doppler phase only for knives, no exterior for agents/stickers)
- Chromium browser automation with Patchright
- Network response interception
- JSONL data storage
- Raw data collection and cleaning pipeline
- Generator-based JSONL processing with deduplication
- Fresh raw dataset on every run
- Reads the server-rendered first page and the paginated `/3.0/market/sell-orders` API
- Stops at the real last page (`nextCursor = null`)
- Waits for Cloudflare challenges (with a limit) instead of failing
- Optional proxy support (e.g. Tor SOCKS5)
- Persistent browser profile: cookies survive between runs
- Modular project structure

---

## ⚙️ How It Works

The scraper follows a simple data-processing pipeline:

```
User selects filters
        │
        ▼
    URL Builder
        │
        ▼
 CS.MONEY market page
        │
        ▼
Patchright browser automation
        │
        ▼
Market API response interception
        │
        ▼
   Raw JSONL dataset
        │
        ▼
    Data cleaning
        │
        ▼
  Clean JSONL dataset
```

### 1. Filter Selection

The application starts with an interactive command-line interface where the user can configure the market search.

Available filters include:

| Filter | Description |
|---|---|
| Minimum price | Lower price bound |
| Maximum price | Upper price bound |
| Category | Weapon / knife category |
| Knife type | Subtype, only for the Knives category |
| Exterior | Item condition (Factory New, Field-Tested, etc.) |
| Doppler phase | Applicable to Doppler knives |
| Rarity | Item rarity grade |
| Fade percentage | Applicable to Fade skins |
| Stickers | Filter items that have stickers applied |

The selected options are converted into URL query parameters used to build the target CS.MONEY market URL.

### 2. Browser Automation

Patchright launches a Chromium browser and navigates to the generated CS.MONEY market URL. The first 60 items are embedded in the page HTML (`<script id="__page-params">`); further pages are loaded on scroll from `/3.0/market/sell-orders` using a cursor. The scraper reads both and stops when the API returns no `nextCursor`.

### 3. Data Collection

Relevant API responses are parsed as JSON and written incrementally to a JSONL file. Each collected market item is stored as a separate JSON object on its own line.

### 4. Data Processing

After the scraping stage is completed, the collected JSONL records are loaded and transformed into a cleaner dataset. The processing stage extracts relevant fields such as:

- Item ID
- Asset ID
- Skin name
- Quality
- Rarity
- Float value
- Pattern
- StatTrak status
- Price
- Discount
- Collection

---

## 🛠 Tech Stack

- Python 3
- Patchright
- JSON / JSONL
- pathlib
- urllib.parse
- Git / GitHub
- Linux

---

## 📂 Project Structure

```
csmoney-market-scraper/
│
├── filters/
│   ├── __init__.py
│   ├── categories.py
│   ├── exterior.py
│   ├── knives.py
│   ├── phases.py
│   ├── rarity.py
│   └── weapons.py
│
├── .gitignore
├── cli.py
├── config.py
├── main.py
├── models.py
├── processing.py
├── requirements.txt
├── scraper.py
├── storage.py
└── README.md
```

---

## 🧩 Module Responsibilities

**`main.py`**
Coordinates the complete application workflow:
- Asks for the search filters
- Builds the target market URL
- Runs the scraper on a fresh raw dataset
- Cleans and deduplicates the records
- Saves the processed dataset

**`cli.py`**
`FilterPrompt` — the interactive command-line questionnaire. Returns a `SearchFilters` object and only asks the questions that make sense for the chosen category.

**`models.py`**
- `SearchFilters` — dataclass with the selected filters; `to_url()` builds the CS.MONEY market URL.
- `SkinItem` — dataclass for a cleaned market item; `from_raw()` converts a raw API record.

**`scraper.py`**
`MarketScraper` — launches Chromium with Patchright using a persistent profile, waits out Cloudflare challenges (with a limit), reads the server-rendered first page, then scrolls and captures sell-orders API responses until the last page. Duplicate items are skipped.

**`storage.py`**
`JsonlStorage` — reads, appends to and resets JSONL files.

**`processing.py`**
`clean_items()` — turns raw records into `SkinItem`s, skipping malformed records and duplicate IDs.

**`config.py`**
Contains the main project configuration, including the CS.MONEY base URL, project-relative data paths, and proxy configuration.

**`filters/`**
Contains predefined filter options used by the URL builder.

---

## 🚀 Installation

**1. Clone the repository**

```bash
git clone git@github.com:olegturbo/csmoney-market-scraper.git
cd csmoney-market-scraper
```

**2. Create a virtual environment**

```bash
python3 -m venv venv
```

**3. Activate the virtual environment**

```bash
source venv/bin/activate
```

> On Windows: `venv\Scripts\activate`

**4. Install dependencies**

```bash
pip install -r requirements.txt
```

**5. Install Patchright's browser binaries**

```bash
patchright install chromium
```

---

## 🔧 Configuration

The project uses `pathlib` to determine the project directory dynamically. This keeps data paths independent of a specific user's home directory and makes the project portable between different environments.

By default the scraper connects **directly, without a proxy**, and uses a **persistent browser profile** stored in `browser_profile/` (excluded from Git). Cookies, including Cloudflare's `cf_clearance`, are kept between runs, so a security check solved once usually isn't shown again for a while.

Some settings can be overridden with environment variables:

| Variable | Default | Description |
|---|---|---|
| `CSM_PROXY` | *(empty — no proxy)* | Proxy server, e.g. `socks5://127.0.0.1:9050` for Tor |
| `CSM_PROFILE_DIR` | `browser_profile/` | Folder of the persistent browser profile |
| `CSM_HEADLESS` | `0` | Set to `1` to run Chromium headless |
| `CSM_PAUSE` | `0` | Set to `1` to wait for Enter before closing the browser |

Timeouts, scroll step and CSS selectors are constants in `config.py`.

> **Using Tor (optional).** Start the Tor service and pass the proxy:
> ```bash
> sudo systemctl start tor
> CSM_PROXY="socks5://127.0.0.1:9050" python main.py
> ```
> Tor exit IPs get Cloudflare challenges almost every time, and since the IP keeps changing, the saved `cf_clearance` cookie stops being valid.

> Only one run can use the browser profile at a time. To start from a clean browser, delete the `browser_profile/` folder.

---

## ▶️ Usage

Run the application with:

```bash
python main.py
```

The command-line interface will guide you through the available market filters. After the filters are selected, the application generates the target market URL and starts the browser scraper.

> By default Chromium runs in **visible mode**. Use `CSM_HEADLESS=1 python main.py` to hide it.

---

## 📤 Output

The scraper produces two JSONL datasets:

| Dataset | Path | Description |
|---|---|---|
| Raw data | `data/skins.jsonl` | Market records collected directly from intercepted API responses (overwritten on every run) |
| Cleaned data | `data/clear_skins.jsonl` | Simplified records with the most relevant fields extracted |

> Generated data files are excluded from Git version control.

---

## 🗂 Data Format

### Raw Record

Each market item is stored as a separate JSON object containing the relevant API data.

```json
{
  "id": "...",
  "asset": {},
  "pricing": {}
}
```

### Cleaned Record

The processing stage extracts the most relevant fields from each market item:

```json
{
  "id": "...",
  "asset_id": "...",
  "name": "...",
  "quality": "...",
  "rarity": "...",
  "float": 0.12,
  "pattern": 123,
  "stat_trak": false,
  "price": 123.45,
  "discount": 5.2,
  "collection": "...",
  "phase": null
}
```

Duplicate item IDs and malformed records are skipped during cleaning.

---

## 🏗 Design Approach

The project separates URL generation, browser automation, data collection, and data processing into independent modules. This structure makes the code easier to maintain and extend.

Individual components can be modified independently to:

- Add or modify market filters
- Change URL generation logic
- Update browser interaction
- Modify response processing
- Add or modify data-cleaning rules

The data-processing stage uses Python generators to process JSONL records incrementally rather than requiring the complete dataset to be loaded into memory at once.

---

## ⚠️ Limitations

- The scraper depends on the current CS.MONEY website structure and market API behavior.
- Website changes may require updates to CSS selectors or response-handling logic.
- Cloudflare Turnstile may be shown, especially through Tor. In visible mode it usually passes by itself within ~10 s; if a checkbox appears, tick it yourself in the browser window. Headless mode is typically blocked.
- The application is designed as a local command-line scraping tool and is not currently designed as a distributed scraping system.

---

## 📌 Disclaimer

This project is intended for **educational and research purposes**.

Users are responsible for ensuring that their use of the scraper complies with the target website's terms of service, applicable policies, and applicable laws.
