from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.core.database import create_db_and_tables, delete_db_tables
from app.features.topics.seed_data import seed_categories_and_topics
from app.features.posts.scheduler import books_posts_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        # Set up DB
        # delete_db_tables()
        
        # create_db_and_tables()
        "Seed Categories should run once"
        # seed_categories_and_topics()

        # Start the books posts scheduler
        # books_posts_scheduler.start()

        yield  # Control passes to FastAPI here (app runs)

    # except Exception as e:
    #     raise e

    finally:
        # Shutdown the scheduler when the app stops
        if books_posts_scheduler.running:
            books_posts_scheduler.shutdown()
            print("Scheduler stopped")
