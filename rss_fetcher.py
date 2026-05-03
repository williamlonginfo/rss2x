import feedparser
import re
from datetime import datetime
from typing import List, Dict, Optional


class RSSFetcher:
    def __init__(self, rss_url: str):
        self.rss_url = rss_url
        self.last_fetched_ids = set()

    def extract_image_from_entry(self, entry) -> Optional[str]:
        if hasattr(entry, 'media_content') and entry.media_content:
            for media in entry.media_content:
                if media.get('type', '').startswith('image/'):
                    return media.get('url')
                if 'url' in media and any(ext in media['url'].lower() for ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']):
                    return media['url']

        if hasattr(entry, 'enclosures') and entry.enclosures:
            for enclosure in entry.enclosures:
                if enclosure.get('type', '').startswith('image/'):
                    return enclosure.get('url')

        content = getattr(entry, 'summary', '') or getattr(entry, 'content', [''])[0]
        if content:
            img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', content)
            if img_match:
                return img_match.group(1)

        return None

    def fetch_new_entries(self) -> List[Dict]:
        feed = feedparser.parse(self.rss_url)

        new_entries = []
        for entry in feed.entries:
            entry_id = getattr(entry, 'id', None) or getattr(entry, 'link', '')
            if entry_id and entry_id not in self.last_fetched_ids:
                title = getattr(entry, 'title', 'No Title')
                link = getattr(entry, 'link', '')
                published = getattr(entry, 'published', '')
                summary = getattr(entry, 'summary', '') or getattr(entry, 'content', [''])[0]
                summary = re.sub(r'<[^>]+>', '', summary)[:200]

                image_url = self.extract_image_from_entry(entry)

                new_entries.append({
                    'id': entry_id,
                    'title': title,
                    'link': link,
                    'published': published,
                    'summary': summary,
                    'image_url': image_url
                })

        for entry in feed.entries[:len(new_entries)]:
            entry_id = getattr(entry, 'id', None) or getattr(entry, 'link', '')
            if entry_id:
                self.last_fetched_ids.add(entry_id)

        if len(self.last_fetched_ids) > 1000:
            self.last_fetched_ids = set(list(self.last_fetched_ids)[-500:])

        return new_entries

    def get_latest_entries(self, max_entries: int = 10) -> List[Dict]:
        feed = feedparser.parse(self.rss_url)
        entries = []

        for entry in feed.entries[:max_entries]:
            title = getattr(entry, 'title', 'No Title')
            link = getattr(entry, 'link', '')
            summary = getattr(entry, 'summary', '') or getattr(entry, 'content', [''])[0]
            summary = re.sub(r'<[^>]+>', '', summary)[:200]
            image_url = self.extract_image_from_entry(entry)

            entries.append({
                'title': title,
                'link': link,
                'summary': summary,
                'image_url': image_url
            })

        return entries
