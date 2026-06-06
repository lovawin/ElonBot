#!/usr/bin/env python3
import os, time, hashlib, logging, requests
from bs4 import BeautifulSoup

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
TELEGRAM_CHAT_ID   = os.getenv("TELEGRAM_CHAT_ID",   "YOUR_CHAT_ID_HERE")

NITTER_INSTANCES = [
    "https://nitter.net",
    "https://nitter.privacydev.net",
    "https://nitter.poast.org",
    "https://nitter.1d4.us",
]

TARGET_USER   = "elonmusk"
POLL_INTERVAL = 60

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
}

seen_ids: set[str] = set()
first_run = True


def post_id(tweet_text, timestamp):
    raw = f"{tweet_text[:120]}|{timestamp}"
    return hashlib.sha1(raw.encode()).hexdigest()


def fetch_tweets(instance):
    url = f"{instance}/{TARGET_USER}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
    except Exception as e:
        log.warning(f"Nitter instance {instance} failed: {e}")
        return []

    soup = BeautifulSoup(r.text, "html.parser")
    tweets = []

    for item in soup.select(".timeline-item"):
        if item.select_one(".pinned"):
            continue
        content_el = item.select_one(".tweet-content")
        time_el    = item.select_one(".tweet-date a")
        tweet_link = item.select_one(".tweet-link")
        if not content_el:
            continue
        text      = content_el.get_text(separator=" ", strip=True)
        timestamp = time_el["title"] if time_el and time_el.has_attr("title") else ""
        href      = tweet_link["href"] if tweet_link and tweet_link.has_attr("href") else ""
        link      = f"https://x.com{href}" if href.startswith("/") else href
        tweets.append({"text": text, "timestamp": timestamp, "link": link})

    return tweets


def send_telegram(text, link, timestamp):
    msg = (
        f"🚨 *Elon just posted*\n\n"
        f"{text}\n\n"
        f"🕐 {timestamp}\n"
        f"[View on X]({link})"
    )
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id":    TELEGRAM_CHAT_ID,
        "text":       msg,
        "parse_mode": "Markdown",
        "disable_web_page_preview": False,
    }
    try:
        r = requests.post(url, json=payload, timeout=10)
        r.raise_for_status()
        log.info("Alert sent to Telegram ✓")
    except Exception as e:
        log.error(f"Telegram send failed: {e}")


def check_once():
    global first_run
    tweets = []
    for instance in NITTER_INSTANCES:
        tweets = fetch_tweets(instance)
        if tweets:
            log.info(f"Fetched {len(tweets)} tweets via {instance}")
            break

    if not tweets:
        log.warning("All Nitter instances failed this round.")
        return

    new_count = 0
    for t in tweets:
        tid = post_id(t["text"], t["timestamp"])
        if tid not in seen_ids:
            seen_ids.add(tid)
            if not first_run:
                send_telegram(t["text"], t["link"], t["timestamp"])
                new_count += 1

    if first_run:
        log.info(f"Seeded {len(seen_ids)} existing tweets — watching for new ones.")
        first_run = False
    elif new_count:
        log.info(f"{new_count} new tweet(s) detected and sent.")
    else:
        log.info("No new tweets.")


def main():
    log.info(f"Bot started — monitoring @{TARGET_USER} every {POLL_INTERVAL}s")
    if TELEGRAM_BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        log.error("Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID before running!")
        return
    while True:
        try:
            check_once()
        except Exception as e:
            log.error(f"Unexpected error: {e}")
        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    main()
