from app.services.llm import generate_response

response = generate_response(
    "I received a damaged product. What should i do?"
)

print(response)

