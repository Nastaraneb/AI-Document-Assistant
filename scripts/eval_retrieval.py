import csv
from pathlib import Path

from docassist.embedder import embed
from docassist.loaders import load_paragraphs
from docassist.search import search

# Part A: prepare the paragraphs (same as try_search.py)
chunks = load_paragraphs(Path("data/raw"))
vectors = embed([c["text"] for c in chunks])

# Part B: read the questions
with open("data/eval_questions.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

# Part C: go through the questions one by one
hit_count = 0
answerable = 0
answerable_scores = []
out_of_scope_scores = []

for row in rows:
    question = row["question"]
    hits = search(question, chunks, vectors, k=3)
    top_score = hits[0][0]
    sources = [chunk["source"] for score, chunk in hits]

    if row["type"] == "out_of_scope":
        out_of_scope_scores.append(top_score)
        result = "-"
    else:
        answerable += 1
        answerable_scores.append(top_score)
        if row["expected_source"] in sources:
            hit_count += 1
            result = "hit"
        else:
            result = "MISS"

    print(row["id"], row["type"], result, round(top_score, 3), sources)

# Part D: summary
print()
print(f"Hit rate@3: {hit_count}/{answerable} = {hit_count / answerable:.0%}")
print(f"Average top score, answerable questions: {sum(answerable_scores) / len(answerable_scores):.3f}")
print(f"Average top score, out-of-scope questions: {sum(out_of_scope_scores) / len(out_of_scope_scores):.3f}")
