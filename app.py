from pathlib import Path
from urllib.parse import urlparse

import requests
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from summarizer import summarize_with_meta

BASE_DIR = Path(__file__).resolve().parent
INDEX_FILE = BASE_DIR / "frontend" / "index.html"

app = FastAPI(title="Gitsum Summarizer")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class SummarizeRequest(BaseModel):
    url: str
    mode: str | None = "Key Facts"


@app.get("/")
def read_index():
    """Serve the Gitsum frontend page."""
    return FileResponse(INDEX_FILE)


@app.post("/summarize")
def summarize_url(payload: SummarizeRequest):
    """Fetch and summarize the requested article URL using the backend summarizer."""
    url = payload.url.strip()
    if url and "://" not in url:
        url = f"https://{url}"

    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or "." not in parsed.netloc:
        return JSONResponse(
            status_code=400,
            content={"error": "Please enter a valid website domain or URL."},
        )

    try:
        data = summarize_with_meta(url, mode=payload.mode)
    except requests.RequestException as exc:
        return JSONResponse(
            status_code=502,
            content={"error": f"Could not fetch the URL: {exc}"},
        )
    except Exception as exc:
        return JSONResponse(
            status_code=502,
            content={"error": f"Summarization failed: {exc}"},
        )

    if data["summary"] == "There is no enough information to summarize":
        return JSONResponse(status_code=422, content={"error": data["summary"]})

    return {
        "summary": data["summary"],
        "title": data["title"],
        "url": url,
        "mode": payload.mode,
    }


if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
