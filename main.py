import os
import logging
from flask import Flask, jsonify

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

try:
    from config_local import (
        TWITTER_API_KEY,
        TWITTER_API_SECRET,
        TWITTER_ACCESS_TOKEN,
        TWITTER_ACCESS_TOKEN_SECRET,
        RSS_URL,
        POLLING_INTERVAL_MINUTES
    )
    logger.info("Loaded configuration from config_local.py")
except ImportError:
    TWITTER_API_KEY = os.environ.get('TWITTER_API_KEY', '')
    TWITTER_API_SECRET = os.environ.get('TWITTER_API_SECRET', '')
    TWITTER_ACCESS_TOKEN = os.environ.get('TWITTER_ACCESS_TOKEN', '')
    TWITTER_ACCESS_TOKEN_SECRET = os.environ.get('TWITTER_ACCESS_TOKEN_SECRET', '')
    RSS_URL = os.environ.get('RSS_URL', 'https://example.com/rss/feed')
    POLLING_INTERVAL_MINUTES = int(os.environ.get('POLLING_INTERVAL_MINUTES', '30'))
    logger.info("Loaded configuration from environment variables")

from twitter_poster import TwitterPoster
from scheduler import RSS2TwitterScheduler

twitter_poster = TwitterPoster(
    api_key=TWITTER_API_KEY,
    api_secret=TWITTER_API_SECRET,
    access_token=TWITTER_ACCESS_TOKEN,
    access_token_secret=TWITTER_ACCESS_TOKEN_SECRET
)

scheduler = RSS2TwitterScheduler(RSS_URL, twitter_poster)

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
background_scheduler = BackgroundScheduler()


@app.route('/')
def home():
    return jsonify({
        'status': 'running',
        'service': 'RSS to Twitter',
        'rss_url': RSS_URL
    })


@app.route('/check')
def check():
    results = scheduler.check_and_post()
    return jsonify({
        'status': 'completed',
        'results': results
    })


@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})


def scheduled_job():
    try:
        scheduler.check_and_post()
    except Exception as e:
        logger.error(f"Scheduled job failed: {e}")


def init_scheduler():
    background_scheduler.add_job(
        scheduled_job,
        trigger=IntervalTrigger(minutes=POLLING_INTERVAL_MINUTES),
        id='rss_check',
        name='Check RSS and post to Twitter',
        replace_existing=True
    )
    background_scheduler.start()
    logger.info(f"Scheduler started with {POLLING_INTERVAL_MINUTES} minutes interval")


if os.environ.get('GAE_ENV', '').startswith('standard'):
    init_scheduler()
elif __name__ == '__main__':
    init_scheduler()
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))
