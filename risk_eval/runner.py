"""CLI experiment runner. Outputs record provider, model and method."""
import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from risk_eval.prompts import make_prompt
from risk_eval.providers import mock_response, openai_response
from risk_eval.scoring import score_answer

METHODS = ("zero_shot", "few_shot", "structured_analysis", "generated_knowledge")

def evaluate(scenarios: list[dict], provider: str, model: str = "") -> tuple[list[dict], list[dict]]:
    if provider not in {"mock", "openai"}:
        raise ValueError("Unknown provider")
    raw, rows = [], []
    for scenario in scenarios:
        for method in METHODS:
            messages = make_prompt(method, scenario)
            try:
                answer = mock_response(scenario, method) if provider == "mock" else openai_response(messages, model=model)
                error = ""
            except Exception as exc:
                answer = None
                error = f"{type(exc).__name__}: {exc}"
            scores = score_answer(scenario, answer)
            model_label = model if provider != "mock" else "deterministic-demo"
            raw.append({"scenario_id": scenario["id"], "method": method, "provider": provider,
                        "model": model_label, "messages": messages, "response": answer, "error": error})
            rows.append({"scenario_id": scenario["id"], "method": method, "provider": provider,
                         "model": model_label, **scores, "error": error})
    return raw, rows

def main() -> None:
    parser = argparse.ArgumentParser(description="Educational evaluation of risk-analysis prompting")
    parser.add_argument("--provider", choices=["mock", "openai"], default="mock")
    parser.add_argument("--model", default="", help="Required for OpenAI provider; may incur API charges")
    parser.add_argument("--scenarios", default="data/scenarios.json")
    parser.add_argument("--out", default="outputs")
    args = parser.parse_args()
    if args.provider == "openai" and not args.model:
        parser.error("--model is required for --provider openai")
    scenarios = json.loads(Path(args.scenarios).read_text(encoding="utf-8"))
    raw, rows = evaluate(scenarios, args.provider, args.model)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    label = f"{args.provider}_{stamp}"
    (out / f"{label}_responses.json").write_text(json.dumps(raw, indent=2, ensure_ascii=False), encoding="utf-8")
    with (out / f"{label}_scores.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Provider: {args.provider}; evaluated {len(rows)} scenario-method pairs")
    print(f"Output: {out / (label + '_scores.csv')}")
    if args.provider == "mock":
        print("WARNING: deterministic demonstration, NOT a measured comparison of LLMs or prompting effectiveness.")

if __name__ == "__main__":
    main()
