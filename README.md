# 🔬 Research Synthesis Agent

A multi-agent system that autonomously finds research papers, reads them, compares findings, and generates a structured literature review — powered by **Google Gemini**, **LangGraph**, and **ArXiv API**.

---

## How It Works

```
Query → Search Agent → Reading Agent → Synthesis Agent → Report Agent → PDF Report
```

| Agent | What it does |
|---|---|
| **Search Agent** | Refines your query with Gemini, fetches papers from ArXiv + Google Search |
| **Reading Agent** | Downloads PDFs, extracts methods / results / limitations via Gemini |
| **Synthesis Agent** | Compares all papers — finds consensus, contradictions, and research gaps |
| **Report Agent** | Writes a full literature review and saves it as a PDF |

---

## Stack

- [LangGraph](https://github.com/langchain-ai/langgraph) — multi-agent orchestration
- [Google Gemini](https://ai.google.dev/) (`gemini-1.5-flash`) — LLM for all agents
- [ArXiv API](https://arxiv.org/help/api) — paper search and metadata
- [Google Custom Search](https://developers.google.com/custom-search) — web paper search
- [PyMuPDF](https://pymupdf.readthedocs.io/) — PDF text extraction
- [ReportLab](https://www.reportlab.com/) — PDF report generation
- [Streamlit](https://streamlit.io/) — UI

---

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/your-username/research-synthesis-agent.git
cd research-synthesis-agent
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up environment variables
Create a `.env` file in the root:
```
GEMINI_API_KEY=your_gemini_api_key
GOOGLE_API_KEY=your_google_api_key
GOOGLE_CSE_ID=your_custom_search_engine_id
```

- Get Gemini API key → https://aistudio.google.com/app/apikey
- Get Google API key + CSE ID → https://console.cloud.google.com/apis/credentials  
  *(Enable "Custom Search API" in your project)*

### 4. Run

**Streamlit UI:**
```bash
streamlit run app.py
```

**CLI:**
```bash
python main.py "hallucination reduction techniques in LLMs"
```

---

## Project Structure

```
research-synthesis-agent/
├── agents/
│   ├── orchestrator.py       # LangGraph state graph coordinator
│   ├── search_agent.py       # Finds papers via ArXiv + Google Search
│   ├── reading_agent.py      # Extracts findings from PDFs using Gemini
│   ├── synthesis_agent.py    # Compares findings, spots gaps
│   └── report_agent.py       # Generates final PDF report
├── tools/
│   ├── arxiv_tool.py         # ArXiv API wrapper
│   ├── google_search_tool.py # Google Custom Search wrapper
│   └── pdf_tool.py           # PDF download + text extraction
├── graph/
│   ├── state.py              # Shared LangGraph state schema
│   └── pipeline.py           # Builds + compiles the LangGraph graph
├── config/
│   └── settings.py           # API keys, model config
├── outputs/                  # Generated PDF reports saved here
├── app.py                    # Streamlit UI
├── main.py                   # CLI entrypoint
└── requirements.txt
```

---

## Output

Generated reports are saved to `outputs/` as PDF files with full:
- Abstract
- Introduction
- Current State of Research
- Key Themes & Approaches
- Contradictions & Debates
- Research Gaps & Future Directions
- Conclusion
- References
