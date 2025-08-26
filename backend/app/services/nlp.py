from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from typing import List, Tuple

_analyzer = SentimentIntensityAnalyzer()

SENTIMENT_THRESHOLDS = {
	"positive": 0.35,
	"negative": -0.2,
}

# Strong negative indicators that should likely mark feedback as negative
NEGATIVE_KEYWORDS = [
	"refund", "return", "defective", "broken", "terrible", "awful", "bad quality", "poor quality",
	"did not work", "doesn't work", "not working", "replace", "replacement", "cancel", "money back",
]

def analyze_sentiment(text: str) -> str:
	lower = (text or "").lower()
	# If any strong negative keyword appears, bias towards negative unless it's strongly positive
	if any(k in lower for k in NEGATIVE_KEYWORDS):
		scores = _analyzer.polarity_scores(text)
		compound = scores["compound"]
		# If model thinks it's strongly positive, respect it; otherwise mark negative
		if compound < 0.35:
			return "negative"
		return "positive"
	# Fallback to vanilla VADER thresholds
	scores = _analyzer.polarity_scores(text)
	compound = scores["compound"]
	if compound >= SENTIMENT_THRESHOLDS["positive"]:
		return "positive"
	if compound <= SENTIMENT_THRESHOLDS["negative"]:
		return "negative"
	return "neutral"

KEYWORDS = [
	"price", "quality", "delivery", "support", "return", "refund",
	"feature", "battery", "durability", "design", "recommend", "satisfied",
]

def extract_insights(message: str) -> List[str]:
	lower = message.lower()
	insights: List[str] = []
	for word in KEYWORDS:
		if word in lower:
			insights.append(f"mentions:{word}")
	# simple heuristic for completeness
	if len(message.split()) < 5:
		insights.append("brief-response")
	return insights
