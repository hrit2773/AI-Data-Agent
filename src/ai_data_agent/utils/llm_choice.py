from dotenv import load_dotenv
from langchain_groq import ChatGroq
import os

load_dotenv()


def get_llm(level: str):
    configurations = {
        "high": {
            "model": "openai/gpt-oss-120b",
            "reasoning_effort": "high"
        },
        "medium": {
            "model": "openai/gpt-oss-20b",
            "reasoning_effort": "medium"
        },
        "low": {
            "model": "openai/gpt-oss-20b",
            "reasoning_effort": "low"
        }
    }

    config = configurations.get(level.lower())

    if config is None:
        raise ValueError("Level must be high, medium, or low")

    return ChatGroq(
        model=config["model"],
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0,
        streaming=True,
        reasoning_effort=config["reasoning_effort"]
    )