from fastapi import FastAPI
from pydantic import BaseModel
from backend.agent import generate_answer

app = FastAPI()

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    # Pass the user's message to our new agent
    answer = generate_answer(request.message)
    return {"response": answer}

# To run this, type in your terminal: uvicorn backend.app:app --reload