# Pydantic v2 moved BaseSettings to pydantic_settings package
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Project configuration loaded from environment or .env file."""

    OPENAI_API_KEY: str = Field(..., env="OPENAI_API_KEY")
    
    # AWS Configuration (Optional)
    AWS_ACCESS_KEY_ID: str = Field(default="", env="AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY: str = Field(default="", env="AWS_SECRET_ACCESS_KEY")
    S3_BUCKET_NAME: str = Field(default="legal-doc-templates", env="S3_BUCKET_NAME")
    AWS_REGION: str = Field(default="us-east-1", env="AWS_REGION")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings() 