import asyncio
import aiohttp
from utils.config import load_config
import chainlit as cl
from ratings.rt_scraper import fetch_rt_scores
from models.recommendation_models import Recommendations, ScoredRecommendations, ScoredMovie
import logging

logger = logging.getLogger(__name__)

class OmdbInterface:
    API_URL = "http://www.omdbapi.com/"

    def __init__(self, config):
        self.api_key = config["OMDB"]["api-key"]

    async def score_recommendations(self, recommendations: Recommendations) -> ScoredRecommendations:
        async with cl.Step(name="Score Recommendations", type="api"):
            scored_movies = []
            # Gather all movie details in parallel
            details_list = await asyncio.gather(*[
                self.get_movie_details(movie.title, movie.year) for movie in recommendations.movies
            ])
            for movie, details in zip(recommendations.movies, details_list):
                if "tomatoURL" in details:
                    scores = await fetch_rt_scores(details["tomatoURL"])
                    critic_score = scores.get("critic_score")
                    audience_score = scores.get("audience_score")
                else:
                    logger.warning(f"No tomatoURL found for movie: {movie.title}")
                    critic_score = None
                    audience_score = None
                scored_movie = ScoredMovie(
                    title=movie.title,
                    year=movie.year,
                    rationale=movie.rationale,
                    critic_score=critic_score,
                    audience_score=audience_score
                )
                scored_movies.append(scored_movie)
            return ScoredRecommendations(movies=scored_movies)

    async def get_movie_details(self, title: str, year: int) -> dict:
        async with cl.Step(name="Get Movie Details from OMDB", type="api"):
            async with aiohttp.ClientSession() as session:
                params = {
                    "t": title,
                    "y": year,
                    "apikey": self.api_key,
                    "tomatoes": "true"
                }
                async with session.get(self.API_URL, params=params) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        response.raise_for_status()