import pandas as pd
import logging
import chainlit as cl
import aiohttp
import io
from utils.config import load_config

logger = logging.getLogger(__name__)
config = load_config()

@cl.step(name="Fetch James' Movie History", type="api")
async def fetch_james_history(config):
    url = config["History"]["history_url"]
    history = []
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            response.raise_for_status()
            df = pd.read_csv(io.StringIO(await response.text()))
            for _, row in df.iterrows():
                history.append((row["Name"], int(row["Year"])))
    return history
