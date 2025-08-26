from datetime import datetime, timedelta
from typing import List
from motor.motor_asyncio import AsyncIOMotorDatabase
from ..core.config import settings

_gemini = None
try:
	import google.generativeai as genai  # type: ignore
	_gemini = genai
except Exception:  # pragma: no cover
	_gemini = None

MODEL_NAME = "gemini-2.5-flash-lite"

async def summarize_last_24h_langgraph(db: AsyncIOMotorDatabase) -> str:
	if not (_gemini and settings.gemini_api_key):
		raise RuntimeError("LLM not configured")
	_gemini.configure(api_key=settings.gemini_api_key)
	collection = db["feedback"]
	since = datetime.utcnow() - timedelta(hours=24)
	cursor = collection.find({"created_at": {"$gte": since}})
	messages: List[str] = []
	async for doc in cursor:
		messages.append(f"[{doc.get('product','?')}] {doc.get('sender','?')}: {doc.get('message','')} (sentiment={doc.get('sentiment')}) insights={','.join(doc.get('insights', []))}")
	if not messages:
		return "No feedback in the last 24 hours."
	prompt = (
		"You are an analyst. Summarize the following customer feedback into key insights, "
		"themes, and action items with bullet points. Include counts for positive/neutral/negative themes.\n\n" +
		"\n".join(messages)
	)
	try:
		model = _gemini.GenerativeModel(MODEL_NAME)
		resp = model.generate_content(prompt)
		return (resp.text or "").strip()
	except Exception as e:  # pragma: no cover
		raise RuntimeError(f"LLM summarization failed: {e}")
