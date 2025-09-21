import feedparser
from itertools import takewhile, islice
from bs4 import BeautifulSoup
import logging
import chainlit
import aiohttp
import re

logger = logging.getLogger(__name__)

@chainlit.step(name="Fetch Podcast Movie History", type="api")
async def fetch_podcast_history(config):
    url = config["Podcast"]["rss_url"]  # hjwt_url

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as response:
            # Ensure the response is successful
            response.raise_for_status()
            # Read the response content as text
            feed_content = await response.text()
    
    # Parse the feed content using feedparser
    feed = feedparser.parse(feed_content)
    history = []
    for entry in feed.entries:
        summary = entry.summary
        if summary is None:
            logger.info(f"No summary available for entry: {entry.title}")
            continue

        entry_movies = try_or_none(get_movies_and_year, entry) or \
            try_or_none(get_movie_and_year_from_early_episodes, entry) or \
            try_or_none(get_other_movies_and_year, entry) or \
            try_or_none(get_regex_only_history, entry)

        if entry_movies is None:
            logger.info(f"Could not extract movies from entry: {entry.title}")
            continue

        history.extend(entry_movies)

    return history

def try_or_none(func, *args):
    try:
        res = func(*args)
        if len(res) == 0:
            return None
        return res
    except Exception:
        # logger.info(f"Error in try_or_none, running {func} with args {args}")
        return None

def get_movie_and_year_from_early_episodes(entry):
    html_snippet = entry.content[0].value
    soup = BeautifulSoup(html_snippet, "html.parser")
    movies = [x.get_text().strip() for x in soup.contents[1].contents if "<b>" in str(x)]    
    year = int(soup.contents[1].contents[-1].get_text().strip()[1:-1])
    return [(movie, year) for movie in movies]

def get_movies_and_year(entry):
    html_snippet = entry.content[0].value
    soup = BeautifulSoup(html_snippet, "html.parser")
    movie_nodes = list(islice(takewhile(lambda x: "<br/>" not in str(x), soup.contents), 1, None))
    output = []
    for node in movie_nodes:
        filtered = [x for x in node.contents if "Episode" not in x]
        if len(filtered) < 2:
            parts = filtered[0].get_text().strip().split(" ")
            output.append((parts[0], int(parts[1][1:-1])))
        else:
            output.append((filtered[0].get_text().strip(), int(filtered[1].strip()[1:-1])))
    return output    

def get_other_movies_and_year(entry):
    html_snippet = entry.content[0].value
    soup = BeautifulSoup(html_snippet, "html.parser")
    movies = [x.get_text().strip() for x in soup.contents[1].contents if "<em>" in str(x)]    
    years = [int(x.get_text().strip()[1:-1]) for x in soup.contents[1].contents if re.match(r"\s+\(\d{4}\)", str(x))]
    movieyears = zip(movies, years)
    return list(movieyears)

def get_regex_only_history(entry):
    html_snippet = entry.content[0].value
    soup = BeautifulSoup(html_snippet, "html.parser")
    soup.contents[1].contents
    matches = map(lambda x: re.match(r"^(Episode.*:\s+)?(.*)\((\d{4})\)", x.get_text()), soup.contents[1].contents)
    filtered = filter(lambda x: x is not None, matches)
    return [(x.group(2), int(x.group(3))) for x in filtered]