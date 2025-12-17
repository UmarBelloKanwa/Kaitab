from apscheduler.schedulers.background import BackgroundScheduler
from .service import CortexService
from datetime import datetime, timedelta

cortex_posts_scheduler = BackgroundScheduler()

cortex_posts_scheduler.add_job(
    CortexService.create_daily_posts_based_on_articles,
    trigger="cron",
    hour=0,
    minute=0,
    id="daily_article_posts",
    replace_existing=True,
)

# # optional immediate run
# cortex_posts_scheduler.add_job(
#     CortexService.create_daily_posts_based_on_articles,
#     trigger="date",
#     run_date=datetime.now() + timedelta(seconds=1),  # ensure it's in the future
#     id="daily_article_posts_initial",
# )
