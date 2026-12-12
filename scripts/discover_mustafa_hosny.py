import requests
import json
import re

def search_archive_org(query):
    print(f"Searching Archive.org for: {query}")
    url = "https://archive.org/advancedsearch.php"
    params = {
        "q": query,
        "fl[]": ["identifier", "title", "year", "description"],
        "sort[]": "year asc",
        "output": "json",
        "rows": 50
    }
    response = requests.get(url, params=params)
    if response.status_code == 200:
        return response.json().get('response', {}).get('docs', [])
    return []

def get_item_metadata(identifier):
    print(f"Fetching metadata for: {identifier}")
    url = f"https://archive.org/metadata/{identifier}"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    return {}

def discover():
    queries = [
        'title:("تأملات في كتاب الله") AND creator:("مصطفى حسني")',
        'title:("مصطفى حسني") AND mediatype:(audio)',
        'creator:("Mustafa Hosny")'
    ]
    
    results = []
    for q in queries:
        results.extend(search_archive_org(q))
    
    # Remove duplicates
    unique_results = {item['identifier']: item for item in results}.values()
    
    print(f"Found {len(unique_results)} potential items on Archive.org")
    for item in unique_results:
        print(f"- {item.get('title')} ({item.get('identifier')})")

if __name__ == "__main__":
    discover()
