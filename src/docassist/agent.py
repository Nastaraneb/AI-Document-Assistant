from docassist.llm import MODEL, get_client

MAX_ROUNDS = 5


def run_agent(question, tools, tool_functions, max_rounds=MAX_ROUNDS):
    client = get_client()
    messages = [{"role": "user", "content": question}]

    for round_number in range(max_rounds):
        response = client.messages.create(
            model=MODEL, max_tokens=500, tools=tools, messages=messages
        )
        print(f"round {round_number + 1}: stop_reason = {response.stop_reason}")

        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")

        messages.append({"role": "assistant", "content": response.content})

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                function = tool_functions[block.name]
                result = function(**block.input)
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(result),
                    }
                )
        messages.append({"role": "user", "content": tool_results})

    return "Stopped: too many tool rounds."