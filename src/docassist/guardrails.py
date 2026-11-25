import re

LABEL_PATTERN = re.compile(r"[\w.-]+\.txt #\d+")


def check_output(answer: str, refusal: str, allowed_labels: set[str]) -> tuple[bool, str]:
    """Check that an answer is a refusal or cites only labels that were retrieved."""
    if answer.strip() == refusal:
        return True, "refusal"

    cited = set(LABEL_PATTERN.findall(answer))
    if not cited:
        return False, "no citation"

    unknown = cited - allowed_labels
    if unknown:
        return False, f"unknown citation: {sorted(unknown)}"

    return True, "ok"