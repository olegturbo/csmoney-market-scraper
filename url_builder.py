from urllib.parse import urlencode

from config import BASE_URL

from filters.categories import CATEGORIES
from filters.knives import KNIVES
from filters.exterior import EXTERIOR
from filters.phases import PHASES
from filters.weapons import WEAPONS
from filters.rarity import RARITY


def print_header():
    print("=" * 45)
    print("          CS.MONEY SCRAPER")
    print("=" * 45)


def select_option(data, title, optional=True):
    print("\n" + "-" * 30)
    print(title)
    print("-" * 30)

    for key, value in data.items():
        print(f"{key}. {value}")
    if optional:
        print("0. Skip")

    while True:
        choice = input("\nSelect: ").strip()
        if optional and choice == "0":
            return None

        if choice in data:
            return data[choice]

        print("Invalid option!")


def input_price():
    params = []

    while True:
        min_price = input("\nMinimum price (Press Enter to skip): ").strip()
        if not min_price:
            break
        try:
            value = float(min_price)
            if value < 0:
                print("Price must be a positive number!")
                continue
            params.append(("minPrice", min_price))
            break
        except ValueError:
            print("Invalid price! Enter a number.")

    while True:
        max_price = input("Maximum price (Press Enter to skip): ").strip()
        if not max_price:
            break
        try:
            value = float(max_price)
            if value < 0:
                print("Price must be a positive number!")
                continue
            params.append(("maxPrice", max_price))
            break
        except ValueError:
            print("Invalid price! Enter a number.")

    return params


def input_category():
    category = select_option(
        CATEGORIES,
        "CATEGORY",
        optional=False
    )

    return category


def input_subtype(category):
    if category == "Knives":
        return select_option(
            KNIVES,
            "KNIFE TYPE"
        )

    if category in WEAPONS:
        return select_option(
            WEAPONS[category],
            "WEAPON MODEL"
        )

    return None


def input_exterior():

    return select_option(
        EXTERIOR,
        "EXTERIOR"
    )


def input_phase():

    return select_option(
        PHASES,
        "DOPPLER PHASE"
    )


def input_fade():

    while True:
        fade = input("\nFade % (Press Enter to skip): ").strip()
        if not fade:
            return []

        try:
            value = float(fade)
            if 0 <= value <= 100:
                return [
                    ("minFade", fade),
                    ("maxFade", fade)
                ]
            print("Value must be between 0 and 100!")
        except ValueError:
            print("Invalid value! Enter a number.")


def input_rarity():
    return select_option(
        RARITY,
        "RARITY"
    )


def input_stickers():
    options = {
        "1": "With stickers",
        "2": "Without filter"
    }

    print("\n" + "-" * 30)
    print("STICKERS")
    print("-" * 30)

    for key, value in options.items():
        print(f"{key}. {value}")

    while True:
        choice = input("\nSelect: ").strip()
        if choice in options:
            break
        print("Invalid option!")

    if choice == "1":
        return [("hasStickers", "true")]

    return []


def build_url():

    print_header()

    params = []

    # Price
    params.extend(
        input_price()
    )

    # Category
    category = input_category()

    params.append(
        ("type", category)
    )

    # Weapon / Knife
    subtype = input_subtype(category)

    if subtype:

        params.append(
            ("subType", subtype)
        )

    # Exterior
    exterior = input_exterior()

    if exterior:

        params.append(
            ("exterior", exterior)
        )

    # Phase
    phase = input_phase()

    if phase:

        params.append(
            ("phase", phase)
        )

    # Rarity
    rarity = input_rarity()

    if rarity:
        params.append(
            ("rarity", rarity)
        )

    # Fade
    params.extend(
        input_fade()
    )

    # Stickers
    params.extend(
        input_stickers()
    )

    url = BASE_URL.format(
        params=urlencode(params)
    )

    return url