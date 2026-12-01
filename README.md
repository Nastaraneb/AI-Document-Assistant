# AI Document Intelligence Assistant

A learning project that answers questions about a set of documents using semantic search and, next, an LLM with source citations and guardrails. It is built step by step to practise AI engineering fundamentals: embeddings, retrieval, RAG, guardrails, evaluation, FastAPI, agents and MCP.

> **Status: work in progress.** Semantic search works. The LLM answer step with citations is being built. See the [roadmap](#roadmap).

## What works today

- Loads documents from `.txt` files and splits them into paragraphs, keeping the source file name and paragraph number for later citations.
- Embeds every paragraph with a local model (`all-MiniLM-L6-v2`, 384 dimensions, unit-length vectors).
- Semantic search: returns the top-k paragraphs closest in meaning to a question, with similarity scores.
- A thin wrapper for calling the Claude API (`llm.py`), kept separate so the provider can be swapped.
- Unit tests for the text-cleaning helper.

## How it works

```
Indexing (once)
  data/raw/*.txt -> paragraphs (chunks) -> embeddings (kept in memory)

Question
question -> embedding -> cosine similarity with every chunk -> top-k chunks
          -> score check -> prompt with sources -> LLM -> output guard
          -> answer + citations
Because the vectors have unit length, cosine similarity is a plain dot product, so the whole search is one matrix multiplication.

## Example results (semantic search)

| Question | Top result | Score |
| --- | --- | --- |
| Why do cats push their paws on a blanket? | `cat_behavior.txt` #1 (kneading) | 0.543 |
| Why do cat eyes shine in the dark? | `cat_senses.txt` #0 (tapetum lucidum) | 0.779 |
| How do I bake sourdough bread? (out of scope) | `cat_behavior.txt` #1 | 0.141 |

**Observation:** search always returns something, even when no document can answer. Relevant questions scored about 0.5 to 0.8 and the unrelated one about 0.1. Cat questions that the documents do not cover are likely to land in between, so a single score threshold is not enough. This is why the project adds an evaluation set and guardrails.

## Example answers (RAG)

```
Question: Why do cat eyes shine in the dark?
Answer:   Cat eyes shine in the dark because of the tapetum lucidum, a reflective
          layer behind the retina that bounces light back through the retina so it
          gets a second chance to be detected [cat_senses.txt #0].
Retrieved: cat_senses.txt #0, cat_senses.txt #1, cat_behavior.txt #4

Question: How long is a cat pregnant?
Answer:   I can't find this in the documents.
```

The second question is answerable from general knowledge, but the documents do not contain it, so the assistant refuses instead of guessing.

## Evaluation (retrieval)

`scripts/eval_retrieval.py` runs 21 questions from `data/eval_questions.csv` (18 answerable, 3 out of scope) and checks whether the expected source file appears in the top 3 results.

| Metric | Result |
| --- | --- |
| Hit rate@3 (answerable questions) | 18/18 (100%) |
| Top score, answerable questions | 0.506 to 0.829 |
| Top score, unrelated question | 0.141 |
| Top score, cat-related but not covered | 0.488 and 0.579 |

**Caveats:** the corpus is small (5 files), the check is at file level only, and the questions were written from the same texts, so 100% is an optimistic number. A larger corpus and paragraph-level checks are planned.

**Finding:** questions about cats that the documents do not cover score like real matches, so a score threshold alone cannot detect them. The plan is layered: a low score threshold for unrelated questions, plus the prompt's refusal rule for the rest.

## Guardrails

Three layers, so one failure doesn't break everything:

1. **Score check (code):** if the best match scores below 0.3, refuse without calling the LLM.
2. **Prompt rules:** answer only from the context, cite exact labels, refuse otherwise.
3. **Output guard (code):** reject answers with no citation or an invented one.

Each answer reports which layer produced it (`layer` field).

## Run the API

```
uvicorn docassist.api:app --reload
```

Then open http://127.0.0.1:8000/docs.

- `GET /health` returns `{"status": "ok"}`
- `POST /ask` with `{"question": "..."}` returns `{answer, sources, layer}`.
  `sources` lists the retrieved paragraphs, not necessarily the ones cited in the answer.


## Agent (in progress)

`run_agent` implements the tool-calling loop: the model requests a tool, my code
runs it, the result goes back to the model, repeated for at most 5 rounds.
So far it is demonstrated with a toy `count_words` tool. Connecting it to
document search (`search_documents`) is the next step.

## Project structure

```
AI-Document-Assistant/
  src/docassist/
    text_utils.py     whitespace cleaning
    loaders.py        read .txt files, split into paragraph chunks
    embedder.py       local embedding model
    search.py         top-k semantic search
    llm.py            Claude API wrapper
    api.py: FastAPI app (`GET /health`, `POST /ask`)
    agent.py: generic tool-calling loop (`run_agent`) with a maximum number of rounds
  scripts/
    try_search.py     interactive semantic search
    try_llm.py        one-off LLM call
    try_agent.py: demo of the agent loop with a toy tool
  tests/
    test_text_utils.py
    test_api.py: API tests with the pipeline mocked
  data/
    raw/              the sample documents
    SOURCES.md        where the data comes from
  pyproject.toml
```

## Setup

Requires Python 3.11 or newer.

```
git clone <repository-url>
cd AI-Document-Assistant
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows PowerShell
# source .venv/bin/activate       # macOS / Linux
pip install -e .
```

The first search run downloads the embedding model (about 90 MB).

To use the LLM wrapper, create a `.env` file in the project root:

```
ANTHROPIC_API_KEY=your-key-here
```

`.env` is listed in `.gitignore`. Never commit it.

## Run

```
python scripts/try_search.py      # ask questions, see the top matching paragraphs
python scripts/try_llm.py         # needs the API key
```

Tests:

```
pip install pytest
pytest
```

## Data

The five articles in `data/raw/` are short texts about cats, written with AI assistance for this learning project. They are not authoritative and their facts have not yet been checked against independent sources. See `data/SOURCES.md`.

## Design notes

- **`src/` layout** prevents accidental imports from the working folder, so tests run against the installed package.
- **Local embedding model:** free, works offline and has no rate limits.
- **LLM behind a thin wrapper:** the provider can be swapped without touching the rest of the code.
- **Paragraph chunking** is a baseline. Better strategies will be compared with measurements.

## Roadmap

- [x] Project setup, tests and git
- [x] Paragraph loader
- [x] Embeddings and semantic search
- [x] LLM wrapper
- [x] RAG: grounded answers with source citations and a refusal when the answer is not in the documents
- [x] Retrieval evaluation: hit rate@3 on 21 questions
- [ ] Larger question set and answer-quality evaluation
- [ ] Better chunking strategies
- [ ] Guardrails: input checks, defence against prompt injection in documents, output checks
- [ ] Evaluation set and metrics (retrieval hit rate, answer quality)
- [ ] FastAPI service
- [ ] Agent with tool calling
- [ ] MCP server
- [ ] Docker setup
