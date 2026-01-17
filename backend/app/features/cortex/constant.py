from enum import Enum


DAILY_LIMIT_FREE = 5
DAILY_LIMIT_PRO = 50

MONTHLY_TOKENS_FREE = 10000
MONTHLY_TOKENS_PRO = 200000

class ModelName(str, Enum):
    GEMINI_FLASH = "gemini-2.5-flash"
    EMBEDDING_004 = "models/text-embedding-004"