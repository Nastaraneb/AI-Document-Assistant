from docassist.llm import ask_llm

system = "You are a helpful assistant. Answer in two short sentences."
print(ask_llm(system, "Why do cat are so cute?"))