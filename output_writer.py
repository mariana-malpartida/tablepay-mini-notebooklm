"""
output_writer.py
Save the generated artifact and the evidence behind it in the output/ folder.

For every run the app saves:
- <name>.md          the readable artifact (customer FAQ or single answer)
- <name>.json        the raw validated LLM response
- context_sent.txt   the exact source context sent to the LLM (source evidence)
"""

import json
from datetime import datetime
from pathlib import Path

OUTPUT_DIR = Path("output")


def to_markdown(data: dict, sections: list[dict], meta: dict, warnings: list[str]) -> str:
    """Turn the validated LLM response into a readable markdown document."""
    titles = {s["id"]: s["title"] for s in sections}

    lines = [
        f"# {meta['title']}",
        "",
        f"- **Source:** `{meta['source']}`",
        f"- **Audience:** {meta['audience']}",
        f"- **Model:** {meta['model']}",
        f"- **Context method:** {meta['context_method']}",
        f"- **Generated:** {meta['generated']}",
        "",
        "---",
        "",
    ]

    for i, item in enumerate(data["items"], start=1):
        sources = ", ".join(f"{sid} ({titles.get(sid, 'unknown section')})" for sid in item["sources"])
        lines += [f"## {i}. {item['question']}", "", item["answer"], ""]
        if item["evidence"]:
            lines += [f"> **Evidence:** \"{item['evidence']}\"", ">", f"> **Source section:** {sources}", ""]
        else:
            lines += ["> **Evidence:** not covered in the source", ""]

    if data.get("not_covered"):
        lines += ["---", "", "## Not covered in the onboarding guide", ""]
        lines += [f"- {topic}" for topic in data["not_covered"]]
        lines += ["", "*For these topics, customers should contact TablePay support.*", ""]

    lines += ["---", "", "## Grounding check", ""]
    if warnings:
        lines += [f"- ⚠️ {w}" for w in warnings]
    else:
        lines.append("✅ Every evidence quote was found word for word in the source.")

    return "\n".join(lines) + "\n"


def save_outputs(name: str, data: dict, markdown: str, context: str) -> list[Path]:
    """Write the markdown artifact, the JSON response and the context sent. Returns the file paths."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    paths = [
        OUTPUT_DIR / f"{name}.md",
        OUTPUT_DIR / f"{name}.json",
        OUTPUT_DIR / "context_sent.txt",
    ]
    paths[0].write_text(markdown, encoding="utf-8")
    paths[1].write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    paths[2].write_text(context, encoding="utf-8")
    return paths


def timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")