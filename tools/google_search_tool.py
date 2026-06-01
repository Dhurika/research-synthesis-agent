import requests
from config.settings import GOOGLE_API_KEY, GOOGLE_CSE_ID

def google_search_papers(query: str) -> list[dict]:
    """
    Searches the web using Google Custom Search API
    Returns a list of result dicts with title, url, snippet
    """

    print(f"Google Search Tool: Searching for '{query}'...")

    try:
        # Google Custom Search API endpoint
        url = "https://www.googleapis.com/customsearch/v1"

        # parameters for the request
        params = {
            "key": GOOGLE_API_KEY,    # your Google API key
            "cx":  GOOGLE_CSE_ID,     # your custom search engine ID
            "q":   query,             # the search query
            "num": 10                 # max results (Google allows max 10 per call)
        }

        response = requests.get(url, params=params)
        response.raise_for_status()   # raises error if status != 200

        data = response.json()

        results = []

        # Google returns results under "items" key
        for item in data.get("items", []):
            result = {
                "title":   item.get("title", ""),
                "url":     item.get("link", ""),
                "snippet": item.get("snippet", ""),  # short description
                "source":  "google"                  # tag so we know where it came from
            }
            results.append(result)
            print(f"  Found: {item.get('title', '')[:60]}...")

        print(f"Google Search Tool: Found {len(results)} results")
        return results

    except Exception as e:
        print(f"Google Search Tool Error: {e}")
        return []