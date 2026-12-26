import time

import chromadb
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()
client = genai.Client()  # reads GEMINI_API_KEY from .env

LLM_MODEL = "gemini-3.5-flash-lite"
EMBED_MODEL = "gemini-embedding-001"

db = chromadb.PersistentClient(path="chroma_db")
collection = db.get_or_create_collection("reports", metadata={"hnsw:space": "cosine"})


def with_retry(call):
    """Wait and try again when the free limit or a busy server blocks a call."""
    for wait in (20, 40, 60):
        try:
            return call()
        except errors.APIError as e:
            if e.code not in (429, 500, 503):
                raise
            print(f"Got error {e.code}, waiting {wait}s...")
            time.sleep(wait)
    return call()


def embed(texts, task):
    result = with_retry(lambda: client.models.embed_content(
        model=EMBED_MODEL,
        contents=texts,
        config=types.EmbedContentConfig(task_type=task),
    ))
    return [e.values for e in result.embeddings]
