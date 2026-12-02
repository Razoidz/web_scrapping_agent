import time

from fastapi import FastAPI, HTTPException

from agent import run_comparison

app = FastAPI(
    title="AI News Comparison Agent",
    description="Scrapes front-page headlines from Nigerian newspapers and compares them with Gemini.",
    version="1.0.0",
)

CACHE_TTL_SECONDS = 600  # reuse a result for 10 minutes to save free-tier quota
_cache = {"result": None, "timestamp": 0.0}


@app.get("/")
def root():
    return {"service": "AI News Comparison Agent", "docs": "/docs", "health": "/health"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/compare")
def compare(refresh: bool = False):
    """Compare today's headlines. Results are cached for 10 minutes unless refresh=true."""
    age = time.time() - _cache["timestamp"]
    if not refresh and _cache["result"] and age < CACHE_TTL_SECONDS:
        return {**_cache["result"], "cached": True}

    try:
        result = run_comparison()
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {e}")

    _cache["result"] = result
    _cache["timestamp"] = time.time()
    return {**result, "cached": False}
