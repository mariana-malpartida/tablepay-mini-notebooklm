# TablePay Mini NotebookLM

A one-source, NotebookLM-style AI app built in Python. It reads the onboarding guide of **TablePay**, a fictional payments platform for restaurants, and generates a **source-grounded customer FAQ** for restaurant teams in their first week. It can also answer a single customer question using only the guide.

Every answer cites the section of the guide it comes from, includes a quote as evidence, and is checked automatically against the source. When the guide does not contain the answer, the app says so instead of inventing one.

> **Note:** TablePay and all data in this project are fictional and synthetic. The scenario is based on my experience onboarding restaurant groups onto an integrated payments product.

---

## Purpose and audience

**Problem:** in their first week with a new payment terminal, restaurant managers and waiters ask the same questions again and again: how to switch users, how to export tips, why the day's totals don't match the POS. Support teams answer them one by one.

**Solution:** turn the onboarding guide into a first-week FAQ that answers those questions with facts from the guide only, so teams can trust it and support teams can share it.

**Audience:** restaurant managers and waiters in their first week using TablePay.

---

## Required decisions

| Decision | Answer |
|---|---|
| **Source** | `data/tablepay_onboarding_guide.md`, a synthetic onboarding guide (~1,400 words, 8 sections) |
| **Question or content task** | Generate a first-week customer FAQ (8–10 questions), or answer one customer question |
| **Audience** | Restaurant managers and waiters in their first week using TablePay |
| **Content artifact** | Customer FAQ |
| **Output format** | Markdown (readable FAQ with evidence) + JSON (validated LLM response) |
| **LLM provider and model** | OpenAI, `gpt-4o-mini` (configurable with `OPENAI_MODEL`) |
| **Context method** | Direct injection |
| **Why this context method fits one source** | See below |
| **One known limitation** | See [Limitation](#limitation-and-next-improvement) |

### Why direct injection

The whole guide is about 2,100 tokens, a small fraction of what the model can read in one prompt, so sending all of it is simpler, cheaper and faster to build than a retrieval pipeline. Sending the full guide also means the model never misses a relevant section, which matters for FAQ generation, where the answers draw on every part of the document. Retrieval would only pay off with a larger source or many documents. For that case, the code already supports sending only selected sections.

---

## How it works

```
data/tablepay_onboarding_guide.md
        │
        ▼
source_loader.py   → load the file, check it exists and has usable text,
                     clean it, inspect length and structure
        │
        ▼
prompt_builder.py  → split the guide into labeled sections [S1]...[S8],
                     select the context (all sections), build the prompt:
                     role + rules + audience + task + JSON output format
        │
        ▼
llm_client.py      → call OpenAI, handle API errors, validate the JSON format,
                     check that every evidence quote exists in the source
        │
        ▼
output_writer.py   → save the FAQ (markdown), the raw response (JSON)
                     and the exact context sent to the LLM
        │
        ▼
app.py             → entry point: runs the flow and shows each step
```

### Prompt design

- **Role:** customer onboarding specialist at TablePay
- **Audience:** restaurant managers and waiters in their first week
- **Rules:** use only the source; never invent prices, fees, contract terms, supported POS brands or steps; cite section labels; copy the evidence word for word
- **Fallback:** if the source doesn't have the answer, reply *"This is not covered in the onboarding guide. Please contact TablePay support."* and list the topic under "not covered"
- **Output format:** JSON with `items` (question, answer, sources, evidence) and `not_covered`

### Source evidence

- Each answer shows the **section** it comes from and a **quote** from the guide.
- The **grounding check** verifies that every quote really appears in the source, ignoring markdown formatting.
- `output/context_sent.txt` contains the exact context sent to the LLM.

---

## Setup

**Requirements:** Python 3.11+ and an OpenAI API key.

1. Clone the repository:
   ```
   git clone https://github.com/mariana-malpartida/tablepay-mini-notebooklm.git
   cd tablepay-mini-notebooklm
   ```
2. Install the required packages (`openai`, `python-dotenv`):
   ```
   pip install -r requirements.txt
   ```
3. Create a `.env` file from the example and add your key:
   ```
   cp .env.example .env
   ```

### Environment variables

| Variable | Required | Description |
|---|---|---|
| `OPENAI_API_KEY` | Yes | Your OpenAI API key |
| `OPENAI_MODEL` | No | Model to use (default: `gpt-4o-mini`) |

`.env` is listed in `.gitignore` and is never committed.

---

## Run

Generate the customer FAQ:
```
python app.py
```

Answer one customer question:
```
python app.py --question "How do I export tips?"
```

Use a different source file (.md or .txt):
```
python app.py --source data/another_guide.md
```

Each module can also be run on its own to test that step (`python source_loader.py`, `python prompt_builder.py`, `python llm_client.py`).

### Output files

| File | Content |
|---|---|
| `output/customer_faq.md` | The generated FAQ, with evidence, source sections, "not covered" topics and the grounding check |
| `output/customer_faq.json` | The validated LLM response |
| `output/answer.md` / `answer.json` | The result of a single question (`--question`) |
| `output/context_sent.txt` | The exact source context sent to the LLM |

The generated FAQ from my run is in [`output/customer_faq.md`](output/customer_faq.md).

---

## Error handling

| Case | What the app does |
|---|---|
| Source file is missing | Stops with "Source file not found" and where to check |
| Unsupported file type | Stops and asks for a .md or .txt file |
| Source has no usable text | Stops if the file has fewer than 200 characters |
| API key missing or rejected | Clear message pointing to `.env` |
| LLM call fails | Specific messages for rate limit / quota, model not found, timeout and connection errors |
| Output doesn't match the format | Validates the JSON structure, retries once, and saves nothing if it still fails |
| Answer not supported by the source | Grounding check flags any evidence quote not found in the guide |

---

## Limitation and next improvement

**Limitation:** the model is reliable when it answers from the source, but less reliable when it judges what the source is *missing*. In one run it listed "How to set up the POS system" as not covered, even though the guide explains what is needed and who does the setup. Only the exact steps per POS brand were missing. That answer is misleading without being false, and the grounding check can't catch it, because it verifies quotes, not omissions.

**Next improvement:** add a second check that compares each "not covered" topic against the source sections, and flags topics that are partly covered. After that, a Gradio interface would let support teams upload their own guide and get the FAQ without using the terminal.

---

## Project structure

```
tablepay-mini-notebooklm/
├── README.md
├── app.py               # Main entry point
├── source_loader.py     # Load, check, clean and inspect the source
├── prompt_builder.py    # Labeled sections, context selection, prompt
├── llm_client.py        # OpenAI call, error handling, format and grounding checks
├── output_writer.py     # Save the FAQ, JSON and context sent
├── data/
│   └── tablepay_onboarding_guide.md
├── output/
│   ├── customer_faq.md
│   ├── customer_faq.json
│   └── context_sent.txt
├── requirements.txt
└── .env.example
```

---

Built by **Mariana Malpartida** as part of the Ironhack AI Consulting & Integrations bootcamp.
