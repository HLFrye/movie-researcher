import chainlit as cl
from ui.ui import simple_ui
from utils.logging import setup_logging

setup_logging()
import logging
logger = logging.getLogger(__name__)
logger.info("Logging initialized.")

@cl.on_message
async def main(message: cl.Message):
    logger.info(f"Received message from {message.author}: {message.content}")
    await simple_ui(message)