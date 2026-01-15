def classify_prompt(text: str):
    t = text.lower()
    techniques = []

    if "example" in t:
        techniques.append("few-shot")
    if "step by step" in t or "reason" in t:
        techniques.append("chain-of-thought")
    if "you are" in t or "act as" in t:
        techniques.append("role-play")

    if not techniques:
        techniques.append("zero-shot")

    effectiveness = min(0.95, 0.25 + 0.2 * len(techniques))

    suggestions = []
    if "few-shot" not in techniques:
        suggestions.append("Add 1–2 examples to guide the model")
    if "chain-of-thought" not in techniques:
        suggestions.append("Ask for step-by-step reasoning if task is complex")
    suggestions.append("Specify the output format explicitly")

    return {
        "techniques": techniques,
        "effectiveness": effectiveness,
        "suggestions": suggestions
    }
