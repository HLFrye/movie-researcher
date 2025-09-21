from typing import List, Dict
from openai import AsyncOpenAI
from llm.base import LLMClient
from models.recommendation_models import Recommendations
import chainlit as cl
import instructor

class OpenAIClient(LLMClient):
    def __init__(self, config):
        api_key = config["LLM"]["api-key"]
        self.chat_client = AsyncOpenAI(api_key=api_key)
        self.recommender_client = instructor.from_openai(self.chat_client)
        self.classifier_model = config["LLM"].get("classifier-model", "gpt-3.5-turbo")
        self.chat_model = config["LLM"].get("chat-model", "gpt-4o-mini")
        self.recommender_model = config["LLM"].get("recommender-model", "gpt-4o-mini")

    async def classify_intent(self, history: List[Dict]) -> str:
        # Wrap history and ask classification question
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a strict intent classifier. "
                    "Read the full conversation history. "
                    "Your only possible outputs are 'recommendation' or 'conversation'. "
                    "Rules:\n"
                    "- If the user is asking for help finding movies, suggestive criteria, or giving examples of movies to get similar ones → classify as 'recommendation'.\n"
                    "- If the user is only asking for factual info about movies (who acted, who directed, trivia) → classify as 'conversation'.\n"
                    "- Do not explain. Do not add punctuation. Output must be lowercase."
                )
            },
            *history,
            {
                "role": "user",
                "content": "What is the user's intent?"
            }
        ]
        resp = await self.chat_client.chat.completions.create(model=self.classifier_model, messages=messages)
        return resp.choices[0].message.content.strip().lower()

    async def chat_response(self, history: List[Dict]) -> str:
        resp = await self.chat_client.chat.completions.create(model=self.chat_model, messages=history)
        return resp.choices[0].message.content

    async def chat_response_stream(self, history: List[Dict]):
        async with cl.Step(name="Generate Chat Response", type="llm"):
            resp = await self.chat_client.chat.completions.create(
                model=self.chat_model,
                messages=history,
                stream=True
            )
            async for part in resp:
                if token := part.choices[0].delta.content or "":
                    yield token

    async def generate_recommendations(self, history: List[Dict]) -> Recommendations:
        async with cl.Step(name="Generate Movie Recommendations", type="llm"):
            recommender_system_prompt = """
            You are a movie recommendation system. Based on the context of this conversation, please recommend as many
            movies as the user has asked for. If no number was specified, recommend 10 movies. Each movie should
            have a rotten tomatoes score of less than 70%, if it has a score at all. Each movie should be streamable
            in the US on one of these platforms: Netflix, Hulu, Amazon Prime, Disney+, HBO Max, Tubi, Youtube. It is
            acceptable to recommend movies that require additional payment to rent.
            """

            messages = history + [
                {"role": "system", "content": recommender_system_prompt},
                {"role": "user", "content": "Based on our conversation, recommend some movies and explain why."}
            ]
            resp = await self.recommender_client.chat.completions.create(
                model=self.recommender_model,
                messages=messages,
                response_model=Recommendations
            )
            return resp

    async def close(self):
        await self.chat_client.close()
        await self.recommender_client.close()
