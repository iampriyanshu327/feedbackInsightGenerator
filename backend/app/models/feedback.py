from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Literal
from datetime import datetime

FeedbackSentiment = Literal["positive", "neutral", "negative"]

class FeedbackIn(BaseModel):
	sender: EmailStr
	product: str
	message: str
	answers: Optional[List[str]] = None

class FeedbackOut(BaseModel):
	id: str = Field(alias="_id")
	sender: EmailStr
	product: str
	message: str
	answers: Optional[List[str]] = None
	sentiment: FeedbackSentiment
	insights: List[str]
	created_at: datetime

class FeedbackSummary(BaseModel):
	product: str
	total: int
	positive: int
	neutral: int
	negative: int
