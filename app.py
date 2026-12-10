"""
TablePay Mini NotebookLM
========================
A one-source, NotebookLM-style creator.

Purpose: turn the TablePay onboarding guide (one synthetic source) into a
source-grounded customer FAQ for restaurant teams in their first week,
or answer one specific customer question using only the guide.

Usage:
    python app.py                                        # generate the customer FAQ
    python app.py --question "How do I export tips?"     # answer one question
    python app.py --source data/other_file.md            # use another .md/.txt source
"""

import argparse
import os
import sys

from llm_client import (
    DEFAULT_MODEL,
    LLMError,
    OutputFormatError,
    call_llm,
    check_evidence,
    validate_response,
)
from output_writer import save_outputs, timestamp, to_markdown
from prompt_builder import (
    AUDIENCE,
    FAQ_TASK,
    build_messages,
    question_task,
    select_context,
    split_into_sections,
)
from source_loader import SourceError, clean_source, inspect_source, load_source

DEFAULT_SOURCE = "data/tablepay_onboarding_guide.md"
MAX_FORMAT_RETRIES = 1  # if the output format is wrong, ask the LLM once more


def header(text: str) -> None:
    print(f"\n{'=' * 60}\n{text}\n{'=' * 60}")


def main() -> int:
    parser = argparse.ArgumentParser(description="TablePay Mini NotebookLM: source-grounded FAQ generator")
    parser.add_argument("--source", default=DEFAULT_SOURCE, help="Path to the source file (.md or .txt)")
    parser.add_argument("--question", help="Answer one customer question instead of generating the FAQ")
    args = parser.parse_args()

    header("TablePay Mini NotebookLM\nSource-grounded customer FAQ for restaurant teams")

    # 1. Load and inspect the source
    try:
        raw_text = load_source(args.source)
    except SourceError as error:
        print(f"\n❌ Source error: {error}")
        return 1

    text = clean_source(raw_text)
    stats = inspect_source(text)
    print(f"\n📄 Source: {args.source}")
    print(f"   {stats['words']} words · {len(stats['sections'])} sections · ~{stats['estimated_tokens']} tokens")

    # 2. Define the task
    if args.question:
        task, name, title = question_task(args.question), "answer", "TablePay: Answer to a Customer Question"
        print(f"\n❓ Task: answer the question \"{args.question}\"")
    else:
        task, name, title = FAQ_TASK, "customer_faq", "TablePay Customer FAQ: First Week"
        print("\n📝 Task: generate a customer FAQ (8-10 questions)")
    print(f"👥 Audience: {AUDIENCE}")

    # 3. Select the context (direct injection: all sections)
    sections = split_into_sections(text)
    context = select_context(sections)
    print("\n📚 Context sent to the LLM (direct injection, full guide):")
    for s in sections:
        print(f"   [{s['id']}] {s['title']}")

    # 4. Build the prompt and call the LLM (retry once if the format is wrong)
    messages = build_messages(context, task)
    model = os.getenv("OPENAI_MODEL", DEFAULT_MODEL)
    print(f"\n🤖 Calling {model}...")

    data = None
    for attempt in range(MAX_FORMAT_RETRIES + 1):
        try:
            data = validate_response(call_llm(messages, model))
            break
        except LLMError as error:
            print(f"\n❌ LLM call failed: {error}")
            return 1
        except OutputFormatError as error:
            print(f"⚠️  Output format problem: {error}")
            if attempt < MAX_FORMAT_RETRIES:
                print("   Retrying once...")
    if data is None:
        print("\n❌ The LLM did not return the requested format. Nothing was saved.")
        return 1

    # 5. Grounding check: every evidence quote must exist in the source
    warnings = check_evidence(data, text)

    # 6. Show the result
    header(title)
    for i, item in enumerate(data["items"], start=1):
        print(f"\n{i}. {item['question']}")
        print(f"   {item['answer']}")
        print(f"   📎 Sources: {', '.join(item['sources']) or 'none'}")
    if data["not_covered"]:
        print("\n🚫 Not covered in the guide:")
        for topic in data["not_covered"]:
            print(f"   - {topic}")
    print("\n🔍 Grounding check:", "all evidence found in the source ✅" if not warnings else "")
    for w in warnings:
        print(f"   ⚠️  {w}")

    # 7. Save the outputs
    meta = {
        "title": title,
        "source": args.source,
        "audience": AUDIENCE,
        "model": model,
        "context_method": "Direct injection (full guide, labeled sections)",
        "generated": timestamp(),
    }
    paths = save_outputs(name, data, to_markdown(data, sections, meta, warnings), context)
    print("\n💾 Saved:")
    for path in paths:
        print(f"   {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())