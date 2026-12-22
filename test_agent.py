from app.services.agent import generate_response

thread = "customer_101"

response3 = generate_response(
    "What is its return policy?",
    "customer_202"
)
print("Response 3:", response3)

