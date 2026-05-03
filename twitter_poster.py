import tweepy
import logging
from typing import Optional
from io import BytesIO
import requests

logger = logging.getLogger(__name__)


class TwitterPoster:
    def __init__(self, api_key: str, api_secret: str, access_token: str, access_token_secret: str):
        self.client = tweepy.Client(
            consumer_key=api_key,
            consumer_secret=api_secret,
            access_token=access_token,
            access_token_secret=access_token_secret
        )

        auth = tweepy.OAuth1UserHandler(api_key, api_secret, access_token, access_token_secret)
        self.api = tweepy.API(auth)

    def download_image(self, image_url: str) -> Optional[BytesIO]:
        try:
            response = requests.get(image_url, timeout=10)
            if response.status_code == 200:
                return BytesIO(response.content)
            return None
        except Exception as e:
            logger.error(f"Failed to download image from {image_url}: {e}")
            return None

    def post_with_image(self, text: str, image_url: str) -> Optional[str]:
        try:
            image_data = self.download_image(image_url)
            if not image_data:
                return self.post_text(text)

            media = self.api.media_upload("image.jpg", file=image_data)
            media_id = media.media_id

            result = self.client.create_tweet(text=text, media_ids=[media_id])
            if result and 'data' in result:
                tweet_id = result['data']['id']
                logger.info(f"Posted tweet with image: {tweet_id}")
                return tweet_id

            return None
        except Exception as e:
            logger.error(f"Failed to post tweet with image: {e}")
            return self.post_text(text)

    def post_text(self, text: str) -> Optional[str]:
        try:
            result = self.client.create_tweet(text=text)
            if result and 'data' in result:
                tweet_id = result['data']['id']
                logger.info(f"Posted tweet: {tweet_id}")
                return tweet_id
            return None
        except Exception as e:
            logger.error(f"Failed to post tweet: {e}")
            return None

    def post_entry(self, title: str, link: str, summary: str, image_url: Optional[str] = None) -> Optional[str]:
        tweet_text = f"{title}\n\n{link}"
        if len(tweet_text) > 280:
            tweet_text = tweet_text[:277] + "..."

        if image_url:
            return self.post_with_image(tweet_text, image_url)
        else:
            return self.post_text(tweet_text)
