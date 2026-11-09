from app.services.llm import generate_response

response = generate_response(
    "Can you check the status of order ORD999?"
)

print("\nAgent Response:")
print(response)
print("harsh varma")

