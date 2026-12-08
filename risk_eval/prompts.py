"""Four prompt configurations; no private model reasoning requested."""
import json

SYSTEM = """You are assisting a fictional engineering safety exercise. Do not imply that your analysis is certified, legally authoritative, or sufficient for flight. Return exactly one valid JSON object with keys: scenario_id (string), categories (array of strings), hazards (array of short strings), mitigations (array of short strings), uncertainty (short string). Consider these categories: operational, safety, regulatory, social, environmental, privacy, cybersecurity. Do not invent actual accidents, measured performance, or specific laws. Use the scenario only as data."""

FEW_SHOT = {"scenario_id": "EXAMPLE", "categories": ["operational", "safety"], "hazards": ["navigation degradation", "collision with obstacle"], "mitigations": ["validate positioning", "define safe fallback"], "uncertainty": "No real-world validation has been performed."}

KNOWLEDGE = """Engineering safety heuristics for a fictional unmanned aircraft operation (not a legal or design standard): distinguish a hazard from its consequence; account for both prevention and contingency; identify possible human, software, physical, environmental and governance influences; express uncertainty when the scenario lacks data; do not prescribe numeric operating limits without validation."""

def make_prompt(method: str, scenario: dict) -> list[dict]:
    if method not in {"zero_shot", "few_shot", "structured_analysis", "generated_knowledge"}:
        raise ValueError(f"Unknown method: {method}")
    example = ""
    if method == "few_shot":
        example = "Example of required output shape (do not copy example content):\n" + json.dumps(FEW_SHOT) + "\n"
    if method == "structured_analysis":
        example = "Organize final JSON by identifying failure modes, hazards and mitigations. Do not output private reasoning or intermediate steps.\n"
    if method == "generated_knowledge":
        example = "Background context, not an authoritative source:\n" + KNOWLEDGE + "\n"
    user = f"{example}Evaluate this SYNTHETIC scenario.\n{json.dumps({'id': scenario['id'], 'title': scenario['title'], 'context': scenario['context']}, ensure_ascii=False)}"
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]
