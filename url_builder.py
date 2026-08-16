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
    min_price = input(
        "\nMinimum price (Press Enter to skip): "
    )

    max_price = input(
        "Maximum price (Press Enter to skip): "
    )

    if min_price:
        params.append(
            ("minPrice", min_price)
        )

    if max_price:
        params.append(
            ("maxPrice", max_price)
        )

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

    fade = input(
        "\nFade % (Press Enter to skip): "
    )

    if not fade:
        return []

    return [
        ("minFade", fade),
        ("maxFade", fade)
    ]


def input_rarity():
    return select_option(
        RARITY,
        "RARITY"
    )

def input_stickers():

    print("\nSTICKERS")
    print("1. With stickers")
    print("2. Without filter")

    choice = input(
        "Select: "
    )

    if choice == "1":

        return [
            ("hasStickers", "true")
        ]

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

    #Rarity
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