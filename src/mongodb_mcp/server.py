#! /usr/bin/env python3
# type: ignore

"""
MCP server for MongoDB.
"""

import json
import logging
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import FastMCP

from .tools.db_operations import (
    aggregate_pipeline,
    close_client,
    delete_document,
    find_documents,
    get_collection_stats,
    insert_document,
    list_collections,
    list_databases,
    update_document,
)
from .tools.id_conversion import convert_objectid_fields

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mongodb-mcp")

mcp = FastMCP("mongodb-mcp")


@mcp.tool()
async def list_all_databases() -> List[str]:
    """
    List all databases in the MongoDB instance.

    Returns:
        List of database names
    """
    try:
        logger.info("Listing all databases")
        databases = await list_databases()
        return databases

    except Exception as e:
        logger.error(f"Error listing databases: {str(e)}")
        raise


@mcp.tool()
async def insert_doc(
    collection_name: str,
    document: Dict[str, Any],
    objectid_fields: Optional[List[str]] = None,
    auto_convert_id: bool = False,
    database_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Insert a document into a MongoDB collection.

    Args:
        collection_name: Name of the collection
        document: Document to insert as dictionary
        objectid_fields: List of field names to convert from string to ObjectId (e.g., ["parent_id", "user_id"])
                        If provided, only these fields will be converted. Takes precedence over auto_convert_id.
        auto_convert_id: If True and objectid_fields is None, automatically converts '_id' field (default: False)
                        Note: MongoDB auto-generates _id as ObjectId, so this is usually not needed for inserts.
        database_name: Name of the database (defaults to 'agent' if not specified)

    Returns:
        Insert result with inserted_id
    """
    try:
        # Convert string ObjectIds to actual ObjectId instances in document
        # Note: Usually not needed for _id since MongoDB auto-generates it
        converted_document = convert_objectid_fields(document, objectid_fields, auto_convert_id)

        logger.info(f"Inserting document into {collection_name}")
        result = await insert_document(collection_name, converted_document, database_name)
        return result

    except Exception as e:
        logger.error(f"Error inserting document: {str(e)}")
        raise


@mcp.tool()
async def update_docs(
    collection_name: str,
    query: Dict[str, Any],
    update: Dict[str, Any],
    upsert: bool = False,
    objectid_fields: Optional[List[str]] = None,
    auto_convert_id: bool = True,
    database_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Update documents in a MongoDB collection.

    Args:
        collection_name: Name of the collection
        query: Query to match documents as dictionary (e.g., {"status": "pending"})
        update: Update operations as dictionary (e.g., {"$set": {"status": "completed"}})
        upsert: Whether to insert if no documents match
        objectid_fields: List of field names to convert from string to ObjectId (e.g., ["_id", "user_id"])
                        If provided, only these fields will be converted. Takes precedence over auto_convert_id.
        auto_convert_id: If True and objectid_fields is None, automatically converts '_id' field (default: True)
        database_name: Name of the database (defaults to 'agent' if not specified)

    Returns:
        Update result information
    """
    try:
        # Convert string ObjectIds to actual ObjectId instances in query
        converted_query = convert_objectid_fields(query, objectid_fields, auto_convert_id)

        logger.info(f"Updating documents in {collection_name}")
        result = await update_document(
            collection_name, converted_query, update, upsert, database_name
        )
        return result

    except Exception as e:
        logger.error(f"Error updating documents: {str(e)}")
        raise


@mcp.tool()
async def delete_docs(
    collection_name: str,
    query: Dict[str, Any],
    objectid_fields: Optional[List[str]] = None,
    auto_convert_id: bool = True,
    database_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Delete documents from a MongoDB collection.

    Args:
        collection_name: Name of the collection
        query: Query to match documents to delete as dictionary
        objectid_fields: List of field names to convert from string to ObjectId (e.g., ["_id", "user_id"])
                        If provided, only these fields will be converted. Takes precedence over auto_convert_id.
        auto_convert_id: If True and objectid_fields is None, automatically converts '_id' field (default: True)
        database_name: Name of the database (defaults to 'agent' if not specified)

    Returns:
        Delete result information
    """
    try:
        # Convert string ObjectIds to actual ObjectId instances in query
        converted_query = convert_objectid_fields(query, objectid_fields, auto_convert_id)

        logger.info(f"Deleting documents from {collection_name}")
        result = await delete_document(collection_name, converted_query, database_name)
        return result

    except Exception as e:
        logger.error(f"Error deleting documents: {str(e)}")
        raise


@mcp.tool()
async def aggregate_docs(
    collection_name: str,
    pipeline: List[Dict[str, Any]],
    objectid_fields: Optional[List[str]] = None,
    auto_convert_id: bool = True,
    database_name: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Execute an aggregation pipeline on a MongoDB collection.

    Args:
        collection_name: Name of the collection
        pipeline: Aggregation pipeline stages as list of dictionaries
        objectid_fields: List of field names to convert from string to ObjectId in pipeline stages
                        If provided, only these fields will be converted. Takes precedence over auto_convert_id.
        auto_convert_id: If True and objectid_fields is None, automatically converts '_id' field (default: True)
        database_name: Name of the database (defaults to 'agent' if not specified)

    Returns:
        List of aggregation results
    """
    try:
        # Convert ObjectIds in pipeline stages (useful for $match stages)
        converted_pipeline = []
        for stage in pipeline:
            converted_stage = convert_objectid_fields(stage, objectid_fields, auto_convert_id)
            converted_pipeline.append(converted_stage)

        logger.info(f"Running aggregation on {collection_name}")
        results = await aggregate_pipeline(
            collection_name, converted_pipeline, database_name
        )
        return results

    except Exception as e:
        logger.error(f"Error in aggregation: {str(e)}")
        raise


@mcp.tool()
async def list_all_collections(database_name: Optional[str] = None) -> List[str]:
    """
    List all collections in the MongoDB database.

    Returns:
        List of collection names
    """
    try:
        logger.info("Listing all collections")
        collections = await list_collections(database_name)
        return collections

    except Exception as e:
        logger.error(f"Error listing collections: {str(e)}")
        raise


@mcp.tool()
async def query_docs(
    collection_name: str,
    query: Optional[Dict[str, Any]] = None,
    projection: Optional[Dict[str, Any]] = None,
    limit: int = 0,
    sort: Optional[List[List[Any]]] = None,
    objectid_fields: Optional[List[str]] = None,
    auto_convert_id: bool = True,
    database_name: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Query documents in a MongoDB collection using dictionary parameters.

    Args:
        collection_name: Name of the collection to search
        query: MongoDB query filter as dictionary (e.g., {"status": "active"})
        projection: Fields to include/exclude as dictionary (e.g., {"name": 1, "_id": 0})
        limit: Maximum number of documents to return (0 means no limit)
        sort: Sort specification as list of [field, direction] pairs (e.g., [["name", 1], ["date", -1]])
        objectid_fields: List of field names to convert from string to ObjectId (e.g., ["_id", "user_id"])
                        If provided, only these fields will be converted. Takes precedence over auto_convert_id.
        auto_convert_id: If True and objectid_fields is None, automatically converts '_id' field (default: True)
        database_name: Name of the database (defaults to 'agent' if not specified)

    Returns:
        List of matching documents
    """
    try:
        # Handle limit parameter - use None if limit is 0 (default)
        parsed_limit = None if limit == 0 else int(limit)

        # Convert string ObjectIds to actual ObjectId instances
        converted_query = convert_objectid_fields(query, objectid_fields, auto_convert_id) if query else None

        logger.info(
            f"Querying documents in {collection_name} with query: {converted_query}"
        )
        results = await find_documents(
            collection_name=collection_name,
            query=converted_query,
            projection=projection,
            limit=parsed_limit,
            sort=sort,
            database_name=database_name,
        )
        return results

    except Exception as e:
        logger.error(f"Error querying documents: {str(e)}")
        raise


@mcp.tool()
async def get_stats(
    collection_name: str,
    database_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Get statistics for a MongoDB collection.

    Args:
        collection_name: Name of the collection

    Returns:
        Collection statistics including document count, size, etc.
    """
    try:
        logger.info(f"Getting stats for collection {collection_name}")
        stats = await get_collection_stats(collection_name, database_name)
        return stats

    except Exception as e:
        logger.error(f"Error getting collection stats: {str(e)}")
        raise


@mcp.tool()
async def get_collection_schema(
    collection_name: str,
    sample_size: int = 100,
    database_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Analyze a MongoDB collection to infer its schema including field types.

    Args:
        collection_name: Name of the collection to analyze
        sample_size: Number of documents to sample for schema analysis (default: 100)
        database_name: Name of the database (defaults to 'agent' if not specified)

    Returns:
        Dictionary containing schema information with field names, types, and statistics
    """
    try:
        logger.info(f"Analyzing schema for collection {collection_name}")

        # Get sample documents for analysis
        sample_docs = await find_documents(
            collection_name=collection_name,
            query={},
            limit=sample_size,
            database_name=database_name
        )

        if not sample_docs:
            return {
                "collection": collection_name,
                "database": database_name or "agent",
                "document_count": 0,
                "sample_size": 0,
                "fields": {},
                "message": "Collection is empty"
            }

        # Analyze schema
        field_analysis = {}
        total_docs = len(sample_docs)

        def analyze_value(value):
            """Determine the type of a value"""
            if value is None:
                return "null"
            elif isinstance(value, bool):
                return "boolean"
            elif isinstance(value, int):
                return "integer"
            elif isinstance(value, float):
                return "double"
            elif isinstance(value, str):
                # Check if it looks like an ObjectId
                if len(value) == 24 and all(c in '0123456789abcdefABCDEF' for c in value):
                    return "objectid_string"
                return "string"
            elif isinstance(value, list):
                if not value:
                    return "array(empty)"
                # Analyze array element types
                element_types = set()
                for item in value[:10]:  # Sample first 10 elements
                    element_types.add(analyze_value(item))
                if len(element_types) == 1:
                    return f"array({element_types.pop()})"
                else:
                    return f"array(mixed: {', '.join(sorted(element_types))})"
            elif isinstance(value, dict):
                return "object"
            else:
                return f"unknown({type(value).__name__})"

        def analyze_field_recursive(obj, prefix=""):
            """Recursively analyze nested fields"""
            if not isinstance(obj, dict):
                return

            for key, value in obj.items():
                field_path = f"{prefix}.{key}" if prefix else key

                if field_path not in field_analysis:
                    field_analysis[field_path] = {
                        "types": {},
                        "null_count": 0,
                        "total_occurrences": 0,
                        "sample_values": []
                    }

                field_info = field_analysis[field_path]
                field_info["total_occurrences"] += 1

                if value is None:
                    field_info["null_count"] += 1

                value_type = analyze_value(value)
                field_info["types"][value_type] = field_info["types"].get(value_type, 0) + 1

                # Store sample values (up to 5)
                if len(field_info["sample_values"]) < 5 and value is not None:
                    if value not in field_info["sample_values"]:
                        field_info["sample_values"].append(value)

                # Recursively analyze nested objects
                if isinstance(value, dict):
                    analyze_field_recursive(value, field_path)
                elif isinstance(value, list) and value and isinstance(value[0], dict):
                    # Analyze first few objects in array
                    for item in value[:3]:
                        if isinstance(item, dict):
                            analyze_field_recursive(item, field_path)

        # Analyze all documents
        for doc in sample_docs:
            analyze_field_recursive(doc)

        # Process analysis results
        schema_fields = {}
        for field_path, analysis in field_analysis.items():
            # Determine primary type
            most_common_type = max(analysis["types"].items(), key=lambda x: x[1])

            # Calculate statistics
            occurrence_percentage = (analysis["total_occurrences"] / total_docs) * 100
            null_percentage = (analysis["null_count"] / analysis["total_occurrences"]) * 100 if analysis["total_occurrences"] > 0 else 0

            schema_fields[field_path] = {
                "primary_type": most_common_type[0],
                "all_types": dict(analysis["types"]),
                "occurrence_percentage": round(occurrence_percentage, 2),
                "null_percentage": round(null_percentage, 2),
                "total_occurrences": analysis["total_occurrences"],
                "sample_values": analysis["sample_values"][:3],  # Limit to 3 samples
                "is_mixed_type": len(analysis["types"]) > 1
            }

        # Get collection stats
        try:
            stats = await get_collection_stats(collection_name, database_name)
            actual_count = stats.get("count", 0)
        except:
            actual_count = len(sample_docs)

        return {
            "collection": collection_name,
            "database": database_name or "agent",
            "document_count": actual_count,
            "sample_size": total_docs,
            "fields": schema_fields,
            "field_count": len(schema_fields),
            "analysis_summary": {
                "most_common_fields": sorted(
                    [(field, info["occurrence_percentage"])
                     for field, info in schema_fields.items()],
                    key=lambda x: x[1], reverse=True
                )[:10],
                "objectid_fields": [
                    field for field, info in schema_fields.items()
                    if "objectid_string" in info["all_types"] or "ObjectId" in str(info["primary_type"])
                ],
                "mixed_type_fields": [
                    field for field, info in schema_fields.items()
                    if info["is_mixed_type"]
                ]
            }
        }

    except Exception as e:
        logger.error(f"Error analyzing collection schema: {str(e)}")
        raise


def main():
    """Main entry point for the MCP server."""
    logger.info("Starting MongoDB MCP Server")
    try:
        mcp.run()
    except KeyboardInterrupt:
        logger.info("Shutting down MongoDB MCP Server")
    finally:
        # Cleanup on shutdown
        import asyncio

        asyncio.run(close_client())


if __name__ == "__main__":
    main()
