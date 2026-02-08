from app.db.mongodb import products_collection, outbox_collection
from ..models.product import Product
from motor.motor_asyncio import AsyncIOMotorClientSession
from bson import ObjectId
import json

async def get_product(product_id: str):
    doc = await products_collection.find_one({"_id": ObjectId(product_id)})
    if doc:
        doc["id"] = str(doc["_id"])
        return Product(**doc)
    return None

async def create_product(product: Product, session: AsyncIOMotorClientSession):
    doc = product.dict(exclude_unset=True)
    result = await products_collection.insert_one(doc, session=session)
    product_id = str(result.inserted_id)
    
    # Create event payload (remove _id if present)
    event_payload = doc.copy()
    if "_id" in event_payload:
        del event_payload["_id"]
    event_payload["id"] = product_id
    
    event = {
        "type": "ProductCreated",
        "payload": json.dumps(event_payload),
        "published": False
    }
    await outbox_collection.insert_one(event, session=session)
    return product_id

async def update_product(product_id: str, product: Product, session: AsyncIOMotorClientSession):
    doc = product.dict(exclude_unset=True)
    await products_collection.update_one({"_id": ObjectId(product_id)}, {"$set": doc}, session=session)
    event = {
        "type": "ProductUpdated",
        "payload": json.dumps({"id": product_id, **doc}),
        "published": False
    }
    await outbox_collection.insert_one(event, session=session)

async def delete_product(product_id: str, session: AsyncIOMotorClientSession):
    await products_collection.delete_one({"_id": ObjectId(product_id)}, session=session)
    event = {
        "type": "ProductDeleted",
        "payload": json.dumps({"id": product_id}),
        "published": False
    }
    await outbox_collection.insert_one(event, session=session)
