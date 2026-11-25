from docassist.guardrails import check_output

REFUSAL = "I can't find this in the documents."
LABELS = {"cat_senses.txt #0", "cat_senses.txt #1"}


def test_refusal_is_ok():
    assert check_output(REFUSAL, REFUSAL, LABELS) == (True, "refusal")


def test_valid_citation_is_ok():
    answer = "Cats have a reflective layer [cat_senses.txt #0]."
    assert check_output(answer, REFUSAL, LABELS) == (True, "ok")


def test_missing_citation_is_rejected():
    ok, reason = check_output("Cats have a reflective layer.", REFUSAL, LABELS)
    assert not ok
    assert reason == "no citation"


def test_invented_citation_is_rejected():
    answer = "Cats sleep a lot [cat_behavior.txt #9]."
    ok, reason = check_output(answer, REFUSAL, LABELS)
    assert not ok
    assert reason.startswith("unknown citation")

def test_two_labels_in_one_bracket():
    answer = "Cats have a reflective layer [cat_senses.txt #0, cat_senses.txt #1]."
    assert check_output(answer, REFUSAL, LABELS) == (True, "ok")