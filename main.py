
import os

from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

# Load environment variables
load_dotenv()

# Read configuration
MODEL_NAME = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)

TEMPERATURE = float(
    os.getenv("OLLAMA_TEMPERATURE", "0")
)

NUM_CTX = int(
    os.getenv("OLLAMA_NUM_CTX", "2048")
)

NUM_PREDICT = 256

# Reuse one model instance
_llm = None


def get_llm():
    """
    Create and reuse the local language model.
    """

    global _llm

    if _llm is None:
        _llm = ChatOllama(
            model=MODEL_NAME,
            base_url=BASE_URL,
            temperature=TEMPERATURE,
            num_ctx=NUM_CTX,
            num_predict=800
        )

    return _llm


def test_llm():
    """
    Test communication between Python,
    LangChain and Ollama.
    """

    print("Connecting to local AI model...")

    try:
        llm = get_llm()

        messages = [
            SystemMessage(
                content=(
                    "You are a helpful AI assistant. "
                    "Answer in simple language."
                )
            ),
            HumanMessage(
                content=(
                    "Explain what a Talent Market Scout "
                    "Agent does in 3 simple sentences."
                )
            ),
        ]

        response = llm.invoke(messages)

        print("\nAI RESPONSE:")
        print(response.content)

        print("\nLLM CONNECTION SUCCESSFUL!")

    except Exception as error:
        print("\nLLM CONNECTION FAILED!")
        print("Error:", error)


if __name__ == "__main__":
    test_llm()
