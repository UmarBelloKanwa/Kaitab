#feedple_ai_sdk.py
from feedple_sdk import FeedpleSDK
from feedple_sdk import Identity
from app.core.database import engine as db
import os

FEEDPLE_AI_API_KEY = os.getenv("FEEDPLE_AI_API_KEY")

sdk = FeedpleSDK(
    db=db,
    api_key=FEEDPLE_AI_API_KEY,
    identity=Identity(
        name="admin",
        all_tables=True,
    ),
    auto_sync=True, 
    sync_interval=60,  # sync every 60 seconds
)