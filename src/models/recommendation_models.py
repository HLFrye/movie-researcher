from pydantic import BaseModel
from typing import List, Literal

class Movie(BaseModel):
    title: str
    year: int | None
    rationale: str

class Recommendations(BaseModel):
    requested_num_recommendations: int
    movies: List[Movie]

class ScoredMovie(Movie):
    critic_score: int | None
    audience_score: int | None

class ScoredRecommendations(BaseModel):
    movies: List[ScoredMovie]

SupportedStreamingServices = ('Netflix', 'Hulu', 'Amazon Video', 'Amazon Prime Video', 'Amazon Prime Video with Ads', 'Disney+', 'HBO Max', 'Tubi', 'YouTube')

class StreamableMovie(Movie):
    streaming_platforms: List[Literal[SupportedStreamingServices]]

class StreamableRecommendations(BaseModel):
    movies: List[StreamableMovie]