from langchain_google_genai import ChatGoogleGenerativeAI
from graph.state import ResearchState
from tools.pdf_tool import extract_text_from_pdf
from config.settings import GEMINI_API_KEY, GEMINI_MODEL


def reading_agent(state: ResearchState) -> dict:
    """
    Goes through each paper in papers_found
    Downloads PDF, extracts text
    Sends to Gemini to extract structured info
    Writes papers_read to state
    """

    print("\n--- Reading Agent Running ---")

    papers_found = state["papers_found"]
    query = state["query"]

    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        google_api_key=GEMINI_API_KEY,
        temperature=0
    )

    papers_read = []

    for i, paper in enumerate(papers_found):
        print(f"Reading Agent: Processing paper {i+1}/{len(papers_found)} — {paper['title'][:50]}...")

        # step 1 — get text
        # for google results we only have snippet, no PDF
        # for arxiv results we have a PDF url
        if paper.get("url", "").endswith(".pdf") or "arxiv" in paper.get("url", ""):
            raw_text = extract_text_from_pdf(paper["url"])
        else:
            # google result — use snippet as text
            raw_text = paper.get("snippet", "") or paper.get("abstract", "")

        # skip if no text at all
        if not raw_text.strip():
            print(f"  Skipping — no text extracted")
            continue

        # step 2 — send to Gemini to extract structured info
        extraction_prompt = f"""
        You are a research assistant. Read the following paper text and extract key information.
        
        Research Question: {query}
        
        Paper Title: {paper['title']}
        
        Paper Text:
        {raw_text[:8000]}
        
        Extract and return EXACTLY in this format:
        
        METHODS: [what approach/technique did the paper use?]
        RESULTS: [what were the key findings or outcomes?]
        LIMITATIONS: [what limitations did the authors mention?]
        KEY_CLAIM: [one sentence — the single most important claim of this paper]
        RELEVANCE: [high/medium/low — how relevant is this to the research question?]
        """

        try:
            response = llm.invoke(extraction_prompt)
            extracted = response.content.strip()

            # build the enriched paper dict
            papers_read.append({
                "title":     paper["title"],
                "url":       paper["url"],
                "extracted": extracted,
                "authors":   paper.get("authors", []),
                "published": paper.get("published", ""),
            })

            print(f"  Done — extracted info from {paper['title'][:50]}")

        except Exception as e:
            print(f"  Gemini extraction failed for {paper['title'][:50]}: {e}")
            continue

    # if nothing was readable at all
    if not papers_read:
        return {
            "papers_read": [],
            "error": "Could not extract text from any paper"
        }

    print(f"Reading Agent: Successfully read {len(papers_read)} papers")

    return {
        "papers_read": papers_read,
        "current_step": "synthesize"
    }