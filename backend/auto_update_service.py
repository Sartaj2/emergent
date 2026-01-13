"""
Auto-update service for fetching current affairs daily using FREE sources
- RSS feeds from PIB (Press Information Bureau) - completely free
- Minimal AI token usage (3-5 news items per day)
- Scheduled to run once daily at 6:00 AM IST
"""

import feedparser
import asyncio
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient
from emergentintegrations.llm.chat import LlmChat, UserMessage
import os
import logging
from typing import List, Dict
import re

logger = logging.getLogger(__name__)

# Free RSS feed sources (no API key required!)
RSS_FEEDS = [
    {
        "url": "https://pib.gov.in/RssMain.aspx",
        "source": "PIB",
        "region": "india",
        "priority": "high"
    },
    {
        "url": "https://www.thehindu.com/news/national/feeder/default.rss",
        "source": "The Hindu",
        "region": "india",
        "priority": "medium"
    }
]

class CurrentAffairsAutoUpdate:
    def __init__(self, mongo_url: str, db_name: str, api_key: str):
        self.client = AsyncIOMotorClient(mongo_url)
        self.db = self.client[db_name]
        self.api_key = api_key
        
    async def fetch_rss_news(self, max_items: int = 10) -> List[Dict]:
        """Fetch latest news from FREE RSS feeds"""
        all_news = []
        
        for feed_config in RSS_FEEDS:
            try:
                logger.info(f"Fetching from {feed_config['source']}...")
                feed = feedparser.parse(feed_config['url'])
                
                for entry in feed.entries[:max_items]:
                    all_news.append({
                        'title': entry.get('title', ''),
                        'description': entry.get('summary', entry.get('description', '')),
                        'link': entry.get('link', ''),
                        'published': entry.get('published', ''),
                        'source': feed_config['source']
                    })
                    
            except Exception as e:
                logger.error(f"Error fetching from {feed_config['source']}: {str(e)}")
                
        return all_news[:10]  # Return top 10 news items
    
    async def ai_process_news(self, news_items: List[Dict]) -> List[Dict]:
        """
        Use AI to convert news into exam-oriented current affairs
        OPTIMIZED for minimal token usage - processes only 3 news items at once
        """
        if not news_items:
            return []
            
        # Process only top 3 news to minimize API costs
        news_items = news_items[:3]
        
        # Create efficient prompt
        news_text = "\n\n".join([
            f"News {i+1}:\nTitle: {item['title']}\nDescription: {item['description'][:300]}"
            for i, item in enumerate(news_items)
        ])
        
        prompt = f"""Convert these news items into exam-oriented current affairs for competitive exams (UPSC, RAS, State PSCs).

For EACH news item, provide ONLY in this JSON format (no extra text):
{{
  "title": "concise exam-friendly title (max 10 words)",
  "description": "2-3 sentence exam-focused summary highlighting key facts, figures, and exam relevance",
  "category": "one of: Polity, Economy, Environment, Science & Technology, International Relations, Sports, Culture",
  "importance": "one of: High, Medium, Low",
  "region": "India/Rajasthan/Maharashtra/Karnataka/Uttar Pradesh/Global"
}}

News Items:
{news_text}

Return array of JSON objects ONLY, no markdown, no explanation."""

        try:
            # Initialize AI chat with minimal configuration
            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"auto-update-{datetime.now().strftime('%Y%m%d')}",
                system_message="You are an expert at converting news into exam-oriented current affairs. Be concise and precise."
            ).with_model("openai", "gpt-5.2")
            
            # Send message
            response = await chat.send_message(UserMessage(text=prompt))
            
            # Parse JSON response
            import json
            # Extract JSON array from response
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                processed_items = json.loads(json_match.group())
                return processed_items
            else:
                logger.error("Failed to parse AI response")
                return []
                
        except Exception as e:
            logger.error(f"AI processing error: {str(e)}")
            return []
    
    async def save_current_affairs(self, processed_items: List[Dict]) -> int:
        """Save processed current affairs to database"""
        saved_count = 0
        
        for item in processed_items:
            try:
                # Get current date
                today = datetime.now(timezone.utc)
                
                # Map category to category_id
                category_map = {
                    "Polity": "polity",
                    "Economy": "economy",
                    "Environment": "environment",
                    "Science & Technology": "science_and_technology",
                    "International Relations": "international_relations",
                    "Sports": "sports",
                    "Culture": "culture"
                }
                
                # Map region to region_id
                region_map = {
                    "India": "india",
                    "Rajasthan": "rajasthan",
                    "Maharashtra": "maharashtra",
                    "Karnataka": "karnataka",
                    "Uttar Pradesh": "uttar_pradesh",
                    "Global": "global"
                }
                
                category_id = category_map.get(item['category'], 'polity')
                region_name = item['region']
                region_id = region_map.get(region_name, 'india')
                
                # Fetch category and region details
                category = await self.db.categories.find_one({"id": category_id}, {"_id": 0})
                region = await self.db.regions.find_one({"id": region_id}, {"_id": 0})
                
                if not category or not region:
                    logger.warning(f"Category or region not found: {category_id}, {region_id}")
                    continue
                
                # Generate unique ID
                affair_id = f"{today.year}_{today.month}_{item['title'].lower().replace(' ', '_')[:30]}_{datetime.now().timestamp()}"
                
                # Create document
                doc = {
                    "id": affair_id,
                    "title": item['title'],
                    "short_description": item['description'],
                    "date": today.strftime('%Y-%m-%d'),
                    "month": today.month,
                    "year": today.year,
                    "region_id": region_id,
                    "region_name": region['name'],
                    "region_type": region['type'],
                    "category_id": category_id,
                    "category_name": category['name'],
                    "importance": item['importance'],
                    "source": "Auto-updated",
                    "created_at": today.isoformat()
                }
                
                # Check if similar affair already exists (avoid duplicates)
                existing = await self.db.current_affairs.find_one({
                    "title": item['title'],
                    "date": today.strftime('%Y-%m-%d')
                }, {"_id": 0})
                
                if not existing:
                    await self.db.current_affairs.insert_one(doc)
                    saved_count += 1
                    logger.info(f"Saved: {item['title']}")
                else:
                    logger.info(f"Duplicate skipped: {item['title']}")
                    
            except Exception as e:
                logger.error(f"Error saving affair: {str(e)}")
                
        return saved_count
    
    async def run_daily_update(self) -> Dict:
        """Main function to run daily update"""
        logger.info("Starting daily current affairs update...")
        
        try:
            # Step 1: Fetch news from FREE RSS feeds
            news_items = await self.fetch_rss_news(max_items=10)
            logger.info(f"Fetched {len(news_items)} news items from RSS feeds")
            
            if not news_items:
                return {
                    "status": "error",
                    "message": "No news items fetched",
                    "items_processed": 0
                }
            
            # Step 2: Process with AI (only top 3 to minimize cost)
            processed_items = await self.ai_process_news(news_items[:3])
            logger.info(f"AI processed {len(processed_items)} items")
            
            if not processed_items:
                return {
                    "status": "error",
                    "message": "AI processing failed",
                    "items_processed": 0
                }
            
            # Step 3: Save to database
            saved_count = await self.save_current_affairs(processed_items)
            
            return {
                "status": "success",
                "message": f"Daily update completed: {saved_count} new current affairs added",
                "items_fetched": len(news_items),
                "items_processed": len(processed_items),
                "items_saved": saved_count,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"Daily update failed: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "items_processed": 0
            }
    
    async def close(self):
        """Close database connection"""
        self.client.close()


# Scheduler setup
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

class AutoUpdateScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.update_service = None
        
    async def initialize(self, mongo_url: str, db_name: str, api_key: str):
        """Initialize the update service"""
        self.update_service = CurrentAffairsAutoUpdate(mongo_url, db_name, api_key)
        
    def start(self):
        """Start the scheduler - runs daily at 6:00 AM IST"""
        if self.update_service:
            # Schedule daily update at 6:00 AM IST (00:30 UTC)
            self.scheduler.add_job(
                self.update_service.run_daily_update,
                CronTrigger(hour=0, minute=30),  # 6:00 AM IST = 00:30 UTC
                id='daily_current_affairs_update',
                name='Daily Current Affairs Update',
                replace_existing=True
            )
            
            self.scheduler.start()
            logger.info("Auto-update scheduler started - will run daily at 6:00 AM IST")
        else:
            logger.error("Update service not initialized")
    
    def stop(self):
        """Stop the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Auto-update scheduler stopped")
    
    async def run_now(self):
        """Manually trigger update immediately"""
        if self.update_service:
            return await self.update_service.run_daily_update()
        return {"status": "error", "message": "Service not initialized"}
