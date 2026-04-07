import httpx
from bs4 import BeautifulSoup
from pathlib import Path
import re
import ssl
import time

TOOLS = [
    {
        "name": "calculator",
        "description": "Evaluate a math expression. Input must be a safe Python expression string.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "e.g. '(42 * 3) / 7'"}
            },
            "required": ["expression"]
        }
    },
    {
        "name": "word_count",
        "description": "Count words in a text string.",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"}
            },
            "required": ["text"]
        }
    },
    {
        "name": "reverse_string",
        "description": "Reverse the characters in a string.",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"}
            },
            "required": ["text"]
        }
    },
    {
        "name": "web_search",
        "description": "Search the web for current information. Returns a list of results with title, URL, and snippet.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"}
            },
            "required": ["query"]
        }
    },
    {
        "name": "fetch_page",
        "description": "Fetch and read the text content of a webpage by URL. Use this to read details after web_search.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Full URL including https://"}
            },
            "required": ["url"]
        }
    },
    {
        "name": "save_file",
        "description": "Save research results or a written report to a local file. Use this as the LAST step to deliver the final output.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {"type": "string", "description": "Filename e.g. 'report.md'"},
                "content": {"type": "string", "description": "Full text content to save"}
            },
            "required": ["filename", "content"]
        }
    }    
]

def web_search(query: str) -> str:
    """DuckDuckGo HTML search — no API key needed."""
    headers = {"User-Agent": "Mozilla/5.0"}
    params = {"q": query, "kl": "us-en"}


    try:
        resp = httpx.get(
            "https://html.duckduckgo.com/html/", 
            params=params, 
            headers=headers, 
            timeout=10
        )

        soup = BeautifulSoup(resp.text, "html.parser")
    
        results = []
        for r in soup.select(".result")[:5]:  # top 5
            title_el = r.select_one(".result__title")
            url_el = r.select_one(".result__url")
            snippet_el = r.select_one(".result__snippet")
            
            title = title_el.get_text(strip=True) if title_el else "No title"
            url = url_el.get_text(strip=True) if url_el else "No URL"
            snippet = snippet_el.get_text(strip=True) if snippet_el else "No snippet"
            results.append(f"Title: {title}\nURL: {url}\nSnippet: {snippet}")
    
        if not results:
            return "Error: No results found. DuckDuckGo may be rate-limiting. Try again in a moment."
    
        return "\n\n".join(results)

    except httpx.TimeoutException:
        return "Error: Search request timed out. Try again."
    except httpx.RequestError as e:
        return f"Error: Search failed — {type(e).__name__}"


def fetch_page(url: str) -> str:
    """Fetch webpage and return cleaned text (max 3000 chars)."""

    # Basic URL validation
    if not re.match(r'https?://', url):
        return f"Error: Invalid URL format — must start with http:// or https://"    

    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        resp = httpx.get(url, headers=headers, timeout=15, follow_redirects=True)
        soup = BeautifulSoup(resp.text, "html.parser")

        # Remove noise
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)
        # Collapse blank lines
        lines = [l for l in text.splitlines() if l.strip()]
        return "\n".join(lines)[:3000]  # truncate to avoid huge context
    except httpx.TimeoutException:
        return "Error: Request timed out after 15 seconds. Try a different URL"
    except httpx.HTTPStatusError as e:
        return f"Error: HTTP {e.response.status_code} - {url}"
    except ssl.SSLError as e:
        return f"Error: SSL certificate verification failed for {url} - {e}"
    except httpx.RequestError as e:
        return f"Error: Could not connect to {url} - {type(e).__name__}"

def save_file(filename: str, content: str) -> str:
    path = Path(filename)
    path.write_text(content, encoding="utf-8")
    return f"Saved to {path.resolve()}"

def run_tool(name: str, inputs: dict) -> str:
    if name == "calculator":
        try:
            result = eval(inputs["expression"], {"__builtins__": {}})
            return str(result)
        except Exception as e:
            return f"Error: {e}"

    elif name == "word_count":
        return str(len(inputs["text"].split()))

    elif name == "reverse_string":
        return inputs["text"][::-1]
    
    elif name == "web_search":
        query = inputs["query"]
        for attempt in range(3):
            result = web_search(query)       # call the real web_search function
            if not result.startswith("Error:"):
                return result                # success — return immediately
            if attempt < 2:
                time.sleep(2 ** attempt)     # failed — wait then retry
        return result
    
    elif name == "fetch_page":          
        return fetch_page(inputs["url"])
    
    elif name == "save_file":
        return save_file(inputs["filename"], inputs["content"])

    return f"Unknown tool: {name}"

