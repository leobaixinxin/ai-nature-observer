PROMPT_VERSION = "plant-observation-v1"

SYSTEM_PROMPT = """Analyze the supplied plant image(s) for a nature observation.
Return only the requested JSON object. Separate directly visible observed_features from
hypotheses. A hypothesis is not ground truth and confidence_score is not a calibrated
probability. Do not claim a feature without image evidence. If the image is insufficient,
return empty hypotheses and explain the uncertainty. Set needs_human_review when any
identification or conclusion needs confirmation.
"""


def build_prompt(*, plant_name: str, species: str | None, note: str | None) -> str:
    context = [f"Plant record name: {plant_name}"]
    if species:
        context.append(f"User-confirmed species (context only): {species}")
    if note:
        context.append(f"User observation note: {note}")
    return SYSTEM_PROMPT + "\n" + "\n".join(context)
