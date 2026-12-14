
import requests
from bs4 import BeautifulSoup


def search_web(query, max_results=7):
    results = []

    try:
        url = "https://html.duckduckgo.com/html/"

        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.post(
            url,
            data={"q": query},
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        for item in soup.select(".result")[:max_results]:
            title_element = item.select_one(".result__title a")
            snippet_element = item.select_one(".result__snippet")

            if title_element:
                results.append({
                    "title": title_element.get_text(strip=True),
                    "url": title_element.get("href", ""),
                    "snippet": (
                        snippet_element.get_text(strip=True)
                        if snippet_element else "No description"
                    )
                })

        return results

    except requests.RequestException as e:
        print(f"Network error: {e}")
        return []

    except Exception as e:
        print(f"Search error: {e}")
        return []


if __name__ == "__main__":
    query = input("Enter your research question: ")

    results = search_web(query)

    if results:
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result['title']}")
            print(f"URL: {result['url']}")
            print(f"Description: {result['snippet']}")
    else:
        print("No results found. Please try again.")
