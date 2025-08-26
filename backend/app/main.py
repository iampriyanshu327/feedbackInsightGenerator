from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .routers.feedback import router as feedback_router
from .routers.products import router as products_router
from .scheduler import init_scheduler, shutdown_scheduler

app = FastAPI(title="FeedbackReports API")

app.add_middleware(
	CORSMiddleware,
	allow_origins=settings.allowed_origins,
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

app.include_router(products_router, prefix="/products", tags=["products"])
app.include_router(feedback_router, prefix="", tags=["feedback"])

@app.on_event("startup")
async def on_startup():
	await init_scheduler(app)

@app.on_event("shutdown")
async def on_shutdown():
	await shutdown_scheduler()
