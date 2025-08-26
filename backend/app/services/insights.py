from datetime import datetime, timedelta
from typing import List, Tuple
from motor.motor_asyncio import AsyncIOMotorDatabase

# Try LLM pipeline first
try:
	from .langgraph_pipeline import summarize_last_24h_langgraph  # type: ignore
except Exception:  # pragma: no cover
	summarize_last_24h_langgraph = None

PieData = Tuple[int, int, int]

def _build_quickchart_pie_url(positive: int, neutral: int, negative: int) -> str:
	# QuickChart pie chart URL
	base = "https://quickchart.io/chart"
	config = {
		"type": "pie",
		"data": {
			"labels": ["Positive", "Neutral", "Negative"],
			"datasets": [{
				"data": [positive, neutral, negative],
				"backgroundColor": ["#22c55e", "#a3a3a3", "#ef4444"]
			}]
		},
		"options": {"plugins": {"legend": {"position": "bottom"}}}
	}
	import json, urllib.parse
	return f"{base}?c={urllib.parse.quote(json.dumps(config), safe='')}&w=600&h=300&format=png"

async def summarize_last_24h(db: AsyncIOMotorDatabase) -> str:
	# Backward-compatible text for logs/etc.
	text, _ = await summarize_last_24h_rich(db)
	return text

async def summarize_last_24h_rich(db: AsyncIOMotorDatabase) -> tuple[str, str]:
	# Try LLM text first
	llm_text: str | None = None
	if summarize_last_24h_langgraph is not None:
		try:
			llm_text = await summarize_last_24h_langgraph(db)
		except Exception:
			llm_text = None
	collection = db["feedback"]
	since = datetime.utcnow() - timedelta(hours=24)
	cursor = collection.find({"created_at": {"$gte": since}})
	total = 0
	pos = 0
	neu = 0
	neg = 0
	keywords: dict[str, int] = {}
	products: dict[str, dict[str, int]] = {}
	async for doc in cursor:
		total += 1
		label = doc.get("sentiment", "neutral")
		if label == "positive":
			pos += 1
		elif label == "negative":
			neg += 1
		else:
			neu += 1
		for tag in doc.get("insights", []):
			keywords[tag] = keywords.get(tag, 0) + 1
		p = doc.get("product", "?")
		products.setdefault(p, {"positive": 0, "neutral": 0, "negative": 0})[label] += 1
	if total == 0:
		no_text = "No feedback in the last 24 hours."
		no_html = "<p>No feedback in the last 24 hours.</p>"
		return no_text, no_html
	pie_url = _build_quickchart_pie_url(pos, neu, neg)
	# Text version
	lines: List[str] = []
	lines.append("Customer Feedback Summary (last 24h)")
	lines.append("")
	lines.append(f"Overall: Total {total}  (+{pos} / ={neu} / -{neg})")
	if keywords:
		lines.append("Top insights:")
		for k, v in sorted(keywords.items(), key=lambda x: x[1], reverse=True)[:10]:
			lines.append(f"- {k}: {v}")
	if products:
		lines.append("")
		lines.append("By product:")
		for p, agg in products.items():
			lines.append(f"- {p}: +{agg['positive']} ={agg['neutral']} -{agg['negative']}")
	if llm_text:
		lines.append("")
		lines.append("LLM Insights:")
		lines.append(llm_text)
	text_out = "\n".join(lines)
	# HTML version
	html_parts: List[str] = []
	html_parts.append("<div style=\"font-family:Inter,Arial,sans-serif;max-width:720px\">")
	html_parts.append("<h2 style=\"margin-bottom:8px\">Customer Feedback Summary (last 24h)</h2>")
	html_parts.append(f"<p style=\"margin-top:0;color:#555\">Overall: Total <b>{total}</b> &nbsp; (+{pos} / ={neu} / -{neg})</p>")
	html_parts.append(f"<img src=\"{pie_url}\" alt=\"Feedback distribution\" style=\"max-width:100%;border:1px solid #eee;border-radius:8px\"/>")
	if keywords:
		html_parts.append("<h3 style=\"margin:16px 0 8px\">Top insights</h3>")
		html_parts.append("<ul style=\"margin:0 0 8px 20px\">")
		for k, v in sorted(keywords.items(), key=lambda x: x[1], reverse=True)[:10]:
			html_parts.append(f"<li><b>{k}</b>: {v}</li>")
		html_parts.append("</ul>")
	if products:
		html_parts.append("<h3 style=\"margin:16px 0 8px\">By product</h3>")
		html_parts.append("<ul style=\"margin:0 0 8px 20px\">")
		for p, agg in products.items():
			html_parts.append(f"<li><b>{p}</b>: +{agg['positive']} =&nbsp;{agg['neutral']} -{agg['negative']}</li>")
		html_parts.append("</ul>")
	if llm_text:
		html_parts.append("<h3 style=\"margin:16px 0 8px\">LLM Insights</h3>")
		html_parts.append(f"<div style=\"white-space:pre-wrap;border-left:3px solid #eee;padding-left:12px;color:#444\">{llm_text}</div>")
	html_parts.append("</div>")
	html_out = "".join(html_parts)
	return text_out, html_out
