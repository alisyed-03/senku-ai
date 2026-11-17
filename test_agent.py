from agent import ask_senku

questions = [
    "How many transactions are in the database?",
    "Which product generated the most revenue?",
    "Which region generated the most revenue?",
    "Compare September and October 2026 sales."
]

for question in questions:
    print("\n" + "=" * 60)
    print("QUESTION:", question)

    answer, history = ask_senku(question)

    print("\nSENKU:", answer)

    print("\nTOOLS USED:")
    for item in history:
        print("-", item["tool"])
        print("  Result:", item["result"])
