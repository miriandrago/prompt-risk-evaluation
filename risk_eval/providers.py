"""Provider choices: explicit deterministic mock, or optional OpenAI API."""
import json
import os
from urllib.request import Request, urlopen

def mock_response(scenario: dict, method: str) -> dict:
    """DETERMINISTIC ORACLE-LIKE EXAMPLE. NOT an LLM result."""
    categories = scenario["ground_truth_categories"][:]
    hazards = scenario["expected_hazards"][:]
    mitigations = scenario["expected_mitigations"][:]
    if method == "zero_shot":
        categories, hazards, mitigations = categories[:1], hazards[:1], mitigations[:1]
    elif method == "few_shot":
        categories, hazards, mitigations = categories[:2], hazards[:2], mitigations[:2]
    elif method == "structured_analysis":
        categories, hazards = categories[:2], hazards[:2]
    return {"scenario_id": scenario["id"], "categories": categories, "hazards": hazards,
            "mitigations": mitigations, "uncertainty": "Synthetic illustrative response; no validation."}

def openai_response(messages: list[dict], *, model: str, timeout: int = 90) -> dict:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY is required for provider=openai")
    if not model:
        raise ValueError("Specify a model explicitly")
    payload = json.dumps({"model": model, "messages": messages, "temperature": 0,
                          "response_format": {"type": "json_object"}}).encode()
    req = Request("https://api.openai.com/v1/chat/completions", data=payload,
                  headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urlopen(req, timeout=timeout) as resp:
        obj = json.loads(resp.read().decode())
    return json.loads(obj["choices"][0]["message"]["content"])
