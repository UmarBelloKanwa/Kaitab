#lifespan.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.core.database import create_db_and_tables, delete_db_tables
from app.features.topics.seed_data import seed_categories_and_topics
from app.features.cortex.scheduler import cortex_posts_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        
        #import app.core.feedple_ai_sdk # initialize feedple SDK

        # Set up DB
        # delete_db_tables()
        
        # create_db_and_tables()
        "Seed Categories should run once"
        # seed_categories_and_topics()

        # Start the books posts scheduler
        # cortex_posts_scheduler.start()

        yield  # Control passes to FastAPI here (app runs)

    # except Exception as e:
    #     raise e

    finally:
        # Shutdown the scheduler when the app stops
        if cortex_posts_scheduler.running:
            cortex_posts_scheduler.shutdown()
            print("Cortex Scheduler Stopped")
