from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
	mongodb_uri: str = "mongodb://localhost:27017"
	mongodb_db: str = "feedback_reports"

	smtp_host: str | None = None
	smtp_port: int | None = 587
	smtp_user: str | None = None
	smtp_password: str | None = None

	insights_recipient: str | None = None
	insights_schedule_time: str = "08:00"

	backend_host: str = "0.0.0.0"
	backend_port: int = 8000

	allowed_origins: List[str] = ["http://localhost:5173"]

	gemini_api_key: str | None = None

	class Config:
		env_file = ".env"
		env_prefix = ""
		case_sensitive = False

settings = Settings()
