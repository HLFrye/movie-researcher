from typing import List, Dict
from models.recommendation_models import Recommendations

# -- Step 1: Abstract LLM client --
class LLMClient:
    async def classify_intent(self, history: List[Dict]) -> str:
        """Return 'conversation' or 'recommendation' (or later: 'other')."""
        raise NotImplementedError

    async def chat_response(self, history: List[Dict]) -> str:
        """Return conversational answer."""
        raise NotImplementedError

    async def generate_recommendations(self, history: List[Dict]) -> Recommendations:
        """Return movie recommendations based on chat history."""
        raise NotImplementedError