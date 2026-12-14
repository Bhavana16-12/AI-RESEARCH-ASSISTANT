
import logging
from ddgs import DDGS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def search_web(query, max_results=7):
    """
    Search the web using DDGS.
    Tries automatic search first, then multiple search engines.
    Returns normalized research sources.
    """

    if not query or not query.strip():
        raise ValueError("Please enter a valid research question.")

    search_backends = [
        "auto",
        "bing,brave,google,duckduckgo"
    ]

    errors = []

    for backend in search_backends:
        try:
            logger.info("Searching with backend: %s", backend)

            with DDGS(timeout=20) as ddgs:
                results = ddgs.text(
                    query.strip(),
                    region="in-en",
                    safesearch="moderate",
                    max_results=max_results,
                    backend=backend
                )

            if results:
                sources = []

                for item in results:
                    title = item.get("title", "").strip()
                    url = item.get("href", "").strip()
                    snippet = item.get("body", "").strip()

                    if title and url.startswith(("https://", "http://")):
                        sources.append({
                            "title": title,
                            "url": url,
                            "snippet": snippet
                        })

                if sources:
                    logger.info(
                        "Successfully found %s sources",
                        len(sources)
                    )
                    return sources

        except Exception as error:
            logger.exception(
                "Search failed using %s",
                backend
            )
            errors.append(f"{backend}: {str(error)}")

    if errors:
        raise RuntimeError(
            "All web search attempts failed. Details: "
            + " | ".join(errors)
        )

    raise RuntimeError(
        "Search engines returned no usable results. "
        "Please try a different research question."
    )


if __name__ == "__main__":
    question = input("Enter your research question: ")

    try:
        results = search_web(question)

        for index, source in enumerate(results, 1):
            print(f"\n{index}. {source['title']}")
            print(source["url"])
            print(source["snippet"])

    except Exception as error:
        print(f"Search failed: {error}")
