"""Prompt templates for the three prompting strategies.

All strategies get exactly the same paper text (the two abstracts), so any
difference in the output comes from the prompt.
"""

CONFLICT_TYPES = {
    "contradictory_results": "The studies report opposing findings for the same question.",
    "methodological_disagreement": "Differences in methods, data, or experimental setups lead to different conclusions.",
    "replication_failure": "A later study cannot reproduce a result reported by an earlier study.",
    "definition_scope_mismatch": "The apparent conflict comes from different definitions, populations, or conditions.",
    "effect_size_disagreement": "Both studies find an effect in the same direction but estimate very different magnitudes.",
    "outdated_information": "A claim from an earlier paper is challenged by more recent evidence.",
}

TYPE_LIST = "\n".join(f"- {k}: {v}" for k, v in CONFLICT_TYPES.items())

SYSTEM = (
    "You are a careful scientific reviewer. You compare two research papers and "
    "identify where and why they disagree. You answer only with valid JSON."
)

OUTPUT_SPEC = f"""Return a JSON object with exactly these keys:
- "conflicting_claim": one sentence stating the main claim on which the papers disagree
- "conflict_type": exactly one of the following labels
{TYPE_LIST}
- "explanation": two to four sentences explaining the disagreement"""


def papers_block(text_a: str, text_b: str) -> str:
    return f"=== PAPER A ===\n{text_a.strip()}\n\n=== PAPER B ===\n{text_b.strip()}"


# --- Strategy 1: zero-shot direct instruction --------------------------------

def zero_shot(text_a: str, text_b: str) -> list[dict]:
    user = (
        "Below are the abstracts of two scientific papers (Paper A and Paper B) "
        "that address the same research question but reach different conclusions.\n\n"
        f"{papers_block(text_a, text_b)}\n\n"
        "Identify the scientific conflict between the two papers.\n\n"
        f"{OUTPUT_SPEC}"
    )
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


# --- Strategy 2: few-shot (one worked example) --------------------------------
# The worked example is a made-up pair from a different field and with a conflict
# type that is NOT in the evaluation set, so the example cannot leak a label.

EXAMPLE_A = (
    "Title: Aerobic exercise as treatment for adult depression: a randomized trial\n\n"
    "Abstract: We randomized 120 adults with major depression to 12 weeks of supervised "
    "aerobic exercise or a waiting list. Depressive symptoms (HAM-D) fell substantially more "
    "in the exercise group (standardized mean difference -1.1). We conclude that exercise is a "
    "highly effective treatment for depression."
)
EXAMPLE_B = (
    "Title: Exercise for depression: a meta-analysis of 39 trials\n\n"
    "Abstract: We pooled 39 randomized trials (n=2,326). Exercise reduced depressive symptoms "
    "compared with control (SMD -0.62), but when only trials with adequate allocation "
    "concealment and blinded outcome assessment were included the effect was small "
    "(SMD -0.18). Exercise appears moderately helpful, but the benefit may be smaller than "
    "single trials suggest."
)
EXAMPLE_ANSWER = """{
  "conflicting_claim": "Aerobic exercise is a highly effective treatment for depression.",
  "conflict_type": "effect_size_disagreement",
  "explanation": "Both papers find that exercise reduces depressive symptoms, so the direction of the effect agrees. Paper A reports a very large effect from one small trial, while Paper B pools 39 trials and finds a moderate effect that shrinks to a small one in the highest-quality trials. The disagreement is about how large the benefit is, not whether it exists."
}"""


def few_shot(text_a: str, text_b: str) -> list[dict]:
    instruction = (
        "Below are the abstracts of two scientific papers (Paper A and Paper B) "
        "that address the same research question but reach different conclusions. "
        "Identify the scientific conflict between them.\n\n"
        f"{OUTPUT_SPEC}"
    )
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"{instruction}\n\n{papers_block(EXAMPLE_A, EXAMPLE_B)}"},
        {"role": "assistant", "content": EXAMPLE_ANSWER},
        {"role": "user", "content": f"{instruction}\n\n{papers_block(text_a, text_b)}"},
    ]


# --- Strategy 3: structured evidence comparison --------------------------------

def structured(text_a: str, text_b: str) -> list[dict]:
    user = (
        "Below are the abstracts of two scientific papers (Paper A and Paper B) "
        "that address the same research question but reach different conclusions.\n\n"
        f"{papers_block(text_a, text_b)}\n\n"
        "Work through the comparison step by step before deciding. First fill in an "
        "\"analysis\" object with these keys:\n"
        "- \"research_question\": the shared question both papers address\n"
        "- \"claim_a\" and \"claim_b\": the main finding of each paper\n"
        "- \"method_a\" and \"method_b\": study design, data/benchmark and baselines or controls\n"
        "- \"outcome_a\" and \"outcome_b\": what was measured\n"
        "- \"same_direction\": true if both papers find an effect in the same direction\n"
        "- \"is_later_reevaluation\": true if Paper B re-runs or re-tests Paper A's setup\n"
        "- \"key_difference\": the single difference that best explains the disagreement\n\n"
        "Then use the analysis to choose the label. Rules of thumb: if Paper B repeats Paper A's "
        "experiment and the result does not hold, prefer replication_failure; if both papers test "
        "the same hypothesis and reach opposite answers, prefer contradictory_results; if the "
        "difference is mainly in study design, data or controls, prefer methodological_disagreement.\n\n"
        "Return a JSON object with the key \"analysis\" followed by the keys "
        "\"conflicting_claim\", \"conflict_type\" and \"explanation\".\n\n"
        f"{OUTPUT_SPEC}"
    )
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


STRATEGIES = {
    "zero_shot": zero_shot,
    "few_shot": few_shot,
    "structured": structured,
}
