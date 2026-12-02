import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError

from webscrapper_tool import scrape_article_headlines

load_dotenv()

MODELS_TO_TRY = [
    "gemini-3.7-flash",
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
]

DEFAULT_NEWSPAPERS = {
    "Punch Nigeria": "https://punchng.com",
    "Vanguard": "https://vanguardngr.com",
    "Premium Times": "https://premiumtimesng.com",
}

SYSTEM_INSTRUCTION = """
You are a senior news editor. Your job is to fetch front-page headlines from
requested newspapers using your `scrape_newspaper` tool, then analyze them.

Rules:
1. Call `scrape_newspaper` for EVERY newspaper URL provided by the user.
2. If one scraper call fails or returns empty text, note it and continue with the rest.
3. Compare the outlets across three sections:
   - Shared Top Stories (events covered by multiple papers & how their framing differs)
   - Unique Angles / Exclusive Stories (major stories only one paper is highlighting)
   - Overall Editorial Tone (e.g., political focus, business focus, sensational vs. neutral)
"""


def scrape_newspaper(url: str) -> str:
    """Scrapes the main front-page headlines from a given newspaper URL.

    Args:
        url: The full homepage URL of the newspaper (e.g., 'https://punchng.com').
    """
    raw_headlines = scrape_article_headlines(url)

    # Return up to 20 clean headlines to stay lightweight on free-tier tokens
    top_headlines = raw_headlines[:20]
    if not top_headlines:
        return "No headlines found."

    return "\n".join(f"- {h}" for h in top_headlines)


_client = None


def get_client() -> genai.Client:
    """Create the Gemini client on first use (reads GEMINI_API_KEY from the environment)."""
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


def run_comparison(newspapers: dict[str, str] | None = None) -> dict:
    """Run the agent and return the comparison plus run metadata."""
    newspapers = newspapers or DEFAULT_NEWSPAPERS

    lines = [f"{i}. {name}: {url}" for i, (name, url) in enumerate(newspapers.items(), 1)]
    prompt = "Compare today's front-page headlines across these newspapers:\n" + "\n".join(lines)

    start = time.perf_counter()
    skipped = []

    for model_name in MODELS_TO_TRY:
        try:
            chat = get_client().chats.create(
                model=model_name,
                config=types.GenerateContentConfig(
                    tools=[scrape_newspaper],
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.2,
                ),
            )
            response = chat.send_message(prompt)
            return {
                "newspapers": list(newspapers.keys()),
                "model_used": model_name,
                "models_skipped": skipped,
                "latency_seconds": round(time.perf_counter() - start, 2),
                "comparison": response.text,
            }
        except APIError as e:
            skipped.append({"model": model_name, "error_code": e.code})
            time.sleep(2)

    raise RuntimeError("All fallback models failed or are rate limited.")


if __name__ == "__main__":
    result = run_comparison()
    print(f"Model: {result['model_used']} | Latency: {result['latency_seconds']}s\n")
    print(result["comparison"])
