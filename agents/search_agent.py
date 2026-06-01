# agents/search_agent.py

from langchain_google_genai import ChatGoogleGenerativeAI
from graph.state import ResearchState
from tools.arxiv_tool import fetch_papers
from tools.google_search_tool import google_search_papers
from config.settings import GEMINI_API_KEY, GEMINI_MODEL


def search_agent(state: ResearchState) -> dict:
    print("\n--- Search Agent Running ---")

    query = state["query"]

    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        google_api_key=GEMINI_API_KEY,
        temperature=0
    )

    refinement_prompt = f"""
    The user wants to research: "{query}"
    
    Generate 3 specific academic search keywords or phrases for this topic.
    Return ONLY the keywords, one per line. Nothing else.
    """

    response = llm.invoke(refinement_prompt)
    refined_queries = response.content.strip().split("\n")
    refined_queries = [q.strip() for q in refined_queries if q.strip()]

    print(f"Search Agent: Refined queries → {refined_queries}")

    all_papers = []
    seen_urls = set()

    # use only first refined query — keeps total at MAX_PAPERS (8)
    for q in refined_queries[:1]:
        arxiv_results = fetch_papers(q)
        for paper in arxiv_results:
            if paper["url"] not in seen_urls:
                seen_urls.add(paper["url"])
                all_papers.append(paper)

        google_results = google_search_papers(q)
        for paper in google_results:
            if paper["url"] not in seen_urls:
                seen_urls.add(paper["url"])
                all_papers.append(paper)

    # fallback — if nothing found, try original query directly
    if not all_papers:
        print("Search Agent: Refined query returned nothing, trying original query...")
        all_papers = fetch_papers(query)

    # still nothing — flag error
    if not all_papers:
        return {
            "papers_found": [],
            "error": f"No papers found for query: {query}. Try a shorter or simpler query."
        }

    print(f"Search Agent: Total {len(all_papers)} papers found")

    return {
        "papers_found": all_papers,
        "current_step": "read"
    }