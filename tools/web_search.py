import os
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY not found in .env file")

client = TavilyClient(api_key=TAVILY_API_KEY)


def search_single_query(query, max_results=5):
    """
    Search one query using Tavily.
    """

    response = client.search(
        query=query,
        search_depth="advanced",
        max_results=max_results,
        include_answer=False,
        include_raw_content=False
    )

    results = response.get("results", [])

    cleaned_results = []

    for result in results:
        cleaned_results.append({
            "title": result.get("title", ""),
            "url": result.get("url", ""),
            "content": result.get("content", ""),
            "score": result.get("score", 0),
            "query": query
        })

    return cleaned_results


def search_multiple_queries(queries, max_results=5):
    """
    Search multiple queries and combine all results.
    """

    all_results = []

    for query in queries:
        print(f"\nSearching: {query}")

        try:
            results = search_single_query(
                query,
                max_results=max_results
            )

            print(f"Found {len(results)} results")

            all_results.extend(results)

        except Exception as error:
            print(f"Search failed for '{query}': {error}")

    return all_results


def remove_duplicate_urls(results):
    """
    Remove duplicate websites from combined search results.
    """

    unique_results = []
    seen_urls = set()

    for result in results:
        url = result.get("url", "").strip()

        if not url:
            continue

        if url not in seen_urls:
            seen_urls.add(url)
            unique_results.append(result)

    return unique_results


if __name__ == "__main__":

    test_queries = [
        "online learning student engagement academic performance",
        "online learning student engagement motivation factors",
        "online learning student engagement technical issues",
        "online learning student engagement social isolation",
        "online learning student engagement teacher support"
    ]

    results = search_multiple_queries(
        test_queries,
        max_results=3
    )

    results = remove_duplicate_urls(results)

    print("\n" + "=" * 60)
    print("FINAL UNIQUE SEARCH RESULTS")
    print("=" * 60)

    print(f"\nTotal unique sources: {len(results)}\n")

    for index, result in enumerate(results, start=1):

        print(f"{index}. {result['title']}")
        print(f"   URL: {result['url']}")
        print(f"   Query: {result['query']}")
        print()