from app.services.agent import generate_response

response = generate_response(
    "Check order ORD101 and tell me its return policy."
)

print(response)