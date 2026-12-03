
import json
import os
import urllib.request
import urllib.error
from datetime import datetime, timezone

SUBREDDITS = [
    "funny",
    "Unexpected",
    "AnimalsBeingBros",
    "ContagiousLaughter"
]

FILE_NAME = "candidates.json"


def load_candidates():
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            return json.load(file)
    return []


def save_candidates(data):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def send_telegram(message):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        print("Telegram secrets not configured.")
        return

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps({
        "chat_id": chat_id,
        "text": message
    }).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"}
    )

    try:
        urllib.request.urlopen(request, timeout=20)
    except Exception as error:
        print("Telegram error:", error)


def collect():
    candidates = load_candidates()
    existing_ids = {item["id"] for item in candidates}
    new_items = []

    for subreddit in SUBREDDITS:
        url = (
            f"https://www.reddit.com/r/{subreddit}/new.json"
            "?limit=25"
        )

        request = urllib.request.Request(
            url,
            headers={"User-Agent": "MemeCollector/1.0"}
        )

        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                data = json.loads(response.read().decode("utf-8"))

            posts = data.get("data", {}).get("children", [])

            for post in posts:
                p = post.get("data", {})

                if not p.get("is_video"):
                    continue

                post_id = p.get("id")

                if not post_id or post_id in existing_ids:
                    continue

                item = {
                    "id": post_id,
                    "subreddit": subreddit,
                    "title": p.get("title", ""),
                    "post_url": "https://www.reddit.com" + p.get("permalink", ""),
                    "video_url": p.get("url", ""),
                    "created_at": datetime.now(timezone.utc).isoformat(),
                    "status": "found"
                }

                new_items.append(item)
                existing_ids.add(post_id)

        except Exception as error:
            print(f"Error collecting r/{subreddit}: {error}")

    if new_items:
        candidates.extend(new_items)
        candidates = candidates[-500:]
        save_candidates(candidates)

        send_telegram(
            f"🎬 Meme Collector found {len(new_items)} new video posts!"
        )

    print(f"Found {len(new_items)} new candidates.")


if __name__ == "__main__":
    collect()
  
