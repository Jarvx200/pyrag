from qdrant_client import AsyncQdrantClient
import os
qdrant_client = None

def get_qdrant():
    global qdrant_client

    if qdrant_client is None:
        qdrant_client = AsyncQdrantClient(
            url=f"http://{os.environ.get("QDRANT_HOST","localhost")}:{os.environ.get("QDRANT_PORT", 6333)}"
        )

    return qdrant_client