from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import FastAPI
from .core.config import settings
from .db.mongo import get_database
from .services.insights import summarize_last_24h_rich
from .services.emailer import emailer

_scheduler: AsyncIOScheduler | None = None

async def _send_daily_insights() -> None:
	db = await get_database()
	text_body, html_body = await summarize_last_24h_rich(db)
	if settings.insights_recipient:
		emailer.send_email(settings.insights_recipient, "Daily Product Feedback Insights", text_body, html_body)

async def init_scheduler(app: FastAPI) -> None:
	global _scheduler
	if _scheduler is not None:
		return
	_scheduler = AsyncIOScheduler()
	# Parse HH:MM
	try:
		hh, mm = settings.insights_schedule_time.split(":")
		hh = int(hh)
		mm = int(mm)
	except Exception:
		hh, mm = 8, 0
	_scheduler.add_job(_send_daily_insights, CronTrigger(hour=hh, minute=mm))
	_scheduler.start()

async def shutdown_scheduler() -> None:
	global _scheduler
	if _scheduler is not None:
		_scheduler.shutdown(wait=False)
		_scheduler = None
