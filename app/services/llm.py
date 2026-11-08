import json
import ollama

from app.services.tools import get_order_details


# Tell Qwen which tools are available
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_order_details",
            "description": "Get order details using an order ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The customer's order ID"
                    }
                },
                "required": ["order_id"]
            }
        }
    }
]


def generate_response(customer_message: str):

    messages = [
        {
            "role": "system",
            "content": """
            You are an e-commerce customer support assistant.
            Use available tools when you need order information.
            Never invent order details.
            Be polite and concise.
            """
        },
        {
            "role": "user",
            "content": customer_message
        }
    ]

    # First call: let Qwen decide whether to use a tool
    response = ollama.chat(
        model="qwen3:4b",
        messages=messages,
        tools=tools
    )

    # Check whether Qwen requested a tool
    if response.message.tool_calls:

        messages.append(response.message)

        for tool_call in response.message.tool_calls:

            if tool_call.function.name == "get_order_details":

                arguments = tool_call.function.arguments

                result = get_order_details(
                    arguments["order_id"]
                )

                # Send tool result back to Qwen
                messages.append({
                    "role": "tool",
                    "name": "get_order_details",
                    "content": json.dumps(result)
                })

        # Second call: generate final answer using tool result
        response = ollama.chat(
            model="qwen3:4b",
            messages=messages
        )

    return response.message.content