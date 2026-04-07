# ResearchAgent

An autonomous research agent built with the **Anthropic Claude API** and the **ReAct (Reasoning + Acting)** pattern. Give it a research question — it searches the web, reads pages, synthesizes findings, and saves a structured Markdown report without any further input.

---

## How It Works

The agent runs a **Thought → Action → Observation** loop powered by Claude's tool use:

1. Claude reasons about what it needs to find
2. It calls a tool (`web_search`, `fetch_page`, or `save_file`)
3. It reads the result and decides the next step
4. Repeats until the report is written and saved to disk

```
User query
    │
    ▼
┌──────────────────────────────────────┐
│         Claude  (ReAct loop)         │
│  Thought → web_search  → Observation │
│  Thought → fetch_page  → Observation │
│  Thought → save_file   → Observation │
└──────────────────────────────────────┘
    │
    ▼
report.md saved to disk
```

---

## Project Structure

```
ResearchAgent/
├── main.py                      # Agent loop and entry point
├── tools.py                     # Tool schemas and implementations
├── requirements.txt             # Python dependencies
├── .env                         # API key (not committed)
│
├── mcp_report.md                # Sample output: Model Context Protocol
├── react_report.md              # Sample output: ReAct pattern
├── vectordb_comparison.md       # Sample output: ChromaDB vs Pinecone
├── frameworks_comparison.md     # Sample output: LangChain vs LlamaIndex vs CrewAI
└── claude_ai_releases_report.md # Sample output: Claude model release history
```

| File | Description |
|------|-------------|
| `main.py` | Defines the system prompt and `run_agent()` loop. Manages multi-turn conversation history and dispatches tool calls back to Claude. |
| `tools.py` | JSON schemas that Claude uses to call tools, Python implementations for each tool, and the `run_tool()` dispatcher. |

---

## Installation

**Prerequisites:** Python 3.9+, an [Anthropic API key](https://console.anthropic.com/)

```bash
# Clone the repo
git clone https://github.com/nipitpongpan/research-agent.git
cd ResearchAgent

# Create and activate a virtual environment
py -m venv .venv               # Windows
python3 -m venv .venv          # macOS/Linux

source .venv/bin/activate      # macOS/Linux
.venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Add your API key
echo "ANTHROPIC_API_KEY=your-key-here" > .env
```

---

## Usage

Edit the `question` variable in `main.py`, then run:

```bash
python main.py
```

The agent prints its reasoning steps to the terminal and saves the final report as a `.md` file in the current directory.

---

## Tools

### `web_search`
Searches the web via DuckDuckGo (no API key required). Returns the top 5 results with title, URL, and snippet. Retries up to 3 times with exponential backoff on failure.

```
query: "Model Context Protocol 2025"
→ Title, URL, and snippet for top 5 results
```

### `fetch_page`
Fetches a URL and returns cleaned plain text — scripts, styles, nav, and footers stripped out. Capped at 3,000 characters to manage context size.

```
url: "https://modelcontextprotocol.io/docs"
→ Readable page text, max 3000 chars
```

### `save_file`
Saves the final report to a local `.md` file. The system prompt instructs Claude to call this as its last action.

```
filename: "mcp_report.md", content: "# Report\n..."
→ File written to disk
```

---

## Example Queries

```python
# Compare two technologies
question = "Research ChromaDB vs Pinecone for RAG applications. Save as vectordb_comparison.md"

# Understand an AI concept
question = "Research the ReAct prompting pattern for AI agents. Save as react_report.md"

# Compare multiple frameworks
question = """Research LangChain, LlamaIndex, and CrewAI.
              Compare their main use cases and save to frameworks_comparison.md"""

# Track a topic
question = "Research the Model Context Protocol (MCP) and save a summary report."
```

---

## Known Limitations

| Limitation | Detail |
|------------|--------|
| JavaScript-rendered pages | `fetch_page` uses static HTML parsing only. Pages that load content via JavaScript (React SPAs, dynamic dashboards) will return empty or incomplete text. |
| DuckDuckGo rate limiting | Heavy use may still trigger rate limits despite retry logic. |
| Page truncation | `fetch_page` caps output at 3,000 characters. Long articles will be cut off mid-content. |
| No memory between runs | Each `run_agent()` call starts a fresh conversation with no knowledge of previous runs. |
| Max 10 iterations | The loop hard-stops at 10 tool calls to prevent runaway API costs. |

---

## Development Notes

This project started as a learning exercise for the ReAct pattern. `tools.py` still includes three toy tools — `calculator`, `word_count`, and `reverse_string` — that were used to understand how Claude's tool use works before building the real research tools. They're functional but not used by the research agent in practice.

---

## Tech Stack

| | |
|---|---|
| LLM | Claude (`claude-opus-4-5`) via Anthropic API |
| Web search | DuckDuckGo HTML (no API key needed) |
| HTTP client | `httpx` |
| HTML parsing | `BeautifulSoup4` |
| Agent pattern | ReAct (Reasoning + Acting) |
| Config | `python-dotenv` |

---

## License

MIT
