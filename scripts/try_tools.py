from docassist.llm import MODEL, get_client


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

client = get_client()
messages = [
    {
        "role": "user",
        "content": "How many words are in this sentence: 'The quick brown fox jumps over the lazy dog'?",
    }
]

first = client.messages.create(
    model=MODEL, max_tokens=300, tools=TOOLS, messages=messages
)

# 1. Find the tool request inside Claude's reply
tool_request = next(block for block in first.content if block.type == "tool_use")

# 2. Run the tool ourselves
result = count_words(tool_request.input["text"])

# 3. Send the result back to Claude
messages.append({"role": "assistant", "content": first.content})
messages.append(
    {
        "role": "user",
        "content": [
            {
                "type": "tool_result",
                "tool_use_id": tool_request.id,
                "content": str(result),
            }
        ],
    }
)

second = client.messages.create(
    model=MODEL, max_tokens=300, tools=TOOLS, messages=messages
)
print("stop_reason:", second.stop_reason)
for block in second.content:
    if block.type == "text":
        print(block.text)