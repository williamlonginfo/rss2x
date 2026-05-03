import logging
from datetime import datetime
from typing import List, Dict
from rss_fetcher import RSSFetcher
from twitter_poster import TwitterPoster

logger = logging.getLogger(__name__)


class RSS2TwitterScheduler:
    def __init__(self, rss_url: str, twitter_poster: TwitterPoster):
        self.rss_fetcher = RSSFetcher(rss_url)
        self.twitter_poster = twitter_poster
        self.last_check = None

    def process_new_entries(self) -> Dict[str, int]:
        results = {
            'total': 0,
            'success': 0,
            'failed': 0,
            'skipped': 0
        }

        try:
            new_entries = self.rss_fetcher.fetch_new_entries()
            results['total'] = len(new_entries)

            for entry in new_entries:
                tweet_id = self.twitter_poster.post_entry(
                    title=entry['title'],
                    link=entry['link'],
                    summary=entry['summary'],
                    image_url=entry.get('image_url')
                )

                if tweet_id:
                    results['success'] += 1
                    logger.info(f"Successfully posted: {entry['title']}")
                else:
                    results['failed'] += 1
                    logger.warning(f"Failed to post: {entry['title']}")

        except Exception as e:
            logger.error(f"Error processing entries: {e}")
            results['skipped'] = results['total']

        self.last_check = datetime.now()
        return results

    def check_and_post(self) -> Dict[str, int]:
        logger.info(f"Starting scheduled check at {datetime.now()}")
        return self.process_new_entries()
