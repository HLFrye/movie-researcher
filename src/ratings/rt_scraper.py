import aiohttp
from bs4 import BeautifulSoup
import chainlit as cl

@cl.step(name="Fetch RT Scores", type="api")
async def fetch_rt_scores(url: str) -> dict:
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            html = await response.text()
            soup = BeautifulSoup(html, 'html.parser')
            # CSS selectors for the two scores
            selector_1 = 'media-scorecard > rt-text:nth-of-type(1)'
            selector_3 = 'media-scorecard > rt-text:nth-of-type(3)'
            score_elem_1 = soup.select_one(selector_1)
            score_elem_3 = soup.select_one(selector_3)
            def clean_score(elem):
                if elem and elem.text:
                    return int(elem.text.strip().replace('%', ''))
                return None
            return {
                'critic_score': clean_score(score_elem_1),
                'audience_score': clean_score(score_elem_3)
            }
