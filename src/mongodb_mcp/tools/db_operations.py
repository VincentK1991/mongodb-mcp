# type: ignore

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from bson import ObjectId
from pymongo import AsyncMongoClient
from pymongo.errors import PyMongoError

from .config import get_config

logger = logging.getLogger(__name__)

# Get configuration

_client: AsyncMongoClient | None = None


def serialize_bson_document(doc: Any) -> Any:
    """
    Recursively serialize BSON documents to JSON-compatible format.
    Handles ObjectId, datetime, and other BSON types.
    """
    if isinstance(doc, ObjectId):
        return str(doc)
    elif isinstance(doc, datetime):
        return doc.isoformat()
    elif isinstance(doc, dict):
        return {key: serialize_bson_document(value) for key, value in doc.items()}
    elif isinstance(doc, list):
        return [serialize_bson_document(item) for item in doc]
    elif hasattr(doc, "__dict__"):
        # Handle other BSON types that might have custom serialization
        try:
            return str(doc)
        except:
            return repr(doc)
    else:
        return doc


async def get_client() -> AsyncMongoClient:
    """Get the MongoDB client using PyMongo Async API."""
    global _client
    if _client is None:
        config = get_config()
        _client = AsyncMongoClient(config.mongodb_url)
        # Test the connection
        await _client.admin.command("ping")
        logger.info("Connected to MongoDB using PyMongo Async")
    return _client


async def get_database(database_name: Optional[str] = None):
    """
    Get the MongoDB database instance.

    Args:
        database_name: Name of the database (defaults to DEFAULT_DATABASE)

    Returns:
        MongoDB database instance
    """
    client = await get_client()
    config = get_config()
    default_database = config.default_database
    db_name = database_name or default_database
    return client[db_name]


async def list_databases() -> List[str]:
    """
    List all databases in the MongoDB instance.

    Returns:
        List of database names
    """
    try:
        client = await get_client()
        # List all databases
        db_list = await client.list_database_names()

        logger.info(f"Found {len(db_list)} databases")
        return db_list

    except PyMongoError as e:
        logger.error(f"Error listing databases: {str(e)}")
        raise Exception(f"MongoDB list databases error: {str(e)}")


async def find_documents(
    collection_name: str,
    query: Optional[Dict[str, Any]] = None,
    projection: Optional[Dict[str, Any]] = None,
    limit: Optional[int] = None,
    sort: Optional[List[tuple[str, int]]] = None,
    database_name: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Find documents in a collection using PyMongo Async API.

    Args:
        collection_name: Name of the collection
        query: MongoDB query filter (defaults to {} for all documents)
        projection: Fields to include/exclude
        limit: Maximum number of documents to return
        sort: Sort specification as list of (field, direction) tuples
        database_name: Name of the database (defaults to DEFAULT_DATABASE)

    Returns:
        List of matching documents
    """
    try:
        database = await get_database(database_name)
        collection = database[collection_name]

        # Default to empty query if None
        if query is None:
            query = {}

        cursor = collection.find(query, projection)

        if sort:
            cursor = cursor.sort(sort)

        if limit:
            cursor = cursor.limit(limit)

        # Convert cursor to list using PyMongo Async API
        documents = await cursor.to_list(length=None)

        # Convert BSON types to JSON-compatible format
        documents = [serialize_bson_document(doc) for doc in documents]

        logger.info(f"Found {len(documents)} documents in {collection_name}")
        return documents

    except PyMongoError as e:
        logger.error(f"Error finding documents in {collection_name}: {str(e)}")
        raise Exception(f"MongoDB find error: {str(e)}")


async def insert_document(
    collection_name: str,
    document: Dict[str, Any],
    database_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Insert a document into a collection using PyMongo Async API.

    Args:
        collection_name: Name of the collection
        document: Document to insert
        database_name: Name of the database (defaults to DEFAULT_DATABASE)

    Returns:
        Result with inserted_id
    """
    try:
        database = await get_database(database_name)
        collection = database[collection_name]

        result = await collection.insert_one(document)

        logger.info(
            f"Inserted document in {collection_name} with id: {result.inserted_id}"
        )
        return {
            "inserted_id": str(result.inserted_id),
            "acknowledged": result.acknowledged,
        }

    except PyMongoError as e:
        logger.error(f"Error inserting document in {collection_name}: {str(e)}")
        raise Exception(f"MongoDB insert error: {str(e)}")


async def update_document(
    collection_name: str,
    query: Dict[str, Any],
    update: Dict[str, Any],
    upsert: bool = False,
    database_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Update documents in a collection using PyMongo Async API.

    Args:
        collection_name: Name of the collection
        query: Query to match documents
        update: Update operations
        upsert: Whether to insert if no match found
        database_name: Name of the database (defaults to DEFAULT_DATABASE)

    Returns:
        Update result information
    """
    try:
        database = await get_database(database_name)
        collection = database[collection_name]

        result = await collection.update_many(query, update, upsert=upsert)

        logger.info(f"Updated {result.modified_count} documents in {collection_name}")
        return {
            "matched_count": result.matched_count,
            "modified_count": result.modified_count,
            "upserted_id": str(result.upserted_id) if result.upserted_id else None,
            "acknowledged": result.acknowledged,
        }

    except PyMongoError as e:
        logger.error(f"Error updating documents in {collection_name}: {str(e)}")
        raise Exception(f"MongoDB update error: {str(e)}")


async def delete_document(
    collection_name: str,
    query: Dict[str, Any],
    database_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Delete documents from a collection using PyMongo Async API.

    Args:
        collection_name: Name of the collection
        query: Query to match documents to delete
        database_name: Name of the database (defaults to DEFAULT_DATABASE)

    Returns:
        Delete result information
    """
    try:
        database = await get_database(database_name)
        collection = database[collection_name]

        result = await collection.delete_many(query)

        logger.info(f"Deleted {result.deleted_count} documents from {collection_name}")
        return {
            "deleted_count": result.deleted_count,
            "acknowledged": result.acknowledged,
        }

    except PyMongoError as e:
        logger.error(f"Error deleting documents from {collection_name}: {str(e)}")
        raise Exception(f"MongoDB delete error: {str(e)}")


async def aggregate_pipeline(
    collection_name: str,
    pipeline: List[Dict[str, Any]],
    database_name: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Execute an aggregation pipeline on a collection using PyMongo Async API.

    Args:
        collection_name: Name of the collection
        pipeline: Aggregation pipeline stages
        database_name: Name of the database (defaults to DEFAULT_DATABASE)

    Returns:
        List of aggregation results
    """
    try:
        database = await get_database(database_name)
        collection = database[collection_name]

        # Execute aggregation pipeline
        # For PyMongo 4.x async, aggregate returns a coroutine that needs to be awaited
        cursor = await collection.aggregate(pipeline)
        results = []
        async for doc in cursor:
            results.append(doc)

        # Convert BSON types to JSON-compatible format
        results = [serialize_bson_document(doc) for doc in results]

        logger.info(f"Aggregation on {collection_name} returned {len(results)} results")
        return results

    except PyMongoError as e:
        logger.error(f"Error in aggregation pipeline for {collection_name}: {str(e)}")
        raise Exception(f"MongoDB aggregation error: {str(e)}")


async def list_collections(database_name: Optional[str] = None) -> List[str]:
    """
    List all collections in the database using PyMongo Async API.

    Args:
        database_name: Name of the database (defaults to DEFAULT_DATABASE)

    Returns:
        List of collection names
    """
    try:
        database = await get_database(database_name)
        collections = await database.list_collection_names()

        logger.info(f"Found {len(collections)} collections")
        return collections

    except PyMongoError as e:
        logger.error(f"Error listing collections: {str(e)}")
        raise Exception(f"MongoDB list collections error: {str(e)}")


async def get_collection_stats(
    collection_name: str,
    database_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Get statistics for a collection using PyMongo Async API.

    Args:
        collection_name: Name of the collection
        database_name: Name of the database (defaults to DEFAULT_DATABASE)

    Returns:
        Collection statistics
    """
    try:
        database = await get_database(database_name)

        stats = await database.command("collStats", collection_name)

        # Extract useful stats and make them JSON serializable
        result = {
            "ns": stats.get("ns"),
            "count": stats.get("count", 0),
            "size": stats.get("size", 0),
            "avgObjSize": stats.get("avgObjSize", 0),
            "storageSize": stats.get("storageSize", 0),
            "totalIndexSize": stats.get("totalIndexSize", 0),
            "indexSizes": stats.get("indexSizes", {}),
        }

        logger.info(f"Retrieved stats for collection {collection_name}")
        return result

    except PyMongoError as e:
        logger.error(f"Error getting stats for {collection_name}: {str(e)}")
        raise Exception(f"MongoDB stats error: {str(e)}")


async def close_client():
    """Close the MongoDB client connection."""
    global _client
    if _client:
        await _client.close()
        _client = None
        logger.info("MongoDB client connection closed")
