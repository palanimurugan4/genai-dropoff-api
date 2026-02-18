from ai.intent_parser import IntentParser

def test_parser():
    parser = IntentParser()
    
    queries = [
        "What is the drop rate on the address page?",
        "Show me mobile drop offs for contact info",
        "How many desktop sessions on plans page had drops?",
        "shipping drop analysis",
        "confirmation page drop rate"
    ]
    
    print("--- Intent Parser Test ---")
    for q in queries:
        result = parser.parse(q)
        print(f"Query: '{q}'")
        print(f"Result: {result}")
        print("-" * 20)

if __name__ == "__main__":
    test_parser()
