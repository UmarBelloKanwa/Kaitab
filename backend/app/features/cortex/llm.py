from langchain_google_genai.embeddings import GoogleGenerativeAIEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from .constant import ModelName
from app.core.config import GOOGLE_AI_API_KEY

llm = ChatGoogleGenerativeAI(
    model=ModelName.GEMINI_FLASH.value,
    temperature=1.0,  # Gemini 3.0+ defaults to 1.0
    max_tokens=None,
    timeout=None,
    max_retries=2,
    api_key=GOOGLE_AI_API_KEY,
    # other params...
)

embedding_function = GoogleGenerativeAIEmbeddings(
    model=ModelName.EMBEDDING_004.value,
    api_key=GOOGLE_AI_API_KEY,
    output_dimensionality=768,
)