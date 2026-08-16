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
- Sticker filtering
- Chromium browser automation with Patchright
- Network response interception
- JSONL data storage
- Raw data collection and cleaning pipeline
- Generator-based JSONL processing
- Local SOCKS5 proxy support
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
| Fade percentage | Applicable to Fade skins |
| Stickers | Filter items that have stickers applied |

The selected options are converted into URL query parameters used to build the target CS.MONEY market URL.

### 2. Browser Automation

Patchright launches a Chromium browser and navigates to the generated CS.MONEY market URL. The scraper listens for network responses and identifies responses containing market sell-order data.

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
├── config.py
├── filtres.py
├── main.py
├── requirements.txt
├── scraper.py
├── url_builder.py
└── README.md
```

---

## 🧩 Module Responsibilities

**`main.py`**
Coordinates the complete application workflow:
- Builds the target market URL
- Starts the scraper
- Loads the collected JSONL data
- Cleans the records
- Saves the processed dataset

**`url_builder.py`**
Provides the interactive command-line interface and builds the CS.MONEY market URL from the selected filters.

**`scraper.py`**
Handles browser automation with Patchright, monitors network responses, extracts relevant market data, and stores the collected records in JSONL format.

**`filtres.py`**
Handles JSONL loading, data cleaning, and saving of the processed dataset.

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

The scraper routes all browser traffic through a local **Tor SOCKS5 proxy** (`127.0.0.1:9050`), configured in `config.py`.

> ⚠️ **Tor is required.** Make sure the Tor service is installed and running locally **before** starting the scraper — otherwise the browser launch will fail. On most Linux distributions, Tor can be started with:
> ```bash
> sudo systemctl start tor
> ```

---

## ▶️ Usage

Run the application with:

```bash
python main.py
```

The command-line interface will guide you through the available market filters. After the filters are selected, the application generates the target market URL and starts the browser scraper.

> The current implementation runs Chromium in **visible mode** (`headless=False`).

---

## 📤 Output

The scraper produces two JSONL datasets:

| Dataset | Path | Description |
|---|---|---|
| Raw data | `data/skins.jsonl` | Market records collected directly from intercepted API responses |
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
  "collection": "..."
}
```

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
- The current implementation uses a locally configured SOCKS5 proxy.
- Browser automation currently runs with `headless=False`.
- The application is designed as a local command-line scraping tool and is not currently designed as a distributed scraping system.

---

## 📌 Disclaimer

This project is intended for **educational and research purposes**.

Users are responsible for ensuring that their use of the scraper complies with the target website's terms of service, applicable policies, and applicable laws.
