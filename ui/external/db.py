import logging
import os

import aiohttp

logger = logging.getLogger(__name__)


async def insert_doc_into_db(text: str | list[str]) -> None:
    url_base = os.getenv("RETRIEVER_SERVICE_API_BASE")
    url = f"{url_base}/api/v1/document/insert"
    index = os.getenv("RETRIEVER_SERVICE_INDEX_NAME")
    embed_model = os.getenv("RETRIEVER_SERVICE_EMBED_MODEL")

    params = {
        "index": index,
        "embedding_model": embed_model,
    }

    api_key = os.getenv("RETRIEVER_SERVICE_API_KEY")
    headers = {"Authorization": f"Bearer {api_key}"}

    if isinstance(text, str):
        text = [text]
    documents = {"documents": [{"content": text_, "content_type": "text", "meta": {"language": "vi"}} for text_ in text]}

    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(url=url, headers=headers, params=params, json=documents, timeout=aiohttp.ClientTimeout(total=30)) as resp:
                response = await resp.json()
                if response["detail"]["message"] == "INSERT_DOCUMENTS_SUCCESS":
                    logger.info("[Retriever-service] - insert documents success")
                else:
                    logger.debug("[Retriever-service] - insert documents failed")

        except Exception as e:
            logger.error(f"[Retriever-service] - error when call `{url}`: {e}")
