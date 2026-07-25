#!/usr/bin/env python3
import os
import sqlite3
import time
import feedparser
import requests
from bs4 import BeautifulSoup

import nltk
# Ensure required NLTK tokenizer data is present (downloads once, silently)
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)

from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lex_rank import LexRankSummarizer

DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "articles.db")
RSS_URL = "https://news.ycombinator.com/rss"
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fetcher.log")


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS seen_articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT UNIQUE NOT NULL,
                fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                link TEXT,
                summary TEXT
            );
        """)

        # Handle schema migration for existing database files
        cursor.execute("PRAGMA table_info(seen_articles);")
        columns = [row[1] for row in cursor.fetchall()]

        if "link" not in columns:
            try:
                cursor.execute("ALTER TABLE seen_articles ADD COLUMN link TEXT;")
            except sqlite3.OperationalError:
                pass

        if "summary" not in columns:
            try:
                cursor.execute("ALTER TABLE seen_articles ADD COLUMN summary TEXT;")
            except sqlite3.OperationalError:
                pass

        conn.commit()


def log_line(message):
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    log_msg = f"[{timestamp}] {message}"
    print(log_msg)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_msg + "\n")
    except Exception as e:
        print(f"Failed to write to log file: {e}")


def fetch_headlines():
    """
    Fetch the latest headlines from RSS_URL.
    Uses feedparser to parse the RSS stream and returns the latest 5 entries.
    """
    import urllib.request
    try:
        req = urllib.request.Request(
            RSS_URL,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                              'AppleWebKit/537.36 (KHTML, like Gecko) '
                              'Chrome/120.0.0.0 Safari/537.36'
            }
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            content = response.read()
        feed = feedparser.parse(content)
    except Exception:
        # Fallback to direct parsing if urllib fails
        feed = feedparser.parse(RSS_URL)

    return feed.entries[:5]


def generate_summary(text, sentence_count=3):
    """Generate an extractive summary of *text* using LexRank.
    Returns *sentence_count* sentences joined as a single string.
    """
    if not text or not text.strip():
        return ""
    try:
        parser = PlaintextParser.from_string(text, Tokenizer("english"))
        summarizer = LexRankSummarizer()
        sentences = summarizer(parser.document, sentence_count)
        return " ".join(str(s) for s in sentences)
    except Exception as e:
        log_line(f"generate_summary error: {e}")
        return ""


def summarize_url(url, sentence_count=3):
    """Fetch *url*, extract visible text, and return an extractive summary.
    Returns an empty string if fetching or summarization fails.
    """
    if not url:
        return ""
    try:
        resp = requests.get(
            url,
            timeout=10,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                              'AppleWebKit/537.36 (KHTML, like Gecko) '
                              'Chrome/120.0.0.0 Safari/537.36'
            }
        )
        if resp.status_code != 200:
            return ""
        soup = BeautifulSoup(resp.text, "html.parser")
        # Strip out script and style elements
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = " ".join(soup.stripped_strings)
        return generate_summary(text, sentence_count)
    except Exception as e:
        log_line(f"summarize_url failed for {url}: {e}")
        return ""
