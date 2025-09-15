import chainlit as cl
import logging
from utils.config import load_config
from llm.openai import OpenAIClient 
from ratings.omdb_interface import OmdbInterface
from streaming.tmdb_interface import TmdbInterface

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

    match classification:
        case "recommendation":
            logger.info("Classified as recommendation.")
            recommendations = await client.generate_recommendations(histories[user_id])
            scored_recommendations = await omdb.score_recommendations(recommendations)
            streaming_recommendations = await tmdb.find_streaming_services(scored_recommendations)
            combined_recs = zip(scored_recommendations.movies, streaming_recommendations.movies)
            
            response = "Here are some movie recommendations:\n"
            response += "| Title | Year | Rationale | Critic Score | Audience Score | Streaming Platforms |\n"
            response += "|-------|------|-----------|--------------|----------------|---------------------|\n"
            for rec, streaming in combined_recs:
                streaming_platforms = ', '.join(streaming.streaming_platforms) if hasattr(streaming, 'streaming_platforms') and streaming.streaming_platforms else 'N/A'
                response += f"| {rec.title} | {rec.year} | {rec.rationale} | {rec.critic_score if rec.critic_score is not None else 'N/A'} | {rec.audience_score if rec.audience_score is not None else 'N/A'} | {streaming_platforms} |\n"

            responder = "tool"
            logger.info(f"Generated recommendations: {response}")
        case "conversation":
            logger.info("Classified as conversation.")
            response = await client.chat_response(histories[user_id])
            responder = "assistant"
        case _:
            response = "Sorry, I didn't understand your request."
            responder = "assistant"
            logger.warning(f"Unknown classification: {classification}")


    # Add assistant response to history    
    histories[user_id].append({"role": responder, "content": response})
    logger.info(f"Response sent: {response}")
    await cl.Message(content=response).send()
