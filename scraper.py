from patchright.sync_api import sync_playwright
import json

from config import SAVE_PATH, PROXY


def search_json(response):
    url = response.url
    if "/2.0/market/sell-orders" not in url:
        return
    try:
        data = response.json()
        with open(
            SAVE_PATH,
            "a",
            encoding="utf-8"
        ) as f:

            for item in data["items"]:
                f.write(json.dumps(item,ensure_ascii=False)+ "\n")
        print("SAVE")

    except Exception as e:
        print("ERROR", e)



def get_url(p, url):
    browser = None
    context = None
    try:    
        browser = p.chromium.launch(
            headless=False,
            proxy=PROXY
        )

        context = browser.new_context()
        page = context.new_page()

        page.on(
            "response",
            search_json
        )

        page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=60000
        )

        page.wait_for_timeout(15000)
        page.wait_for_timeout(3000)

        cookie_button = page.locator(
            "div.csm_9eba4913.csm_55ae45fa.csm_3fd0c435 button:last-child"
        )

        cookie_button.click()
        print("Cookie accept")

        container = page.locator(
            ".csm_d6cc96c6" # ".csm_54727cda"
        )

        for i in range(10):
            container.hover()
            page.mouse.wheel(0,1500)
            page.wait_for_timeout(3000)

        return page, context, browser

    except Exception:
        if context:
            context.close()
        if browser:
            browser.close()
        raise

def start(URL):
    browser = None
    context = None

    with sync_playwright() as p:
        try:
            page, context, browser = get_url(p,URL)
            input("Press Enter")

        finally:
            if browser:
                browser.close()
