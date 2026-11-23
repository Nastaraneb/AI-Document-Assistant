from functools import lru_cache

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

MODEL = "claude-haiku-5-5"


@lru_cache(maxsize=1)
def get_client() -> Anthropic:
    """Create the API client once. It reads ANTHROPIC_API_KEY from the environment."""
    return Anthropic()


def ask_llm(system: str, user: str, max_tokens: int = 500) -> str:
    """Send one question to Claude and return the text of its reply."""
    response = get_client().messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return response.content[0].text