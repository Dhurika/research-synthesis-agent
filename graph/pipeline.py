from langgraph.graph import StateGraph, END
from graph.state import ResearchState

def build_graph(search_fn, reading_fn, synthesis_fn, report_fn, orchestrator_fn):

    graph = StateGraph(ResearchState)

    # add each agent as a node
    graph.add_node("orchestrator",    orchestrator_fn)
    graph.add_node("search_agent",    search_fn)
    graph.add_node("reading_agent",   reading_fn)
    graph.add_node("synthesis_agent", synthesis_fn)
    graph.add_node("report_agent",    report_fn)

    # start always goes to orchestrator
    graph.set_entry_point("orchestrator")

    # orchestrator decides who goes next based on current_step
    graph.add_conditional_edges(
        "orchestrator",
        route_next,        # function below
        {
            "search":    "search_agent",
            "read":      "reading_agent",
            "synthesize":"synthesis_agent",
            "report":    "report_agent",
            "done":      END,
            "error":     END,
        }
    )

    # after each agent — always go back to orchestrator
    graph.add_edge("search_agent",    "orchestrator")
    graph.add_edge("reading_agent",   "orchestrator")
    graph.add_edge("synthesis_agent", "orchestrator")
    graph.add_edge("report_agent",    "orchestrator")

    return graph.compile()


def route_next(state: ResearchState) -> str:
    # orchestrator sets current_step — this function reads it
    # and tells LangGraph which node to go to next
    if state.get("error"):
        return "error"
    return state.get("current_step", "done")