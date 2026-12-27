# Gitsum

Gitsum is a local web page summarizer that scrapes public URLs, extracts their core text, and generates structured briefs using a local LLM served via Ollama (`llama3.2`).

## How It Works

1. **Input**: Enter a URL or bare domain (auto-prefixed with `https://`) and choose a brief mode (`Executive`, `Key Facts`, `Deep Dive`, or `Takeaways`) in the web UI.
2. **Scraping (`scraper.py`)**: `fetch_website_contents(url)` fetches the page (`timeout=15`), strips `script`, `style`, `img`, and `input` tags with BeautifulSoup, and truncates the extracted title and body text to 2,000 characters.
3. **Summarization (`summarizer.py`)**: If the extracted content exceeds 250 characters, `summarize_with_meta(url, mode)` sends it to `http://localhost:11434/v1` (`model="llama3.2"`) with a strict grounding prompt that structures the output into `Overview`, `Key details`, and `Key takeaways`.
4. **Delivery (`app.py` + `frontend/index.html`)**: FastAPI serves the single-file frontend at `GET /` and exposes `POST /summarize`, rendering the response inside a preview frame with Desktop/Mobile layout switching, theme presets, full-screen new-tab view, clipboard copy, HTML download (`gitsum-brief.html`), and print-to-PDF export.

## Project Structure

```text
.
├── app.py                  # FastAPI server serving the UI and POST /summarize
├── scraper.py              # Webpage fetching and text/link extraction (BeautifulSoup)
├── summarizer.py           # OpenAI-compatible client for local Ollama (llama3.2)
├── test_case.py            # Direct CLI example calling summarize(url)
├── requirements.txt        # Python dependencies
├── .gitignore              # Excludes .env, __pycache__, and virtual environments
└── frontend/
    └── index.html          # Standalone single-file web interface
```

## Prerequisites

- Python 3.10+ (tested on Python 3.12)
- [Ollama](https://ollama.com/) running locally on `http://localhost:11434` with the `llama3.2` model pulled:

```bash
ollama pull llama3.2
```

## Setup & Usage

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Start the server:

```bash
python app.py
```

3. Open `http://127.0.0.1:8000` in your browser.

To test the summarizer directly from the terminal without the web server:

```bash
python test_case.py
```

## API Reference

### `GET /`
Serves `frontend/index.html`.

### `POST /summarize`
Request body:

```json
{
  "url": "https://example.com",
  "mode": "Key Facts"
}
```

Supported `mode` values: `Executive`, `Key Facts`, `Deep Dive`, `Takeaways`.

Success response (`200`):

```json
{
  "summary": "## Overview\n...",
  "title": "Example Domain",
  "url": "https://example.com",
  "mode": "Key Facts"
}
```

Error responses return `{"error": "..."}` with `400` (invalid URL), `422` (insufficient page content), or `502` (fetch or LLM error).
