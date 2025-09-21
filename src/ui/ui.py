import chainlit as cl
import logging
from utils.config import load_config
from llm.openai import OpenAIClient 
from ratings.omdb_interface import OmdbInterface
from streaming.tmdb_interface import TmdbInterface
from movie_history.podcast_history import fetch_podcast_history
from movie_history.james_history import fetch_james_history
from models.recommendation_models import Recommendations
import asyncio

logger = logging.getLogger(__name__)
config = load_config()
client = OpenAIClient(config)
omdb = OmdbInterface(config)
tmdb = TmdbInterface(config)

histories = {}

@cl.on_chat_start
async def start():
    user_id = cl.user_session.get("id", "default")
    histories[user_id] = []
    logger.info(f"Chat started. History reset for user: {user_id}")


async def simple_ui(message: cl.Message):
    user_id = cl.user_session.get("id", "default")
    if user_id not in histories:
        histories[user_id] = []
    logger.info(f"Responding to message: {message.content}")
    # Add user message to history
    histories[user_id].append({"role": "user", "content": message.content})
    # Classify intent
    classification = await client.classify_intent(histories[user_id])
    msg = None

    match classification:
        case "recommendation":
            logger.info("Classified as recommendation.")
            recommendations = await client.generate_recommendations(histories[user_id])
            logger.info(f"Initial recommendations: {recommendations}")
            excluded_movie_results = await asyncio.gather(
                fetch_podcast_history(config),
                fetch_james_history(config),
            )
            excluded_movies = [movie for sublist in excluded_movie_results for movie in sublist]
            unseen_movies = [rec for rec in recommendations.movies if (rec.title, rec.year) not in excluded_movies]

            scored_recommendations = await omdb.score_recommendations(Recommendations(movies=unseen_movies))
            streaming_recommendations = await tmdb.find_streaming_services(scored_recommendations)
            combined_recs = zip(scored_recommendations.movies, streaming_recommendations.movies)

            filtered_combined_recs = [
                (rec, streaming)
                for rec, streaming in combined_recs
                if (
                    (rec.critic_score or 1) < 80
                    and (rec.audience_score or 1) < 80
                    and len((streaming.streaming_platforms or [])) > 0
                )
            ]
            
            response = "Here are some movie recommendations:\n"
            response += "| # | Title | Year | Rationale | Critic Score | Audience Score | Streaming Platforms |\n"
            response += "|---|-------|------|-----------|--------------|----------------|---------------------|\n"
            for i, (rec, streaming) in enumerate(filtered_combined_recs, start=1):
                streaming_platforms = ', '.join(streaming.streaming_platforms) if hasattr(streaming, 'streaming_platforms') and streaming.streaming_platforms else 'N/A'
                response += f"| {i} | {rec.title} | {rec.year} | {rec.rationale} | {rec.critic_score if rec.critic_score is not None else 'N/A'} | {rec.audience_score if rec.audience_score is not None else 'N/A'} | {streaming_platforms} |\n"

            responder = "tool"
            logger.info(f"Generated recommendations: {response}")
        case "conversation":
            logger.info("Classified as conversation.")
            msg = cl.Message(content="")
            await msg.send()
            stream = client.chat_response_stream(histories[user_id])
            async for token in stream:
                await msg.stream_token(token)
            response = msg.content
            responder = "assistant"
        case _:
            response = "Sorry, I didn't understand your request."
            responder = "assistant"
            logger.warning(f"Unknown classification: {classification}")


    # Add assistant response to history    
    histories[user_id].append({"role": responder, "content": response})
    logger.info(f"Response sent: {response}")
    if msg is not None:
        await msg.update(content=response)
    else:
        await cl.Message(content=response).send()
