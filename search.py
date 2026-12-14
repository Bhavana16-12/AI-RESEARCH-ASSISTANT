
import logging
from ddgs import DDGS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def search_web(query, max_results=7):

    if not query or not query.strip():
        raise ValueError("Please enter a research question.")

    # Try each provider separately.
    # Do not combine providers into one backend string.
    backends = [
        "bing",
        "brave",
        "google",
        "duckduckgo",
        "yahoo"
    ]

    errors = []

    for backend in backends:
        try:
            logger.info("Trying search provider: %s", backend)

            with DDGS(timeout=25) as ddgs:
                results = ddgs.text(
                    query.strip(),
                    region="in-en",
                    safesearch="moderate",
                    max_results=max_results,
                    backend=backend
                )

            sources = []

            for item in results or []:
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
                    "Found %d sources using %s",
                    len(sources),
                    backend
                )
                return sources

        except Exception as error:
            logger.warning("%s failed: %s", backend, error)
            errors.append(f"{backend}: {error}")

    raise RuntimeError(
        "All search providers failed. " + " | ".join(errors)
        if errors else
        "No search provider returned usable results."
    )


if __name__ == "__main__":
    question = input("Enter your research question: ")

    try:
        sources = search_web(question)

        for i, source in enumerate(sources, 1):
            print(f"\n{i}. {source['title']}")
            print(source["url"])
            print(source["snippet"])

    except Exception as error:
        print("Search error:", error)
