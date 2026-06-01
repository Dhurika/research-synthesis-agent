from typing import TypedDict, List, Optional

class ResearchState(TypedDict):
    query:          str               # user's original question
    papers_found:   List[dict]        # search agent fills this
    papers_read:    List[dict]        # reading agent fills this
    synthesis:      str               # synthesis agent fills this
    final_report:   str
    report_path:    str                # report agent fills this
    current_step:   str               # orchestrator tracks progress
    error:          Optional[str]     # any agent can flag an error here