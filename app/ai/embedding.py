from enum import StrEnum
from google import genai
from google.genai import types
from langfuse import observe
from app.settings import settings


class EmbeddingTaskType(StrEnum):
    RETRIEVAL_DOCUMENT = "RETRIEVAL_DOCUMENT"
    RETRIEVAL_QUERY = "RETRIEVAL_QUERY"


@observe()
def embed(texts: list[str], task_type: EmbeddingTaskType) -> list[list[float]]:
    with genai.Client(api_key=settings.embedding_model_api_key) as client:
        response = client.models.embed_content(
            model=settings.embedding_model,
            contents=texts,
            config=types.EmbedContentConfig(
                task_type=task_type, output_dimensionality=settings.embedding_dimensions
            ),
        )

    return [embedding.values for embedding in response.embeddings]
