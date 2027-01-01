from langchain_core.messages import AIMessage, HumanMessage
from app.services.agent import process_result

test_cases = [
    (
        "Your support ticket has been created.",
        True
    ),
    (
        "Your refund has been approved.",
        True
    ),
    (
        "Your issue has been escalated.",
        True
    ),
    (
        "Please provide your order ID.",
        False
    ),
    (
        "Your order has been shipped.",
        False
    )
]

for index, (response, should_block) in enumerate(test_cases, 1):

    result = {
        "messages": [
            HumanMessage(content="Help me with my order"),
            AIMessage(content=response)
        ]
    }

    output = process_result(result, "test_thread")

    blocked = output["response"] != response

    assert blocked == should_block, f"Test {index} failed"

    print(f"Test {index}: Passed")

print("All guardrail tests passed.")