import json
# pyrefly: ignore[missing-import]
import ollama

from app.services.tools import get_order_details, search_return_policy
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
    },
        {
        "type": "function",
        "function": {
            "name": "search_return_policy",
            "description": "Search return policy using product category",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Product category, such as electronics or clothing"
                    }
                },
                "required": ["category"]
            }
        }
    }
]

available_functions = {
    "get_order_details": get_order_details,
    "search_return_policy": search_return_policy
}


def generate_response(customer_message: str):

    messages = [
        {
            "role": "system",
            "content": """
            You are an e-commerce customer support assistant.

            Rules:
            1. Be polite and concise.
            2. Never invent order details.
            3. Use tools whenever business information is required.
            4. Use the category returned by order lookup
               when searching its return policy.
            5. Never promise refunds without verification.
            """
        },
        {
            "role": "user",
            "content": customer_message
        }
    ]

    max_iterations = 5

    for _ in range(max_iterations):

        response = ollama.chat(
            model="qwen3:4b",
            messages=messages,
            tools=tools
        )

        # If no tool call, return the final answer
        if not response.message.tool_calls:
            return response.message.content

        # Store assistant's tool-call message
        messages.append(response.message)

        # Execute requested tools
        for tool_call in response.message.tool_calls:

            function_name = tool_call.function.name

            function_to_call = available_functions.get(
                function_name
            )

            if function_to_call is None:
                result = {"error": "Unknown tool requested"}

            else:
                try:
                    arguments = tool_call.function.arguments

                    result = function_to_call(**arguments)

                except Exception as e:
                    result = {"error": str(e)}

            # Send result back to the LLM
            messages.append({
                "role": "tool",
                "name": function_name,
                "content": json.dumps(result)
            })

    return "Unable to complete the request. Please try again."