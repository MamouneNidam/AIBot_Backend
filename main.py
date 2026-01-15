import re
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from ollama_client import ask
from weather_scraper import get_weather
from session import Session
from wardrobe import get_items_by_ids
from spritesheet import create_spritesheet
from asos_scraper import search_asos, format_asos_results

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/weather")
async def weather(city: str = "lyon"):

    data = await get_weather(city)

    if data is None:
        return {
            "success": False,
            "error": "Impossible de récupérer la météo"
        }

    return {
        "success": True,
        "city": city,
        "temperature": data["temperature"],
        "condition": data["condition"],
        "wind": data["wind"],
    }


def extract_budget(text: str) -> int | None:
    patterns = [
        r"(\d+)\s*(?:€|euros?|eur)",
        r"(?:€|euros?)\s*(\d+)",
        r"(\d+)\s*(?:max|maximum)",
        r"(\d+)"
    ]

    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            return int(match.group(1))

    return None


@app.websocket("/ws")
async def chat(websocket: WebSocket):

    await websocket.accept()

    session = Session()
    session.log("Client WebSocket connecté")

    try:
        while True:
            message = await websocket.receive()

            if message["type"] == "websocket.disconnect":
                break

            question = message.get("text")
            if not question:
                continue

            if session.waiting_for_budget:
                budget = extract_budget(question)

                if budget:
                    session.log(f"Budget détecté : {budget}€ pour {session.missing_item}")

                    products = await search_asos(session.missing_item, max_price=budget)
                    response = format_asos_results(products, session.missing_item)

                    session.waiting_for_budget = False
                    session.missing_item = None
                else:
                    response = "J'ai pas compris ton budget. Dis-moi un montant en euros, genre '50€' ou '100 euros max'."

                await websocket.send_text(response)
                continue

            response = await ask(question, session)
            session.log(f"État actuel : {session.summary()}")

            missing_match = re.search(r"MISSING\s*:\s*(.+?)(?:\n|$)", response)

            if missing_match:
                session.missing_item = missing_match.group(1).strip()
                session.waiting_for_budget = True
                session.log(f"Article manquant détecté : {session.missing_item}")

                response = re.sub(r"\s*MISSING\s*:.+?(?:\n|$)", "", response)
                response = response.strip() + "\n\nC'est quoi ton budget max ?"

                await websocket.send_text(response)
                continue

            outfit_match = re.search(r"OUTFIT\s*:\s*\[?([0-9,\s]+)\]?", response)
            spritesheet_path = None

            if outfit_match:
                ids = [id.strip() for id in outfit_match.group(1).split(",")]
                items = get_items_by_ids(ids)

                if items:
                    spritesheet_path = await create_spritesheet(items)
                    session.log(f"Spritesheet créé : {spritesheet_path}")

                response = re.sub(r"\s*OUTFIT\s*:\s*\[?[0-9,\s]+\]?", "", response)

            if spritesheet_path:
                await websocket.send_json({
                    "type": "outfit",
                    "message": response.strip(),
                    "spritesheet": spritesheet_path,
                    "items": [{"id": item["id"], "name": item["name"], "image_url": item["image_url"]} for item in items]
                })
            else:
                await websocket.send_text(response)

    except WebSocketDisconnect:
        session.log("Client WebSocket déconnecté")
    except Exception as e:
        session.log(f"Erreur WebSocket : {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
