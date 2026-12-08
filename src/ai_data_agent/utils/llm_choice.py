from dotenv import load_dotenv
from langchain_groq import ChatGroq
import os

load_dotenv()

def get_llm(level: str):
    models = {
        "high": "openai/gpt-oss-120b",
        "medium": "openai/gpt-oss-20b",
        "low": "openai/gpt-oss-20b"
    }

    model = models.get(level.lower())

    if model is None:
        raise ValueError("Level must be high, medium, or low")

    return ChatGroq(
        model=model,
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0,
        streaming=True
    )
