from functools import lru_cache

from openai import AsyncAzureOpenAI, AzureOpenAI

from app.core.settings import get_settings


@lru_cache
def get_azure_openai_client() -> AzureOpenAI:
    settings = get_settings()
    if not settings.azure_openai_is_configured:
        raise RuntimeError("Azure OpenAI is not configured")

    return AzureOpenAI(
        api_key=settings.azure_openai_api_key,
        api_version=settings.azure_openai_api_version,
        azure_endpoint=settings.azure_openai_endpoint,
        timeout=settings.azure_openai_timeout_seconds,
        max_retries=settings.azure_openai_max_retries,
    )


@lru_cache
def get_async_azure_openai_client() -> AsyncAzureOpenAI:
    settings = get_settings()
    if not settings.azure_openai_is_configured:
        raise RuntimeError("Azure OpenAI is not configured")

    return AsyncAzureOpenAI(
        api_key=settings.azure_openai_api_key,
        api_version=settings.azure_openai_api_version,
        azure_endpoint=settings.azure_openai_endpoint,
        timeout=settings.azure_openai_timeout_seconds,
        max_retries=settings.azure_openai_max_retries,
    )
