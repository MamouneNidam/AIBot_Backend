import httpx

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

CITIES = {
    "lyon": {"lat": 45.76, "lon": 4.84},
    "paris": {"lat": 48.85, "lon": 2.35},
    "marseille": {"lat": 43.30, "lon": 5.37},
    "toulouse": {"lat": 43.60, "lon": 1.44},
    "nice": {"lat": 43.71, "lon": 7.26},
    "nantes": {"lat": 47.22, "lon": -1.55},
    "bordeaux": {"lat": 44.84, "lon": -0.58},
    "lille": {"lat": 50.63, "lon": 3.06},
    "strasbourg": {"lat": 48.57, "lon": 7.75},
}

WEATHER_CODES = {
    0: "ensoleillé",
    1: "plutôt dégagé",
    2: "partiellement nuageux",
    3: "couvert",
    45: "brouillard",
    48: "brouillard givrant",
    51: "bruine légère",
    53: "bruine",
    55: "bruine dense",
    61: "pluie légère",
    63: "pluie",
    65: "pluie forte",
    66: "pluie verglaçante légère",
    67: "pluie verglaçante",
    71: "neige légère",
    73: "neige",
    75: "neige forte",
    77: "grésil",
    80: "averses légères",
    81: "averses",
    82: "averses violentes",
    85: "averses de neige légères",
    86: "averses de neige",
    95: "orage",
    96: "orage avec grêle légère",
    99: "orage avec grêle",
}


def get_condition(code: int) -> str:
    return WEATHER_CODES.get(code, "conditions inconnues")


async def get_weather(city: str = "lyon", postal_code: str = "69000") -> dict | None:

    coords = CITIES.get(city.lower())

    if coords is None:
        print(f"Ville '{city}' non configurée")
        return None

    params = {
        "latitude": coords["lat"],
        "longitude": coords["lon"],
        "current_weather": True,
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(OPEN_METEO_URL, params=params)

    if response.status_code != 200:
        print(f"Erreur API : {response.status_code}")
        return None

    data = response.json()
    current = data["current_weather"]

    return {
        "temperature": f"{current['temperature']}°C",
        "condition": get_condition(current["weathercode"]),
        "wind": f"{current['windspeed']} km/h",
    }
