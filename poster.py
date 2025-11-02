#!/usr/bin/python3
import feedparser
from masto import MastodonBot
import os

instance_url = "https://mastodon.social/"
client_secret_path = 'client.secret.gpg'
user_secret_path = 'user.secret.gpg'
posted_file = 'list.txt'

bot = MastodonBot(instance_url, client_secret_path, user_secret_path)

def read_posted_list():
    if os.path.exists(posted_file):
        with open(posted_file, 'r') as file:
            return [line.strip() for line in file.readlines()]
    return []

def write_to_posted_list(title, published, link):
    with open(posted_file, 'a') as file:
        file.write(f"{title} {published} {link}\n")

def fetch_and_post_rss(feed_url):
    feed = feedparser.parse(feed_url)
    posted_list = read_posted_list()

    # sort by published, change
    sorted_entries = sorted(feed.entries, key=lambda x: x.published)

    if sorted_entries:
        for entry in sorted_entries:
            title = entry.title
            link = entry.link
            published = entry.published

            if any(f"{title} {published} {link}" == posted for posted in posted_list):
                print(f"Skipping post: {title} (already posted)")
            else:
                message = f"{title} {link}"
                print(f"Posting to Mastodon: {message}")
                try:
                    bot.post_to_mastodon(message)
                    write_to_posted_list(title, published, link)
                except Exception as e:
                    print(f"Failed to post '{title}': {e}")
    else:
        print("No entries found in the feed.")

if __name__ == "__main__":
    feed_path = "./index.atom"
    feed_path = os.path.expanduser(feed_path)
    if os.path.exists(feed_path) and os.path.isfile(feed_path):
        print(f"Using feed from: {feed_path}")
        fetch_and_post_rss(feed_path)
    else:
        print("Invalid path. Please make sure the file exists and try again.")
