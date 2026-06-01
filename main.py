# main.py

from graph.pipeline import build_graph
from agents.orchestrator import orchestrator
from agents.search_agent import search_agent
from agents.reading_agent import reading_agent
from agents.synthesis_agent import synthesis_agent
from agents.report_agent import report_agent


def run(query: str):

    print("\n" + "="*60)
    print(f"  Research Synthesis Agent")
    print(f"  Query: {query}")
    print("="*60 + "\n")

    # build the graph
    pipeline = build_graph(
        search_fn=search_agent,
        reading_fn=reading_agent,
        synthesis_fn=synthesis_agent,
        report_fn=report_agent,
        orchestrator_fn=orchestrator
    )

    # initial state — only query is set, everything else empty
    initial_state = {
        "query":        query,
        "papers_found": [],
        "papers_read":  [],
        "synthesis":    "",
        "final_report": "",
        "current_step": "search",
        "error":        None
    }

    # run the pipeline
    final_state = pipeline.invoke(initial_state)

    # check for errors
    if final_state.get("error"):
        print(f"\nPipeline Error: {final_state['error']}")
        return

    print("\n" + "="*60)
    print("  DONE — Literature Review Generated")
    print("="*60)
    print(final_state["final_report"])


if __name__ == "__main__":
    query = input("Enter your research question: ")
    run(query)