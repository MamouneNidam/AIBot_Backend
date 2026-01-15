import os
import httpx
from io import BytesIO
from PIL import Image
from datetime import datetime
from wardrobe import sort_items_for_outfit

RESULT_DIR = os.path.join(os.path.dirname(__file__), "result")

ITEM_WIDTH = 150
ITEM_HEIGHT = 180
PADDING = 10


def ensure_result_dir():
    if not os.path.exists(RESULT_DIR):
        os.makedirs(RESULT_DIR)


async def download_image(url: str) -> Image.Image | None:
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, follow_redirects=True)
            if response.status_code == 200:
                return Image.open(BytesIO(response.content))
            else:
                print(f"[Spritesheet] Erreur téléchargement image {url} : HTTP {response.status_code}")
    except httpx.TimeoutException:
        print(f"[Spritesheet] Timeout téléchargement image {url}")
    except Exception as e:
        print(f"[Spritesheet] Erreur téléchargement image {url} : {e}")
    return None


async def create_spritesheet(items: list[dict]) -> str | None:
    ensure_result_dir()

    sorted_items = sort_items_for_outfit(items)

    images = []

    for item in sorted_items:
        url = item.get("image_url")
        if not url:
            continue

        img = await download_image(url)
        if img is None:
            continue

        img = img.convert("RGBA")
        img.thumbnail((ITEM_WIDTH, ITEM_HEIGHT), Image.Resampling.LANCZOS)
        images.append((item.get("type", "autre"), img))

    if not images:
        return None

    total_height = sum(img.height + PADDING for _, img in images) - PADDING
    max_width = max(img.width for _, img in images)

    spritesheet = Image.new("RGBA", (max_width + 40, total_height + 40), (255, 255, 255, 255))

    y_offset = 20
    for item_type, img in images:
        x_offset = (max_width + 40 - img.width) // 2
        spritesheet.paste(img, (x_offset, y_offset), img)
        y_offset += img.height + PADDING

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{RESULT_DIR}/outfit_{timestamp}.png"
    spritesheet.save(filename)

    return filename
