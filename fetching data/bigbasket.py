from playwright.sync_api import sync_playwright
import json

SEARCH_TERMS = [
    "milk",
    "curd",
    "paneer",
    "tofu",
    "Yoghurt"
]

def get_text(card, selector):
    """Safely extract text from a locator."""
    locator = card.locator(selector)
    if locator.count() > 0:
        text = locator.first.text_content()
        return text.strip() if text else ""
    return ""

def run(playwright):
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    all_products = []

    for query in SEARCH_TERMS:
        print(f"\nScraping: {query}")

        url = f"https://www.bigbasket.com/ps/?q={query}"
        page.goto(url)

        # Wait until product cards appear
        page.wait_for_selector(".bFjDCO", timeout=30000)

        product_cards = page.locator(".bFjDCO")

        print(f"Found {product_cards.count()} products")

        for i in range(product_cards.count()):
            card = product_cards.nth(i)

            product = {
                "brand": get_text(card, ".gGuxrf"),
                "product": get_text(card, ".h-10.w-full"),
                "quantity": get_text(card, ".py-1\\.5.xl\\:py-1"),
                "price": get_text(card, ".jnBJRV.hpkXHR") or "N/A",
                "category": query,
                "source": "BigBasket"
            }

            all_products.append(product)

    print("\n============================")
    print(f"Total Products: {len(all_products)}")
    print("============================")

    # Print all products
    for product in all_products:
        print(product)

    # Save to JSON
    with open("bigbasket_products.json", "w", encoding="utf-8") as f:
        json.dump(all_products, f, indent=4, ensure_ascii=False)

    print("\nData saved to bigbasket_products.json")

    context.close()
    browser.close()

with sync_playwright() as playwright:
    run(playwright)