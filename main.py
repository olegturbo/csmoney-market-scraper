import logging

import config
from cli import FilterPrompt
from processing import clean_items
from scraper import MarketScraper
from storage import JsonlStorage


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )

    filters = FilterPrompt().run()
    url = filters.to_url()
    print(url)

    raw_storage = JsonlStorage(config.SAVE_PATH)
    raw_storage.reset()  # each run starts from an empty raw file
    MarketScraper(raw_storage).run(url, pause_before_close=config.PAUSE_BEFORE_CLOSE)

    clean_storage = JsonlStorage(config.CLEAR_PATH)
    clean_storage.reset()
    clean_storage.write_many(item.to_dict() for item in clean_items(raw_storage.read()))


if __name__ == "__main__":
    main()
