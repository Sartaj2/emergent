"""
Auto-update service for fetching current affairs daily using FREE sources
"""

import feedparser
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient
import logging
from typing import List, Dict
import re

logger = logging.getLogger(__name__)

RSS_FEEDS = [
    {"url": "https://pib.gov.in/RssMain.aspx", "source": "PIB"},
    {"url": "https://www.thehindu.com/news/national/feeder/default.rss", "source": "The Hindu"}
]

class CurrentAffairsAutoUpdate:
    def __init__(self, mongo_url: str, db_name: str):
        self.client = AsyncIOMotorClient(mongo_url)
        self.db = self.client[db_name]
        
    async def fetch_rss_news(self, max_items: int = 10) -> List[Dict]:
        all_news = []
        for feed_config in RSS_FEEDS:
            try:
                feed = feedparser.parse(feed_config['url'])
                for entry in feed.entries[:max_items]:
                    all_news.append({
                        'title': entry.get('title', ''),
                        'description': entry.get('summary', entry.get('description', '')),
                        'source': feed_config['source']
                    })
            except Exception as e:
                logger.error(f"Error fetching from {feed_config['source']}: {str(e)}")
        return all_news[:10]
    
    def categorize_news(self, title: str, description: str) -> Dict:
        text = (title + " " + description).lower()
        if any(w in text for w in ['parliament', 'bill', 'constitution', 'election', 'government']):
            category, category_id = "Polity", "polity"
        elif any(w in text for w in ['economy', 'gdp', 'rbi', 'budget', 'tax']):
            category, category_id = "Economy", "economy"
        elif any(w in text for w in ['environment', 'climate', 'forest', 'pollution']):
            category, category_id = "Environment", "environment"
        elif any(w in text for w in ['science', 'isro', 'technology', 'space']):
            category, category_id = "Science & Technology", "science_and_technology"
        elif any(w in text for w in ['summit', 'bilateral', 'treaty', 'un', 'foreign']):
            category, category_id = "International Relations", "international_relations"
        elif any(w in text for w in ['cricket', 'sports', 'olympics']):
            category, category_id = "Sports", "sports"
        else:
            category, category_id = "Culture", "culture"
        
        if any(w in text for w in ['major', 'significant', 'historic', 'first']):
            importance = "High"
        elif any(w in text for w in ['important', 'key']):
            importance = "Medium"
        else:
            importance = "Low"
        return {"category": category, "category_id": category_id, "importance": importance}
    
    async def save_current_affairs(self, news_items: List[Dict]) -> int:
        saved_count = 0
        for item in news_items:
            try:
                today = datetime.now(timezone.utc)
                categorization = self.categorize_news(item['title'], item['description'])
                description = re.sub(r'<[^>]+>', '', item['description'])[:500]
                affair_id = f"{today.year}_{today.month}_{item['title'].lower().replace(' ', '_')[:30]}_{int(datetime.now().timestamp())}"
                doc = {
                    "id": affair_id,
                    "title": item['title'][:200],
                    "short_description": description,
                    "date": today.strftime('%Y-%m-%d'),
                    "month": today.month,
                    "year": today.year,
                    "region_id": "india",
                    "region_name": "India",
                    "region_type": "country",
                    "category_id": categorization['category_id'],
                    "category_name": categorization['category'],
                    "importance": categorization['importance'],
                    "source": item['source'],
                    "created_at": today.isoformat()
                }
                existing = await self.db.current_affairs.find_one({"title": item['title'][:200]}, {"_id": 0})
                if not existing:
                    await self.db.current_affairs.insert_one(doc)
                    saved_count += 1
            except Exception as e:
                logger.error(f"Error saving affair: {str(e)}")
        return saved_count
    
    async def run_daily_update(self) -> Dict:
        try:
            news_items = await self.fetch_rss_news(max_items=10)
            if not news_items:
                return {"status": "error", "message": "No news items fetched", "items_processed": 0}
            saved_count = await self.save_current_affairs(news_items)
            return {"status": "success", "message": f"{saved_count} new affairs added", "items_saved": saved_count}
        except Exception as e:
            return {"status": "error", "message": str(e), "items_processed": 0}

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

class AutoUpdateScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.update_service = None
        
    async def initialize(self, mongo_url: str, db_name: str, api_key: str = None):
        self.update_service = CurrentAffairsAutoUpdate(mongo_url, db_name)
        
    def start(self):
        if self.update_service:
            self.scheduler.add_job(
                self.update_service.run_daily_update,
                CronTrigger(hour=0, minute=30),
                id='daily_current_affairs_update',
                replace_existing=True
            )
            self.scheduler.start()
    
    def stop(self):
        if self.scheduler.running:
            self.scheduler.shutdown()
    
    async def run_now(self):
        if self.update_service:
            return await self.update_service.run_daily_update()
        return {"status": "error", "message": "Service not initialized"}
