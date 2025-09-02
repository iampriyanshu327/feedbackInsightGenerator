import asyncio
import pytest
from httpx import AsyncClient
from fastapi import FastAPI
from backend.app.main import app

@pytest.mark.asyncio
async def test_webhook_and_summary(monkeypatch):
	client = AsyncClient(app=app, base_url="http://test")
	payload = {
		"sender": "iampriyanshu327@gmail.com",
		"product": "TestProduct",
		"message": "Great quality and fast delivery",
		"answers": ["good", "yes", "yes"]
	}
	res = await client.post("/webhook/email", json=payload)
	assert res.status_code == 200
	data = res.json()
	assert "auto_reply" in data
	assert data["sentiment"] in ["positive", "neutral", "negative"]

	sumres = await client.get(f"/feedback/summary/{payload['product']}")
	assert sumres.status_code == 200
	summary = sumres.json()
	assert summary["product"] == payload["product"]
	await client.aclose()
