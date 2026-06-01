from graph.state import ResearchState

def orchestrator(state: ResearchState) -> dict:

    # first check — did anything go wrong?
    if state.get("error"):
        print(f"Error occurred: {state['error']}")
        return {"current_step": "error"}

    # step 1 — nothing searched yet → go search
    if not state.get("papers_found"):
        print("Orchestrator: No papers found yet → sending to Search Agent")
        return {"current_step": "search"}

    # step 2 — papers found but not read yet → go read
    if not state.get("papers_read"):
        print("Orchestrator: Papers found → sending to Reading Agent")
        return {"current_step": "read"}

    # step 3 — papers read but not synthesized → go synthesize
    if not state.get("synthesis"):
        print("Orchestrator: Papers read → sending to Synthesis Agent")
        return {"current_step": "synthesize"}

    # step 4 — synthesized but no report yet → go report
    if not state.get("final_report"):
        print("Orchestrator: Synthesis done → sending to Report Agent")
        return {"current_step": "report"}

    # everything done
    print("Orchestrator: All steps complete → ending")
    return {"current_step": "done"}