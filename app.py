from flask import Flask, render_template, jsonify
import sqlite3
import fetcher

app = Flask(__name__)

# Initialize the database and seen_articles table on application startup
fetcher.init_db()

@app.route("/")
def index():
    try:
        with fetcher.get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT title, fetched_at, link, summary 
                FROM seen_articles 
                ORDER BY fetched_at DESC, id DESC 
                LIMIT 10;
            """)
            rows = cursor.fetchall()
            headlines = [dict(row) for row in rows]
    except Exception as e:
        fetcher.log_line(f"Database error in index route: {e}")
        headlines = []
        
    return render_template("index.html", headlines=headlines)

@app.route("/api/refresh")
def api_refresh():
    try:
        # Fetch the latest 5 headlines from the RSS feed
        entries = fetcher.fetch_headlines()
        new_count = 0
        new_titles = []
        
        with fetcher.get_db() as conn:
            cursor = conn.cursor()
            for entry in entries:
                title = entry.get('title', 'No Title').strip()
                if not title:
                    continue
                
                # Retrieve link and generate extractive summary
                link = entry.get('link', '').strip()
                # Use sumy to generate a brief summary from the article URL
                summary = fetcher.summarize_url(link)
                if not summary:
                    # Fallback to RSS description if summarization fails
                    summary = entry.get('summary', entry.get('description', '')).strip()
                # Truncate summary to ~200 characters if longer
                if len(summary) > 200:
                    summary = summary[:197] + "..."
                    
                # Store unique headlines, catching IntegrityError to ignore duplicates
                try:
                    cursor.execute(
                        "INSERT INTO seen_articles (title, link, summary) VALUES (?, ?, ?);", 
                        (title, link, summary)
                    )
                    new_titles.append(title)
                    new_count += 1
                except sqlite3.IntegrityError:
                    # Headline already exists in database
                    pass
            conn.commit()
            
        log_msg = f"Feed refresh complete. Added {new_count} new article(s)."
        fetcher.log_line(log_msg)
        
        return jsonify({
            "count": new_count,
            "articles": new_titles
        })
        
    except Exception as e:
        error_msg = f"Error during feed refresh: {e}"
        fetcher.log_line(error_msg)
        return jsonify({
            "error": error_msg
        }), 500

@app.route("/api/headlines")
def api_headlines():
    try:
        with fetcher.get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT title, fetched_at, link, summary 
                FROM seen_articles 
                ORDER BY fetched_at DESC, id DESC 
                LIMIT 10;
            """)
            rows = cursor.fetchall()
            headlines = [{
                "title": row["title"], 
                "fetched_at": row["fetched_at"],
                "link": row["link"],
                "summary": row["summary"]
            } for row in rows]
        return jsonify(headlines)
    except Exception as e:
        error_msg = f"Error retrieving headlines: {e}"
        fetcher.log_line(error_msg)
        return jsonify({
            "error": error_msg
        }), 500

if __name__ == "__main__":
    # Listen externally on all interfaces, port 5000
    app.run(host="0.0.0.0", port=5000)
