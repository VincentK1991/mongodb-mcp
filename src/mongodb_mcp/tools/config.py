import os
from pydantic import BaseModel, Field
from functools import cache


class Config(BaseModel):
    """
    MongoDB MCP Server Configuration using Pydantic Settings.

    Required environment variables:
    - MONGODB_URL: MongoDB connection string
    - DEFAULT_DATABASE: Default database name
    """

    mongodb_url: str = Field(default_factory=lambda: os.getenv("MONGODB_URL"))
    default_database: str = Field(default_factory=lambda: os.getenv("DEFAULT_DATABASE"))


@cache
def get_config() -> Config:
    """Get the application configuration instance."""
    return Config()
