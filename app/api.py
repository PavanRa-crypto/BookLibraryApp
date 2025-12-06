import requests

BASE_URL = "https://www.googleapis.com/books/v1/volumes"


# -------------------- Normalize Book Data --------------------
def normalize_book(book):
    """Ensures all expected fields exist so templates never crash."""
    volume = book.get("volumeInfo", {})

    book["volumeInfo"] = {
        "title": volume.get("title", "No Title Available"),
        "authors": volume.get("authors", []),
        "description": volume.get("description", "No description available."),
        "publishedDate": volume.get("publishedDate", "N/A"),
        "categories": volume.get("categories", []),
        "imageLinks": volume.get("imageLinks", {"thumbnail": None}),
    }

    return book


# -------------------- Search Books --------------------
def search_books(query, api_key=None, start_index=0, max_results=10):
    params = {
        "q": query,
        "startIndex": start_index,
        "maxResults": max_results,
    }

    if api_key:
        params["key"] = api_key

    try:
        resp = requests.get(BASE_URL, params=params, timeout=10)
        data = resp.json()

    except Exception as e:
        print("API ERROR:", e)
        return {"items": [], "totalItems": 0}

    # No items? return empty structure
    items = data.get("items", [])
    normalized = [normalize_book(book) for book in items]

    return {
        "items": normalized,
        "totalItems": data.get("totalItems", 0)
    }


# -------------------- Get Single Book --------------------
def get_book(book_id, api_key=None):
    url = f"{BASE_URL}/{book_id}"
    params = {}

    if api_key:
        params["key"] = api_key

    try:
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code != 200:
            return None

        data = resp.json()
        return normalize_book(data)

    except Exception as e:
        print("API ERROR:", e)
        return None
