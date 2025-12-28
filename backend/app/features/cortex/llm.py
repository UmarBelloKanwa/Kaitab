# LCEL lets us chain the output parser directly to the LLM:

from langchain_google_genai import ChatGoogleGenerativeAI
from .constant import ModelName

llm = ChatGoogleGenerativeAI(
    model=ModelName.GEMINI_FLASH.value,
    temperature=1.0,  # Gemini 3.0+ defaults to 1.0
    max_tokens=None,
    timeout=None,
    max_retries=2,
    # other params...
)
