import asyncio

from apscheduler.schedulers.blocking import BlockingScheduler

from app.db.session import SessionLocal
from app.schemas.dto import SearchRequest
from app.services.job_search import JobSearchService


async def run_search() -> None:
    db = SessionLocal()
    try:
        await JobSearchService(db).run(SearchRequest())
    finally:
        db.close()


def main() -> None:
    scheduler = BlockingScheduler(timezone="Asia/Kolkata")
    scheduler.add_job(lambda: asyncio.run(run_search()), "cron", hour=9, minute=0, id="morning_search")
    scheduler.add_job(lambda: asyncio.run(run_search()), "cron", hour=14, minute=0, id="afternoon_search")
    scheduler.add_job(lambda: asyncio.run(run_search()), "cron", hour=19, minute=0, id="evening_search")
    scheduler.start()


if __name__ == "__main__":
    main()
