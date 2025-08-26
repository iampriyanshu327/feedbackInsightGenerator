from fastapi import APIRouter, Depends
from typing import List
from motor.motor_asyncio import AsyncIOMotorDatabase
from ..db.mongo import get_database

router = APIRouter()

@router.get("", response_model=List[str])
async def list_products(db: AsyncIOMotorDatabase = Depends(get_database)) -> List[str]:
	collection = db["feedback"]
	products = await collection.distinct("product")
	products = [p for p in products if p]
	products.sort()
	return products
