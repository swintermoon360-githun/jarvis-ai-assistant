"""
Web Search API.
"""
from fastapi import APIRouter
from pydantic import BaseModel

from services.search_service import search_service

router = APIRouter()


class SearchRequest(BaseModel):
    query: str
    max_results: int = 5


@router.post("/")
async def web_search(request: SearchRequest):
    """Search the web and return raw results."""
    results = await search_service.search(request.query, request.max_results)
    return {"results": results}


@router.post("/answer")
async def search_and_answer(request: SearchRequest):
    """Search the web and return an AI-synthesized answer."""
    answer = await search_service.search_and_answer(request.query)
    return {"answer": answer}
