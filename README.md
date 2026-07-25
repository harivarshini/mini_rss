<<<<<<< HEAD
# Mini RSS Fetcher

A lightweight Flask web app that fetches the latest headlines from Hacker News RSS, stores them in a local SQLite database, and displays them in a clean UI.
Each article is enriched with an auto-generated brief summary using extractive NLP (Sumy/LexRank), so you get a quick overview of the story without leaving the app.
Built with Python, Flask, feedparser, BeautifulSoup, and sumy — no external APIs required.

## Features
- **Feed Management**: Add, list, and remove RSS/Atom feeds.
- **Auto-caching**: Parses feeds using `feedparser` and caches articles in a local SQLite database (`articles.db`).
- **Duplicate Prevention**: Detects and skips already-stored articles based on their unique link.
- **Article Viewer**: Shows the latest fetched articles across all feeds or filtered by a specific feed.

## File Structure
```text
mini-rss-fetcher/
├── fetcher.py         # Main Python CLI script
├── requirements.txt   # Third-party dependencies
├── articles.db        # SQLite database (auto-created on run, git-ignored)
└── .gitignore         # Ignores database, python caches, and virtual envs
```

## Setup Instructions

1. **Navigate to the Directory**:
   ```bash
   cd mini-rss-fetcher
   ```

2. **Create and Activate a Virtual Environment** (Optional but recommended):
   ```bash
   # On Windows
   python -m venv .venv
   .venv\Scripts\activate

   # On macOS/Linux
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage Examples

Run `python fetcher.py` without arguments or with `--help` to see all commands:
```bash
python fetcher.py --help
```

### 1. Add RSS Feeds
Add a feed by specifying its URL. You can optionally name it with `--name`.
```bash
python fetcher.py add-feed https://news.ycombinator.com/rss --name "Hacker News"
python fetcher.py add-feed https://feeds.bbci.co.uk/news/rss.xml --name "BBC News"
```

### 2. List Feeds
View all registered feeds and their database IDs:
```bash
python fetcher.py list-feeds
```

### 3. Fetch Articles
Download and cache new articles from all registered feeds:
```bash
python fetcher.py fetch
```

### 4. List Fetched Articles
View articles stored in the database. Defaults to showing the latest 10 articles.
```bash
# View latest 10 articles
python fetcher.py list-articles

# Limit output to 25 articles
python fetcher.py list-articles --limit 25

# Filter articles by feed ID (e.g. feed ID 1)
python fetcher.py list-articles --feed-id 1
```

### 5. Remove a Feed
Remove a feed by its ID. This will also clean up (cascade delete) all stored articles associated with this feed.
```bash
python fetcher.py remove-feed 1
```

## Database Schema
The database `articles.db` consists of two tables:
- `feeds`: Stores registered URLs and names.
- `articles`: Stores feed items, linked to `feeds` via foreign keys with cascade-on-delete.
=======

>>>>>>> cc2512e2094ad77ccb8f733f416c43b8e8081ac2
