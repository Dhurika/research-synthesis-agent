# agents/report_agent.py

import os
import re
from datetime import datetime
from fpdf import FPDF
from langchain_google_genai import ChatGoogleGenerativeAI
from graph.state import ResearchState
from config.settings import GEMINI_API_KEY, GEMINI_MODEL


def report_agent(state: ResearchState) -> dict:
    print("\n--- Report Agent Running ---")

    synthesis   = state["synthesis"]
    papers_read = state["papers_read"]
    query       = state["query"]

    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        google_api_key=GEMINI_API_KEY,
        temperature=0.2
    )

    # build references section
    references = ""
    for i, paper in enumerate(papers_read):
        authors = ', '.join(paper.get('authors', ['Unknown']))[:60]
        references += f"{i+1}. {paper['title']} — {authors} ({paper.get('published', 'n.d.')})\n"
        references += f"   {paper['url']}\n\n"

    report_prompt = f"""
    You are an expert academic writer. Write a comprehensive literature review based on the 
    research question and synthesis provided below.
    
    Research Question: {query}
    
    Research Synthesis:
    {synthesis}
    
    Number of Papers Reviewed: {len(papers_read)}
    
    Write a full literature review in markdown format with EXACTLY this structure:
    
    # Literature Review: [title based on research question]
    
    ## Abstract
    [150 word summary of the entire review]
    
    ## 1. Introduction
    [Why is this topic important? What is the scope of this review?]
    
    ## 2. Current State of Research
    [What does the field currently know? Cover the consensus findings]
    
    ## 3. Key Themes and Approaches
    [Break down the major themes and methodological approaches]
    
    ## 4. Contradictions and Debates
    [Where does the field disagree? What are the open debates?]
    
    ## 5. Research Gaps and Future Directions
    [What is missing? What should researchers focus on next?]
    
    ## 6. Conclusion
    [Wrap up — what does this body of research tell us overall?]
    
    ## References
    {references}
    
    Write in a clear, academic but readable tone. Use markdown formatting properly.
    """

    try:
        print("Report Agent: Generating literature review...")
        response = llm.invoke(report_prompt)
        final_report = response.content.strip()

        # ── save as PDF ──
        timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_query = query[:30].replace(" ", "_").replace("/", "_")
        filename   = f"outputs/report_{safe_query}_{timestamp}.pdf"

        os.makedirs("outputs", exist_ok=True)

        pdf = FPDF()
        pdf.set_margins(20, 20, 20)
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=20)

        # clean markdown symbols for PDF
        lines = final_report.split('\n')

        for line in lines:
            stripped = line.strip()

            if not stripped:
                pdf.ln(4)
                continue

            # H1
            if stripped.startswith('# ') and not stripped.startswith('## '):
                pdf.set_font("Helvetica", 'B', 18)
                pdf.set_text_color(26, 115, 232)
                clean = stripped[2:]
                try:
                    pdf.multi_cell(0, 10, clean)
                except:
                    pdf.multi_cell(0, 10, clean.encode('latin-1', 'replace').decode('latin-1'))
                pdf.ln(4)

            # H2
            elif stripped.startswith('## '):
                pdf.set_font("Helvetica", 'B', 14)
                pdf.set_text_color(30, 30, 30)
                clean = stripped[3:]
                pdf.ln(6)
                try:
                    pdf.multi_cell(0, 9, clean)
                except:
                    pdf.multi_cell(0, 9, clean.encode('latin-1', 'replace').decode('latin-1'))
                pdf.ln(2)
                # underline
                pdf.set_draw_color(26, 115, 232)
                pdf.set_line_width(0.5)
                pdf.line(pdf.get_x(), pdf.get_y(), pdf.get_x() + 170, pdf.get_y())
                pdf.ln(3)

            # H3
            elif stripped.startswith('### '):
                pdf.set_font("Helvetica", 'B', 12)
                pdf.set_text_color(60, 60, 60)
                clean = stripped[4:]
                try:
                    pdf.multi_cell(0, 8, clean)
                except:
                    pdf.multi_cell(0, 8, clean.encode('latin-1', 'replace').decode('latin-1'))
                pdf.ln(2)

            # bullet
            elif stripped.startswith('- ') or stripped.startswith('* '):
                pdf.set_font("Helvetica", '', 10)
                pdf.set_text_color(40, 40, 40)
                clean = '  •  ' + stripped[2:]
                clean = re.sub(r'\*\*(.+?)\*\*', r'\1', clean)
                clean = re.sub(r'\*(.+?)\*', r'\1', clean)
                try:
                    pdf.multi_cell(0, 7, clean)
                except:
                    pdf.multi_cell(0, 7, clean.encode('latin-1', 'replace').decode('latin-1'))

            # normal paragraph
            else:
                pdf.set_font("Helvetica", '', 10)
                pdf.set_text_color(40, 40, 40)
                clean = re.sub(r'\*\*(.+?)\*\*', r'\1', stripped)
                clean = re.sub(r'\*(.+?)\*', r'\1', clean)
                clean = re.sub(r'`(.+?)`', r'\1', clean)
                try:
                    pdf.multi_cell(0, 7, clean)
                except:
                    pdf.multi_cell(0, 7, clean.encode('latin-1', 'replace').decode('latin-1'))
                pdf.ln(2)

        pdf.output(filename)
        print(f"Report Agent: PDF saved to {filename}")

        return {
            "final_report": final_report,
            "report_path":  filename,
            "current_step": "done"
        }

    except Exception as e:
        print(f"Report Agent Error: {e}")
        return {
            "final_report": "",
            "error": f"Report generation failed: {str(e)}"
        }