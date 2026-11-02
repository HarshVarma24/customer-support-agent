
# pyrefly: ignore[missing-import]
from fastapi import FastAPI
from app.database import Base, engine
from app.models.ticket import Ticket

app = FastAPI(
    title="Customer Support Resolution Agent",
    description="AI-assisted customer support backend",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {"message": "Customer Support Agent API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
