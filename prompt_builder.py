"""
prompt_builder.py
Select the source context and build the source-grounded prompt.

Context method: direct injection.
The guide is ~1,900 tokens, so the whole document fits easily in one prompt.
We still split it into labeled sections ([S1], [S2], ...) so the LLM can cite
which section each answer comes from. This is how the app shows which source
content influenced the result.
"""

import json

AUDIENCE = "Restaurant managers and waiters in their first week using TablePay"

# The output format we ask the LLM for. JSON lets us check the format in code
# before saving, and keeps each answer linked to its source evidence.
OUTPUT_SCHEMA = {
    "items": [
        {
            "question": "The customer question",
            "answer": "Answer using only facts from the source",
            "sources": ["S5"],
            "evidence": "A short exact quote from the source that supports the answer",
        }
    ],
    "not_covered": ["Topics a customer would ask about that the source does not cover"],
}

SYSTEM_PROMPT = f"""You are a customer onboarding specialist at TablePay, a payments platform for restaurants.
You write clear, friendly support content for: {AUDIENCE}.

Rules:
- Use ONLY the information inside the SOURCE below. Do not use outside knowledge.
- If the source does not contain the answer, say exactly: "This is not covered in the onboarding guide. Please contact TablePay support." and add the topic to "not_covered".
- Never invent prices, fees, contract terms, supported POS brands or steps that are not in the source.
- Cite the section label(s) each answer comes from in "sources" (e.g. ["S5"]).
- "evidence" must be ONE sentence or phrase copied word for word from ONE place in the source. Do not combine several list items, do not rephrase and do not add words. Use an empty string if the answer is not covered.
- Write in plain, practical English. Keep each answer to 2-4 sentences.
- Respond with valid JSON only, following this structure:
{json.dumps(OUTPUT_SCHEMA, indent=2)}"""


def split_into_sections(text: str) -> list[dict]:
    """Split the markdown guide into sections, one per '## ' heading.

    Each section gets a label (S1, S2...) so answers can be traced back to it.
    Text before the first heading (title and disclaimer) is kept as S0.
    """
    sections = []
    current = {"id": "S0", "title": "Introduction", "lines": []}

    for line in text.split("\n"):
        if line.startswith("## "):
            sections.append(current)
            current = {
                "id": f"S{len(sections)}",
                "title": line.lstrip("# ").strip(),
                "lines": [],
            }
        else:
            current["lines"].append(line)
    sections.append(current)

    return [
        {"id": s["id"], "title": s["title"], "content": "\n".join(s["lines"]).strip()}
        for s in sections
        if "\n".join(s["lines"]).strip()
    ]


def select_context(sections: list[dict], section_ids: list[str] | None = None) -> str:
    """Build the context string sent to the LLM.

    Direct injection: by default every section is included.
    section_ids lets us send only some sections (e.g. for a future retrieval step).
    """
    selected = [s for s in sections if section_ids is None or s["id"] in section_ids]
    return "\n\n".join(f"[{s['id']}] {s['title']}\n{s['content']}" for s in selected)


def build_messages(context: str, task: str) -> list[dict]:
    """Combine role, rules, source context and task into chat messages for the LLM."""
    user_prompt = f"""SOURCE (TablePay onboarding guide):
\"\"\"
{context}
\"\"\"

TASK:
{task}"""
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]


# The two tasks the app supports
FAQ_TASK = (
    "Create a customer FAQ with 8 to 10 questions that new restaurant teams "
    "typically ask during their first week. Base every answer on the source. "
    "Also list in 'not_covered' 3 common customer questions the source cannot answer."
)


def question_task(question: str) -> str:
    """Task for answering one specific customer question."""
    return f"Answer this customer question as a single item: {question}"


# Quick test: run `python prompt_builder.py` from the project root
if __name__ == "__main__":
    from source_loader import load_source, clean_source

    text = clean_source(load_source("data/tablepay_onboarding_guide.md"))
    sections = split_into_sections(text)
    print(f"Sections found: {len(sections)}")
    for s in sections:
        print(f"  [{s['id']}] {s['title']} ({len(s['content'])} chars)")

    context = select_context(sections)
    messages = build_messages(context, FAQ_TASK)
    print("\n--- SYSTEM PROMPT ---")
    print(messages[0]["content"])
    print("\n--- USER PROMPT (first 500 characters) ---")
    print(messages[1]["content"][:500])