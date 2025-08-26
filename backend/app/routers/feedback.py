from fastapi import APIRouter, Depends, HTTPException, Body
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Any, Dict
from datetime import datetime, timedelta
from ..db.mongo import get_database
from ..models.feedback import FeedbackIn, FeedbackOut, FeedbackSummary
from ..services.nlp import analyze_sentiment, extract_insights
from ..services.emailer import emailer

router = APIRouter()

@router.post("/webhook/email", response_model=Dict[str, Any])
async def email_webhook(payload: FeedbackIn, db: AsyncIOMotorDatabase = Depends(get_database)) -> Dict[str, Any]:
	"""Ingest feedback and return auto-reply suggestion text, sending email if configured."""
	collection = db["feedback"]
	sentiment = analyze_sentiment(payload.message)
	insights = extract_insights(payload.message)
	created_at = datetime.utcnow()
	doc = {
		"sender": str(payload.sender),
		"product": payload.product,
		"message": payload.message,
		"answers": payload.answers or [],
		"sentiment": sentiment,
		"insights": insights,
		"created_at": created_at,
	}
	res = await collection.insert_one(doc)
	brief = "brief-response" in insights or len(payload.answers or []) == 0
	auto_reply = "Thank you for your feedback! We appreciate it!"
	if brief:
		auto_reply = (
			"Ah ok, however if you have a feedback please share in the replies here. "
			"Thank you!"
		)
	# Try sending email (best-effort)
	try:
		emailer.send_text_email(str(payload.sender), "Thanks for your feedback", auto_reply)
	except Exception:
		pass
	return {"id": str(res.inserted_id), "auto_reply": auto_reply, "sentiment": sentiment, "insights": insights}

@router.post("/webhook/mailgun", response_model=Dict[str, Any])
async def mailgun_webhook(
	payload: Dict[str, Any] = Body(...),
	db: AsyncIOMotorDatabase = Depends(get_database),
) -> Dict[str, Any]:
	"""Map Mailgun webhook payload to FeedbackIn and reuse handler."""
	sender = payload.get("sender") or payload.get("From") or payload.get("recipient")
	product = payload.get("subject", "")
	message = payload.get("stripped-text") or payload.get("body-plain") or payload.get("body", "")
	fi = FeedbackIn(sender=sender, product=product, message=message, answers=None)
	return await email_webhook(fi, db)

@router.post("/webhook/sendgrid", response_model=Dict[str, Any])
async def sendgrid_webhook(
	payload: Dict[str, Any] = Body(...),
	db: AsyncIOMotorDatabase = Depends(get_database),
) -> Dict[str, Any]:
	"""Map SendGrid Inbound Parse payload to FeedbackIn and reuse handler."""
	# SendGrid can post form-encoded or JSON depending on setup; assume JSON here
	sender = payload.get("from") or payload.get("envelope", {}).get("from")
	product = payload.get("subject", "")
	message = payload.get("text", "")
	fi = FeedbackIn(sender=sender, product=product, message=message, answers=None)
	return await email_webhook(fi, db)

@router.get("/feedback/summary/{product}", response_model=FeedbackSummary)
async def get_summary(product: str, db: AsyncIOMotorDatabase = Depends(get_database)) -> FeedbackSummary:
	collection = db["feedback"]
	pipeline = [
		{"$match": {"product": product}},
		{"$group": {
			"_id": "$sentiment",
			"count": {"$sum": 1}
		}}
	]
	totals = {"positive": 0, "neutral": 0, "negative": 0}
	async for row in collection.aggregate(pipeline):
		label = row.get("_id")
		if label in totals:
			totals[label] = row.get("count", 0)
		total = sum(totals.values())
	return FeedbackSummary(product=product, total=total, positive=totals["positive"], neutral=totals["neutral"], negative=totals["negative"]) 

@router.get("/feedback/recent", response_model=int)
async def count_recent(db: AsyncIOMotorDatabase = Depends(get_database)) -> int:
	collection = db["feedback"]
	since = datetime.utcnow() - timedelta(hours=24)
	return await collection.count_documents({"created_at": {"$gte": since}})
