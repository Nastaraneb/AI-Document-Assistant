from docassist.agent import run_agent


def count_words(text: str) -> int:
    return len(text.split())


TOOLS = [
    {
        "name": "count_words",
        "description": "Count the exact number of words in a piece of text.",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The text to count."},
            },
            "required": ["text"],
        },
    }
]
TOOL_FUNCTIONS = {"count_words": count_words}

questions = [
    "How many words are in: 'The quick brown fox jumps over the lazy dog'?",
    "What is the capital of France?",
    "Which has more words: 'a b c' or 'one two three four five'?",
]

for question in questions:
    print("\nQuestion:", question)
    print("Answer:", run_agent(question, TOOLS, TOOL_FUNCTIONS))