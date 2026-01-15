import httpx
from bs4 import BeautifulSoup

ASOS_SEARCH_URL = "https://www.asos.com/fr/search/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
}


async def search_asos(query: str, max_price: int = None, limit: int = 5) -> list[dict]:
    params = {"q": query}

    if max_price:
        params["price_max"] = str(max_price)

    print(f"[ASOS] Recherche: '{query}' (max {max_price}€)")
    print(f"[ASOS] URL: {ASOS_SEARCH_URL}?q={query}")

    try:
        async with httpx.AsyncClient(timeout=30.0, headers=HEADERS) as client:
            response = await client.get(ASOS_SEARCH_URL, params=params, follow_redirects=True)

            print(f"[ASOS] Status: {response.status_code}")
            print(f"[ASOS] URL finale: {response.url}")

            if response.status_code != 200:
                print(f"[ASOS] Erreur HTTP {response.status_code}")
                return []

            soup = BeautifulSoup(response.text, "html.parser")

            products = []

            articles = soup.select("article[data-auto-id='productTile']")
            print(f"[ASOS] Articles trouvés avec 'productTile': {len(articles)}")

            if len(articles) == 0:
                all_articles = soup.select("article")
                print(f"[ASOS] Total articles génériques: {len(all_articles)}")

                divs_product = soup.select("div[class*='product']")
                print(f"[ASOS] Divs avec 'product': {len(divs_product)}")

            for article in articles[:limit]:
                try:
                    link_tag = article.select_one("a[href]")
                    img_tag = article.select_one("img")
                    price_tag = article.select_one("[data-auto-id='productTilePrice']")

                    if not link_tag:
                        continue

                    href = link_tag.get("href", "")
                    if not href.startswith("http"):
                        href = "https://www.asos.com" + href

                    name = img_tag.get("alt", "Article") if img_tag else "Article"
                    image_url = img_tag.get("src", "") if img_tag else ""

                    price_text = price_tag.get_text(strip=True) if price_tag else "Prix inconnu"

                    products.append({
                        "name": name,
                        "price": price_text,
                        "url": href,
                        "image_url": image_url
                    })

                except Exception as e:
                    print(f"[ASOS] Erreur parsing article : {e}")
                    continue

            return products

    except httpx.TimeoutException:
        print("[ASOS] Timeout - le site met trop de temps")
        return []
    except Exception as e:
        print(f"[ASOS] Erreur: {e}")
        return []


def format_asos_results(products: list[dict], query: str) -> str:
    if not products:
        return f"Désolé, j'ai pas trouvé de '{query}' sur ASOS. Essaie avec un autre terme ?"

    result = f"Voilà ce que j'ai trouvé pour '{query}' :\n\n"

    for i, product in enumerate(products, 1):
        result += f"{i}. {product['name']}\n"
        result += f"   Prix : {product['price']}\n"
        result += f"   Lien : {product['url']}\n\n"

    return result
