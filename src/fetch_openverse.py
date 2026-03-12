import requests

OPENVERSE_URL = "https://api.openverse.engineering/v1/images"

def fetch_assets(query="nature", page=1):

    params = {
        "q": query,
        "license": "cc0,by,by-sa,pdm",
        "page": page,
        "page_size": 20
    }

    try:
        response = requests.get(OPENVERSE_URL, params=params, timeout=10)

        if response.status_code != 200:
            return []

        data = response.json()

        return data.get("results", [])

    except:
        return []