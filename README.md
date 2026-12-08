# Prompt Risk Evaluation Lab

An **independent, reproducible educational project** comparing four prompting strategies for a fictional autonomous urban drone-delivery risk assessment. Built as a small Python portfolio demonstration, not a safety certification tool.

## Motivation

Large language models can help brainstorm potential hazards, but their outputs need structure and evaluation. This lab separates **prompt design**, **model outputs**, and **transparent descriptive scoring**. The domain is fictional urban drone delivery; no operational claims are made about a real operator.

## Approaches

| Method | Setup |
| --- | --- |
| `zero_shot` | Ask for a structured analysis without examples. |
| `few_shot` | Add a single small JSON formatting example. |
| `structured_analysis` | Direct the model to consider failures, consequences and mitigations before returning **only** final structured output (does not request private chain-of-thought). |
| `generated_knowledge` | Supply an explicitly non-authoritative safety-heuristics context paragraph. |

The approaches are informed by general prompt-engineering concepts. The code, synthetic scenarios, and explanations were independently written for this demonstration and do not reproduce an academic team project.

## Quick start — no credentials or dependencies required

Requires Python 3.10+.

```bash
python -m unittest discover -s tests -v
python -m risk_eval.runner --provider mock
```

**Important:** `mock` produces **hand-coded, oracle-like synthetic example answers** based on the scenario's expected phrases. Its metrics are intentionally illustrative; **they do not show how any LLM performs or establish which prompting method is better**.

The run produces timestamped `outputs/*_responses.json` and `outputs/*_scores.csv`, ignored by Git to avoid accidentally uploading output data.

## Optional real model evaluation

To run actual model calls (requires an OpenAI API key, network access and may incur charges):

```bash
# macOS/Linux:
export OPENAI_API_KEY="your-key-here"
# Windows PowerShell:
# $env:OPENAI_API_KEY="your-key-here"
python -m risk_eval.runner --provider openai --model YOUR_COMPATIBLE_CHAT_MODEL
```

The code uses the OpenAI Chat Completions API with JSON output mode. Choose a model supported by your account and JSON mode. Never commit API keys or unredacted responses. The real-model integration is included but **has not been exercised as part of this repository's offline verification**.

## Evaluation design

Six synthetic scenarios cover obstacles, navigation, gusts, privacy, battery constraints, and control-link disruptions. Each scenario contains a **manually authored illustrative reference list**, not an expert-reviewed ground truth.

Automatic measures:

- JSON schema/field validity and scenario ID match.
- Category recall against predefined labels.
- **Exact normalized phrase recall** for expected hazards and mitigations.
- Presence of an uncertainty statement.

These are *proxy metrics*. They can miss correct synonyms and do not assess factual correctness, severity, novelty, calibrated uncertainty, or hallucination. A manual review by a qualified domain expert would be necessary before any substantive conclusions.

## File map

```
risk_eval/prompts.py     # Four prompting approaches
risk_eval/providers.py   # Explicit deterministic demo or optional OpenAI API
risk_eval/scoring.py     # Validity and simple coverage metrics
risk_eval/runner.py      # CLI and CSV/JSON output
risk_eval/report.py      # Optional summary visualization of scored runs
data/scenarios.json      # Six original fictional scenarios
tests/test_project.py    # Unit tests
```

## Visualizing a run

```bash
pip install matplotlib
python -m risk_eval.report outputs/YOUR_RUN_scores.csv
```

The graph includes a prominent `MOCK — NOT LLM MEASUREMENTS` label whenever applicable.

## Responsible presentation of results

- Do not interpret mock charts as evidence of effectiveness.
- When evaluating a real model, record the provider, date, model and prompts (included in JSON).
- Model response quality and API functionality can change over time.
- No regulatory requirement or safety-critical engineering recommendation is validated here.
- No real flight data, sensitive documents, or personal data is included.

## Acknowledgment of academic context

This independent portfolio exercise was motivated by learning about zero-shot, few-shot, structured reasoning prompts, and generated-knowledge prompting during graduate coursework. It does not claim to be a peer-reviewed publication or a production system.

**Technologies:** Python · Prompt Engineering · LLM Evaluation · JSON · Automated Testing · Reproducible Experiments · Aerospace Risk Analysis
