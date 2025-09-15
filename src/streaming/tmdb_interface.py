from models.recommendation_models import (
    Movie,
    Recommendations,
    StreamableMovie,
    StreamableRecommendations,
    SupportedStreamingServices,
)
import chainlit as cl
import asyncio
import aiohttp

class TmdbInterface:
    def __init__(self, config):
        self.api_key = config["TMDB"]["api-key"]

    async def find_streaming_services(self, recommendations: Recommendations) -> StreamableRecommendations:
        async with cl.Step(name="Find Streaming Services", type="api"):
            tasks = [self._perform_lookup(movie) for movie in recommendations.movies]
            results = await asyncio.gather(*tasks, return_exceptions=False)
            return StreamableRecommendations(movies=results)

    async def _perform_lookup(self, movie: Movie) -> StreamableMovie:
        # Search for the movie to get its TMDB ID
        search_result = await self._search_movie(movie.title, movie.year)
        if not search_result:
            return StreamableMovie(
                title=movie.title,
                year=movie.year,
                rationale=movie.rationale,
                streaming_platforms=[]
            )
        movie_id = search_result["id"]
        # Get streaming providers for the movie
        providers = await self._search_providers_for_movie(movie_id)
        return StreamableMovie(
            title=movie.title,
            year=movie.year,
            rationale=movie.rationale,
            streaming_platforms=providers
        )

    async def _search_movie(self, title: str, year: int | None) -> dict | None:
        params = {
            "api_key": self.api_key,
            "query": title,
        }
        if year:
            params["year"] = year
        url = "https://api.themoviedb.org/3/search/movie"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    results = data.get("results", [])
                    return results[0] if results else None
                else:
                    response.raise_for_status()

    async def _search_providers_for_movie(self, movie_id: int) -> dict | None:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}/watch/providers"
        params = {"api_key": self.api_key}
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    us_data = data.get("results", {}).get("US", {})
                    providers = []
                    for key in ("flatrate", "rent"):
                        if key in us_data:
                            providers.extend([prov["provider_name"] for prov in us_data[key]])
                    # Filter providers to only include supported streaming services
                    providers = [prov for prov in providers if prov in SupportedStreamingServices]
                    return providers if providers else []
                else:
                    response.raise_for_status()
