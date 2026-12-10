"""
llm_client.py
Call the OpenAI API and check that the response matches the requested format.

Error cases handled here (from the project brief):
- The LLM call fails -> LLMError with a clear message per failure type
- The output does not match the requested format -> OutputFormatError
"""

import json
import os
import re

import openai
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # reads OPENAI_API_KEY (and optional OPENAI_MODEL) from .env

# The model can be changed in .env without touching the code.
DEFAULT_MODEL = "gpt-4o-mini"


class LLMError(Exception):
    """Raised when the API call to the LLM fails."""


class OutputFormatError(Exception):
    """Raised when the LLM response does not match the requested JSON format."""


def call_llm(messages: list[dict], model: str | None = None) -> str:
    """Send the messages to the LLM and return the raw text response.

    Decisions:
    - temperature 0.2: low creativity, because answers must stick to the source
    - response_format json_object: asks the API to return valid JSON
    - timeout 60s: the app shows an error instead of hanging forever
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise LLMError(
            "OPENAI_API_KEY is missing. Create a .env file (see .env.example) and add your key."
        )

    model = model or os.getenv("OPENAI_MODEL", DEFAULT_MODEL)
    client = OpenAI(api_key=api_key, timeout=60)

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.2,
            response_format={"type": "json_object"},
        )
    # Order matters: the more specific errors are checked first
    except openai.AuthenticationError:
        raise LLMError("The API key was rejected. Check that OPENAI_API_KEY in .env is correct and still active.")
    except openai.RateLimitError:
        raise LLMError("Rate limit or quota exceeded. Wait a minute and try again, or check the key's credit.")
    except openai.NotFoundError:
        raise LLMError(f"Model '{model}' was not found. Check OPENAI_MODEL in .env.")
    except openai.APITimeoutError:
        raise LLMError("The request to OpenAI timed out. Try again.")
    except openai.APIConnectionError:
        raise LLMError("Could not connect to OpenAI. Check your internet connection.")
    except openai.APIError as error:
        raise LLMError(f"The OpenAI API returned an error: {error}")

    content = response.choices[0].message.content
    if not content:
        raise LLMError("The LLM returned an empty response.")
    return content


def validate_response(raw: str) -> dict:
    """Check that the LLM response matches the requested JSON format.

    Expected structure:
    {"items": [{"question", "answer", "sources", "evidence"}], "not_covered": [...]}
    """
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        raise OutputFormatError("The LLM response is not valid JSON.")

    if not isinstance(data.get("items"), list) or not data["items"]:
        raise OutputFormatError("The response has no 'items' list with at least one answer.")

    required_keys = {"question", "answer", "sources", "evidence"}
    for i, item in enumerate(data["items"], start=1):
        missing = required_keys - set(item)
        if missing:
            raise OutputFormatError(f"Item {i} is missing: {', '.join(sorted(missing))}.")
        if not isinstance(item["sources"], list):
            raise OutputFormatError(f"Item {i}: 'sources' must be a list of section labels.")

    data.setdefault("not_covered", [])
    return data


def normalize(text: str) -> str:
    """Make text comparable: ignore markdown symbols, list markers, quotes, case and spacing.

    The LLM often drops formatting when quoting (bold, italics, bullets, table pipes),
    so we compare the words, not the markdown.
    """
    text = re.sub(r"[*_`>#]", "", text)                         # markdown symbols
    text = text.replace("|", " ")                                # table separators
    text = re.sub(r"[\"“”‘’]", "", text)                         # quote marks
    text = re.sub(r"^\s*(-|\d+\.)\s+", "", text, flags=re.M)    # list markers at line start
    text = re.sub(r"\s-\s", " ", text)                           # list items joined in one line
    text = re.sub(r"\s+", " ", text)                             # line breaks and extra spaces
    text = re.sub(r"\s+([,.;:!?)])", r"\1", text)                # no space before punctuation
    return text.strip().lower().rstrip(".").strip()


def check_evidence(data: dict, source_text: str) -> list[str]:
    """Grounding check: verify each evidence quote really appears in the source.

    Returns a list of warnings (empty list = every quote was found).
    A quote with "..." is split, and every part must appear in the source.
    """
    clean_source = normalize(source_text)
    warnings = []
    for i, item in enumerate(data["items"], start=1):
        quote = item["evidence"].strip()
        if not quote:
            continue
        parts = [normalize(p) for p in re.split(r"\.\.\.|…", quote) if normalize(p)]
        if not all(part in clean_source for part in parts):
            warnings.append(f"Item {i}: evidence not found in the source: \"{quote}\"")
    return warnings


# Quick test (makes ONE real API call): run `python llm_client.py`
if __name__ == "__main__":
    from prompt_builder import build_messages, question_task, select_context, split_into_sections
    from source_loader import clean_source, load_source

    text = clean_source(load_source("data/tablepay_onboarding_guide.md"))
    context = select_context(split_into_sections(text))
    messages = build_messages(context, question_task("How do I switch users on the terminal?"))

    try:
        raw = call_llm(messages)
        data = validate_response(raw)
        print(json.dumps(data, indent=2, ensure_ascii=False))
        warnings = check_evidence(data, text)
        print("\nGrounding check:", "all evidence found in source" if not warnings else warnings)
    except (LLMError, OutputFormatError) as error:
        print(f"Error: {error}")