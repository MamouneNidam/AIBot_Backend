import json

KNOWLEDGEBASE_PATH = "knowledgebase.json"

OUTFIT_ORDER = ["couvre-chef", "haut", "bas", "chaussures", "accessoire"]


def load_wardrobe() -> list:
    with open(KNOWLEDGEBASE_PATH, "r") as f:
        data = json.load(f)
    return data["items"]


def get_item_by_id(item_id: str) -> dict | None:
    items = load_wardrobe()
    for item in items:
        if item["id"] == item_id:
            return item
    return None


def get_items_by_ids(ids: list[str]) -> list[dict]:
    items = load_wardrobe()
    return [item for item in items if item["id"] in ids]


def sort_items_for_outfit(items: list[dict]) -> list[dict]:
    type_to_category = {
        "accessoire": "accessoire",
        "haut": "haut",
        "bas": "bas",
        "chaussures": "chaussures",
        "ensemble": "haut",
    }

    order_map = {cat: i for i, cat in enumerate(OUTFIT_ORDER)}

    def get_order(item):
        item_type = item.get("type", "autre")
        category = type_to_category.get(item_type, "accessoire")
        return order_map.get(category, 99)

    return sorted(items, key=get_order)


def get_random_wardrobe(count_per_category: int = 8) -> list[dict]:
    import random
    items = load_wardrobe()

    by_type = {}
    for item in items:
        t = item["type"]
        if t not in by_type:
            by_type[t] = []
        by_type[t].append(item)

    selected = []
    for type_items in by_type.values():
        if len(type_items) <= count_per_category:
            selected.extend(type_items)
        else:
            selected.extend(random.sample(type_items, count_per_category))

    return selected


def format_wardrobe_for_prompt(items: list[dict] = None) -> str:
    if items is None:
        items = load_wardrobe()

    formatted = "GARDE-ROBE DISPONIBLE :\n"

    by_type = {}
    for item in items:
        t = item["type"]
        if t not in by_type:
            by_type[t] = []
        by_type[t].append(item)

    for item_type, type_items in by_type.items():
        formatted += f"\n{item_type.upper()} :\n"
        for item in type_items:
            formatted += f"- [{item['id']}] {item['name']} ({item['color']})\n"

    return formatted
