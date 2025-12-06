"""LLM interface placeholder. Wraps calls to OpenAI or local LLMs.
"""
import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def ask_llm(prompt: str) -> str:
    """Placeholder function to query an LLM. Replace with openai.ChatCompletion or other API calls."""
    if not OPENAI_API_KEY:
        return "(no OPENAI_API_KEY set) Can't call LLM in this environment."
    # TODO: implement actual LLM call
    return f"LLM response placeholder for prompt: {prompt[:80]}..."
