from apscheduler.schedulers.background import BackgroundScheduler
from .service import CortexService
from datetime import datetime

cortex_posts_scheduler = BackgroundScheduler()

# 24 hours / 5 posts = 4.8 hours = 4 hours 48 minutes
total_hours = 24
total_posts = 5
interval_hours_float = total_hours / total_posts
interval_hours = int(interval_hours_float)
interval_minutes = int((interval_hours_float - interval_hours) * 60)

# Schedule the job
cortex_posts_scheduler.add_job(
    CortexService.create_daily_posts_based_on_books,
    "interval",
    hours=interval_hours,
    minutes=interval_minutes,
    id="daily_book_posts",  # optional: gives the job a unique ID
    misfire_grace_time=None,  # Run no matter how late
    next_run_time=datetime.now(),  # Optional: run immediately on start
)
