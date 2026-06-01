# agents/synthesis_agent.py

from langchain_google_genai import ChatGoogleGenerativeAI
from graph.state import ResearchState
from config.settings import GEMINI_API_KEY, GEMINI_MODEL


def synthesis_agent(state: ResearchState) -> dict:
    """
    Takes all papers_read
    Sends everything to Gemini at once
    Asks Gemini to compare, find consensus, contradictions, gaps
    Writes synthesis to state
    """

    print("\n--- Synthesis Agent Running ---")

    papers_read = state["papers_read"]
    query = state["query"]

    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        google_api_key=GEMINI_API_KEY,
        temperature=0
    )

    # build a combined summary of all papers for Gemini
    papers_text = ""
    for i, paper in enumerate(papers_read):
        papers_text += f"""
---
PAPER {i+1}: {paper['title']}
AUTHORS: {', '.join(paper.get('authors', ['Unknown']))}
PUBLISHED: {paper.get('published', 'Unknown')}

{paper['extracted']}
---
"""

    synthesis_prompt = f"""
    You are a senior research analyst. Below are summaries of {len(papers_read)} research papers 
    on the topic: "{query}"
    
    {papers_text}
    
    Now provide a deep synthesis of these papers. Structure your response EXACTLY like this:
    
    CONSENSUS:
    [What do most or all papers agree on? What findings are consistent across papers?]
    
    CONTRADICTIONS:
    [Where do papers disagree? What conflicting findings or approaches exist?]
    
    RESEARCH_GAPS:
    [What questions remain unanswered? What did no paper address? What should future research explore?]
    
    KEY_THEMES:
    [What are the 3-5 major themes or trends across all these papers?]
    
    STRONGEST_PAPER:
    [Which paper made the most significant contribution and why?]
    
    OVERALL_SUMMARY:
    [A 3-4 sentence summary of the current state of research on this topic]
    """

    try:
        print(f"Synthesis Agent: Sending {len(papers_read)} papers to Gemini for synthesis...")
        response = llm.invoke(synthesis_prompt)
        synthesis = response.content.strip()

        print("Synthesis Agent: Synthesis complete")

        return {
            "synthesis":    synthesis,
            "current_step": "report"
        }

    except Exception as e:
        return {
            "synthesis": "",
            "error": f"Synthesis failed: {str(e)}"
        }