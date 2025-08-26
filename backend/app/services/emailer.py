import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr
from ..core.config import settings

class Emailer:
	def __init__(self) -> None:
		self.host = settings.smtp_host
		self.port = settings.smtp_port or 587
		self.user = settings.smtp_user
		self.password = settings.smtp_password

	def send_text_email(self, to_address: str, subject: str, body: str) -> None:
		self.send_email(to_address, subject, body, None)

	def send_email(self, to_address: str, subject: str, text_body: str, html_body: str | None) -> None:
		if not (self.host and self.user and self.password and to_address):
			return
		if html_body:
			msg = MIMEMultipart("alternative")
			msg.attach(MIMEText(text_body or "", "plain", "utf-8"))
			msg.attach(MIMEText(html_body, "html", "utf-8"))
		else:
			msg = MIMEText(text_body or "", "plain", "utf-8")
		msg["Subject"] = subject
		msg["From"] = formataddr(("FeedbackReports", self.user))
		msg["To"] = to_address
		s = smtplib.SMTP(self.host, self.port)
		s.starttls()
		s.login(self.user, self.password)
		s.send_message(msg)
		s.quit()

emailer = Emailer()
