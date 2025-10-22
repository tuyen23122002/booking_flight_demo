import logging
from typing import Any

from comet.utils import AsyncApiClient, RESTResponse, get_api_client

from multi_agents import exceptions

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


class _Settings:
    client: AsyncApiClient
    client_secret: str
    index_name: str
    embed_model: str
    top_k: int
    timeout_in_secs: int
    max_retries: int


def setup(api_host: str, client_secret: str, index_name: str, embed_model: str, top_k: int) -> None:
    _Settings.client = get_api_client(url=api_host, async_client=True)
    _Settings.client_secret = client_secret
    _Settings.index_name = index_name
    _Settings.embed_model = embed_model
    _Settings.top_k = top_k
    _Settings.timeout_in_secs = 30
    _Settings.max_retries = 2


async def insert_docs_into_db(documents: list[dict[str, Any]], query: str) -> None:
    if not documents:
        logger.warning("[Retriever-service] No documents to insert.")
        return

    params = {
        "index": _Settings.index_name,
        "batch_size": 10_000,
        "duplicate_documents": "skip",
        "embedding_model": _Settings.embed_model,
    }

    try:
        body = {
            "documents": [
                {
                    "content": f"{query}\n{doc.get('content', '')}",
                    "content_type": "text",
                    "meta": doc.get("meta", {}),
                }
                for doc in documents
                if "content" in doc  # Chỉ lấy những document hợp lệ
            ]
        }

        insert_res: RESTResponse = await _Settings.client.call_api(
            resource_path="/api/v1/document/insert",
            method="POST",
            query_params=params,
            body=body,
            header_params=await __get_headers(),
            _request_timeout=_Settings.timeout_in_secs,
            max_retries=_Settings.max_retries,
        )

        if insert_res.status != 200:
            logger.error(f"[Retriever-service] Insert failed: {insert_res.reason}")
            raise exceptions.ExternalServiceError(f"Insert failed: {insert_res.reason}")

        insert_res_json = insert_res.get_data()
        message = insert_res_json.get("detail", {}).get("message", "No detail message.")
        logger.info(f"[Retriever-service] Successfully inserted {len(documents)} documents. Server message: {message}")

    except Exception as e:
        logger.exception(f"[Retriever-service] Error inserting documents: {e}")
        raise


async def knowledge_retrieval(query: str, thres_score: float) -> list[Any]:
    if not any([query]):
        raise exceptions.InvalidArgumentError("All input parameters are None. Provide one of: query.")

    params = {
        "query": query,
        "top_k": _Settings.top_k,
        "index": _Settings.index_name,
    }

    retriever_res: RESTResponse = await _Settings.client.call_api(
        resource_path="/api/v1/search/query/knowledge",
        method="POST",
        query_params=params,
        header_params=await __get_headers(),
        _request_timeout=_Settings.timeout_in_secs,
        max_retries=_Settings.max_retries,
    )

    if retriever_res.status != 200:
        logger.error(f"[Retriever-service] retriever message: {retriever_res.reason}")
        raise exceptions.ExternalServiceError(f"[Retriever-service] retriever message: {retriever_res.reason}")

    retriever_data = retriever_res.get_data()
    documents = [res["content"] for res in retriever_data["results"] if res["score"] >= thres_score]
    return documents


async def web_retrieval(query: str, thres_score: float, search_top_k: int = 10) -> list[Any]:
    logger.debug(f"Tool: web_retrieval - query: {query}, top_k: {_Settings.top_k}")

    if not any([query]):
        raise exceptions.InvalidArgumentError("All input parameters are None. Provide one of: query.")

    params = {
        "query": query,
        "top_k": search_top_k,
    }

    retriever_web_res: RESTResponse = await _Settings.client.call_api(
        resource_path="/api/v1/search/query/web",
        method="POST",
        query_params=params,
        header_params=await __get_headers(),
        _request_timeout=_Settings.timeout_in_secs,
        max_retries=_Settings.max_retries,
    )

    if retriever_web_res.status != 200:
        logger.error(f"[Retriever-service] retriever message: {retriever_web_res.reason}")
        raise exceptions.ExternalServiceError(f"[Retriever-service] retriever message: {retriever_web_res.reason}")

    retriever_data = retriever_web_res.get_data()
    documents = []
    for res in retriever_data["results"]:
        if res["score"] >= thres_score:
            documents.append({"content": res["content"], "meta": {"url": res["meta"]["url"]}})
    documents = documents[:_Settings.top_k]
    return documents


async def __get_headers() -> dict[str, str]:
    return {"accept": "application/json", "Content-Type": "application/json", "Authorization": f"Bearer {_Settings.client_secret}"}
