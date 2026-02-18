from agent import agent

question = "How many days does refund take?"

result = agent.invoke({"question": question})

print("\n--- FINAL AGENT RESPONSE ---\n")
print(result["answer"])
