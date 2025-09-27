"""
ObjectId conversion utilities for MongoDB MCP operations.
"""

import logging
import re
from typing import Any, Dict, List, Optional

from bson import ObjectId

logger = logging.getLogger(__name__)


def convert_objectid_fields(
    data: Dict[str, Any],
    objectid_fields: Optional[List[str]] = None,
    auto_convert_id: bool = True
) -> Dict[str, Any]:
    """
    Convert string values that look like ObjectIds to actual ObjectId instances.

    Args:
        data: The dictionary to process
        objectid_fields: Explicit list of field names to convert to ObjectId.
                        If provided, only these fields will be converted.
        auto_convert_id: If True and objectid_fields is None, automatically
                        convert '_id' field. Default: True.

    Returns:
        Dictionary with ObjectId conversions applied
    """
    if not isinstance(data, dict):
        return data

    converted_data = {}

    # ObjectId regex pattern - 24 character hex string
    objectid_pattern = re.compile(r'^[a-fA-F0-9]{24}$')

    # Determine which fields to convert
    if objectid_fields is not None:
        # Explicit list provided - only convert these fields
        fields_to_convert = set(objectid_fields)
    elif auto_convert_id:
        # Default behavior - only convert _id
        fields_to_convert = {'_id'}
    else:
        # No conversion
        fields_to_convert = set()

    for key, value in data.items():
        if isinstance(value, str) and objectid_pattern.match(value) and key in fields_to_convert:
            # Convert string that looks like ObjectId to actual ObjectId
            try:
                converted_data[key] = ObjectId(value)
                logger.debug(f"Converted {key}: '{value}' to ObjectId")
            except Exception as e:
                # If conversion fails, keep original string
                logger.warning(f"Failed to convert {key}: '{value}' to ObjectId: {e}")
                converted_data[key] = value
        elif isinstance(value, dict):
            # Recursively handle nested dictionaries
            converted_data[key] = convert_objectid_fields(value, objectid_fields, auto_convert_id)
        elif isinstance(value, list):
            # Handle arrays that might contain ObjectId strings or nested dicts
            converted_data[key] = [
                convert_objectid_fields(item, objectid_fields, auto_convert_id) if isinstance(item, dict)
                else ObjectId(item) if isinstance(item, str) and objectid_pattern.match(item) and key in fields_to_convert
                else item
                for item in value
            ]
        else:
            converted_data[key] = value

    return converted_data


# Legacy function for backward compatibility
def convert_objectid_fields_legacy(query: Dict[str, Any]) -> Dict[str, Any]:
    """
    Legacy function - converts fields ending with '_id' or named 'id'/'_id'.
    Use convert_objectid_fields() with explicit parameters instead.
    """
    return convert_objectid_fields(query, auto_convert_id=True)
