from app.services.llm import generate_response

# Test 1: Order lookup
print(generate_response(
    "Where is my order ORD101?"
))

# Test 2: Return policy
print(generate_response(
    "What is the return policy for electronics?"
))

# Test 3: Multiple tools
print(generate_response(
    "Check order ORD101 and tell me the return policy "
    "for its product category."
))