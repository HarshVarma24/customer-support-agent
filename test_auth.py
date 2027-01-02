from app.services.auth import hash_password, verify_password

password = "Harsh@123"

hashed = hash_password(password)

print("Original:", password)
print("Hashed:", hashed)

print("Correct password:", verify_password(password, hashed))
print("Wrong password:", verify_password("wrong123", hashed))