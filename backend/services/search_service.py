"""
Web Search Service.
Supports Tavily, Brave Search, and SerpAPI with fallback chain.
"""
import logging
from typing import List, Dict, Optional

from core.config import settings

logger = logging.getLogger(__name__)


class SearchService:
    """Multi-provider web search with AI-synthesized answers."""

    async def search(self, query: str, max_results: int = 5) -> List[Dict]:
        """Search the web and return structured results."""
        if settings.TAVILY_API_KEY:
            return await self._tavily_search(query, max_results)
        if settings.BRAVE_SEARCH_API_KEY:
            return await self._brave_search(query, max_results)
        if settings.SERPAPI_KEY:
            return await self._serpapi_search(query, max_results)
        raise RuntimeError("No web search API keys configured.")

    async def search_and_answer(self, query: str) -> str:
        """Search web + synthesize answer via AI router."""
        from core.ai_router import ai_router
        results = await self.search(query)
        context = "\n\n".join(
            f"Source: {r.get('url', '')}\n{r.get('content', r.get('snippet', ''))}" for r in results
        )
        return await ai_router.route(
            prompt=f"Answer this question based on search results:\n\nQuestion: {query}\n\nSearch Results:\n{context}\n\nProvide a concise, accurate answer with source references.",
        )

    async def _tavily_search(self, query: str, max_results: int) -> List[Dict]:
        from tavily import TavilyClient
        client = TavilyClient(api_key=settings.TAVILY_API_KEY)
        resp = client.search(query=query, max_results=max_results)
        return resp.get("results", [])

    async def _brave_search(self, query: str, max_results: int) -> List[Dict]:
        import httpx
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://api.search.brave.com/res/v1/web/search",
                params={"q": query, "count": max_results},
                headers={"X-Subscription-Token": settings.BRAVE_SEARCH_API_KEY},
            )
            data = resp.json()
            return [
                {"title": r["title"], "url": r["url"], "snippet": r.get("description", "")}
                for r in data.get("web", {}).get("results", [])
            ]

    async def _serpapi_search(self, query: str, max_results: int) -> List[Dict]:
        import httpx
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://serpapi.com/search",
                params={"q": query, "api_key": settings.SERPAPI_KEY, "num": max_results},
            )
            return resp.json().get("organic_results", [])


search_service = SearchService()
