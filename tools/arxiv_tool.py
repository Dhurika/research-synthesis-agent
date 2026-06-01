# # tools/arxiv_tool.py

# import arxiv
# from config.settings import MAX_PAPERS


# def fetch_papers(query: str) -> list[dict]:
#     """
#     Takes a search query
#     Returns a list of paper dicts with title, url, abstract, authors
#     """

#     print(f"ArXiv Tool: Searching for '{query}'...")

#     try:
#         # create a search object
#         search = arxiv.Search(
#             query=query,
#             max_results=MAX_PAPERS,
#             sort_by=arxiv.SortCriterion.Relevance
#         )

#         papers = []

#         # loop through results
#         for result in search.results():
#             paper = {
#                 "title":    result.title,
#                 "url":      result.pdf_url,
#                 "abstract": result.summary,
#                 "authors":  [str(a) for a in result.authors],
#                 "published": str(result.published.date())
#             }
#             papers.append(paper)
#             print(f"  Found: {result.title[:60]}...")

#         print(f"ArXiv Tool: Found {len(papers)} papers")
#         return papers

#     except Exception as e:
#         print(f"ArXiv Tool Error: {e}")
#         return []


# tools/arxiv_tool.py

import arxiv
from config.settings import MAX_PAPERS


def fetch_papers(query: str) -> list:

    print(f"ArXiv Tool: Searching for '{query}'...")

    try:
        client = arxiv.Client()  # ← new way

        search = arxiv.Search(
            query=query,
            max_results=MAX_PAPERS,
            sort_by=arxiv.SortCriterion.Relevance
        )

        papers = []

        for result in client.results(search):  # ← client.results() not search.results()
            paper = {
                "title":     result.title,
                "url":       result.pdf_url,
                "abstract":  result.summary,
                "authors":   [str(a) for a in result.authors],
                "published": str(result.published.date())
            }
            papers.append(paper)
            print(f"  Found: {result.title[:60]}...")

        print(f"ArXiv Tool: Found {len(papers)} papers")
        return papers

    except Exception as e:
        print(f"ArXiv Tool Error: {e}")
        return []