# pyrefly: ignore[missing-import]
from sqlalchemy import text
from app.database import engine

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        print("MySQL connected successfully!")
        print(result.fetchone())

except Exception as e:
    print("Connection failed:", e)