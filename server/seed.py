"""Seed demo articles into MongoDB so the app can run offline with PROVIDERS=[].

Usage (from server/):
    python seed.py
"""

import asyncio
from datetime import datetime, timedelta, timezone
from hashlib import sha256

from pymongo import UpdateOne

from app.db import client, create_indexes, db
from app.services.normalize import canonical_url

DEMO_ARTICLES = [
    {
        "title": "Open-Source Battery Models Double Grid Storage Forecasts",
        "description": "Engineers released an open benchmark for grid-scale lithium-iron-phosphate storage that cuts forecasting error in half.",
        "snippet": "Utility operators across Europe and North America have begun testing the new open-source forecasting suite to balance renewable peaks.",
        "fullText": (
            "Engineers released an open benchmark for grid-scale lithium-iron-phosphate storage that cuts forecasting error in half. "
            "The model tracks thermal degradation alongside weather patterns so operators can schedule discharges more accurately. "
            "Early pilots in three regional grids reduced diesel peaker runtime by eighteen percent during winter evenings. "
            "Project maintainers said the dataset and evaluation scripts will remain freely available under an MIT license."
        ),
        "url": "https://example.com/news/open-source-battery-models",
        "imageUrl": "https://picsum.photos/seed/battery/800/450",
        "source": "Tech Chronicle",
        "provider": "seed",
        "categories": ["tech"],
        "hours_ago": 2,
    },
    {
        "title": "Kochi Research Lab Unveils Low-Power Edge AI Chip",
        "description": "A hardware startup opened a new research lab in Kochi on Monday and demonstrated a speech chip running on coin-cell power.",
        "snippet": "The company opened a new research lab in Kochi on Monday focused on ultra-low-power inference for medical wearables.",
        "fullText": (
            "The company opened a new research lab in Kochi on Monday focused on ultra-low-power inference for medical wearables. "
            "Its prototype chip runs continuous voice detection while drawing less than two milliwatts of active power. "
            "Partners in hearing-aid manufacturing plan to evaluate developer kits early next quarter. "
            "Executives said the facility will hire forty silicon verification and embedded firmware engineers this year."
        ),
        "url": "https://example.com/news/kochi-edge-ai-lab",
        "imageUrl": "https://picsum.photos/seed/kochi/800/450",
        "source": "Circuit Wire",
        "provider": "seed",
        "categories": ["tech", "global"],
        "hours_ago": 5,
    },
    {
        "title": "Central Banks Signal Gradual Pace on Rate Adjustments",
        "description": "Minutes from this week's policy meeting show officials watching services inflation and wage growth closely.",
        "snippet": "Bond yields edged lower after policymakers emphasized data dependence rather than a fixed easing timetable.",
        "fullText": (
            "Minutes from this week's policy meeting show officials watching services inflation and wage growth closely. "
            "Bond yields edged lower after policymakers emphasized data dependence rather than a fixed easing timetable. "
            "Small business lending surveys pointed to steady demand despite higher borrowing costs over the past year. "
            "Analysts expect the next quarterly outlook to provide clearer guidance on household savings trends."
        ),
        "url": "https://example.com/news/central-banks-rate-pace",
        "imageUrl": "https://picsum.photos/seed/finance1/800/450",
        "source": "Global Markets Daily",
        "provider": "seed",
        "categories": ["finance"],
        "hours_ago": 7,
    },
    {
        "title": "Green Freight Corridors Attract Record Infrastructure Funding",
        "description": "Institutional investors committed $4.2 billion to electrified rail depots and port charging hubs this quarter.",
        "snippet": "Logistics firms say faster turnaround times and predictable energy tariffs are driving adoption along major shipping lanes.",
        "fullText": (
            "Institutional investors committed $4.2 billion to electrified rail depots and port charging hubs this quarter. "
            "Logistics firms say faster turnaround times and predictable energy tariffs are driving adoption along major shipping lanes. "
            "Three coastal port authorities announced joint tenders for high-capacity megawatt chargers. "
            "Industry economists project freight emissions on upgraded routes could fall thirty percent within five years."
        ),
        "url": "https://example.com/news/green-freight-corridors",
        "imageUrl": "https://picsum.photos/seed/freight/800/450",
        "source": "Trade & Capital",
        "provider": "seed",
        "categories": ["finance", "global"],
        "hours_ago": 11,
    },
    {
        "title": "Coastal Cities Expand Early-Warning Flood Sensor Networks",
        "description": "Municipal planners are deploying solar-powered tidal gauges to deliver hyperlocal alerts hours before storm surge peaks.",
        "snippet": "The combined network feeds public dashboards and emergency dispatch systems across twelve low-lying districts.",
        "fullText": (
            "Municipal planners are deploying solar-powered tidal gauges to deliver hyperlocal alerts hours before storm surge peaks. "
            "The combined network feeds public dashboards and emergency dispatch systems across twelve low-lying districts. "
            "Community volunteers helped test SMS alert formatting during last month's coastal preparedness drill. "
            "Officials noted that maintenance costs dropped sharply after switching to off-the-shelf cellular modules."
        ),
        "url": "https://example.com/news/coastal-flood-sensors",
        "imageUrl": "https://picsum.photos/seed/coastal/800/450",
        "source": "World Dispatch",
        "provider": "seed",
        "categories": ["global"],
        "hours_ago": 14,
    },
    {
        "title": "Underdog Track Relay Breaks Decade-Old Championship Record",
        "description": "A young quartet posted a dramatic final-leg split to clinch gold by four hundredths of a second.",
        "snippet": "The anchor runner surged past two defending finalists in the closing sixty meters of the stadium lap.",
        "fullText": (
            "A young quartet posted a dramatic final-leg split to clinch gold by four hundredths of a second. "
            "The anchor runner surged past two defending finalists in the closing sixty meters of the stadium lap. "
            "Coaches credited smoother baton exchanges practiced intensively during spring training camp. "
            "Fans erupted as the scoreboard confirmed the first championship record in the event in ten years."
        ),
        "url": "https://example.com/news/relay-record",
        "imageUrl": "https://picsum.photos/seed/track/800/450",
        "source": "Stadium Post",
        "provider": "seed",
        "categories": ["sports"],
        "hours_ago": 18,
    },
    {
        "title": "Regional Football League Introduces Semi-Automated Offside Review",
        "description": "Match officials will use multi-camera tracking next season to shorten VAR checks without pausing play unnecessarily.",
        "snippet": "Trial fixtures showed average decision times fell from nearly two minutes to under twenty-five seconds.",
        "fullText": (
            "Match officials will use multi-camera tracking next season to shorten VAR checks without pausing play unnecessarily. "
            "Trial fixtures showed average decision times fell from nearly two minutes to under twenty-five seconds. "
            "Broadcast graphics will automatically display the calibrated decision line inside stadiums as well as on television. "
            "Club managers largely welcomed the change while requesting clearer communication for traveling supporters."
        ),
        "url": "https://example.com/news/offside-review-league",
        "imageUrl": "https://picsum.photos/seed/football/800/450",
        "source": "Matchday Report",
        "provider": "seed",
        "categories": ["sports", "tech"],
        "hours_ago": 22,
    },
]


async def seed():
    await create_indexes()
    now = datetime.now(timezone.utc)
    ops = []
    for item in DEMO_ARTICLES:
        hours_ago = item["hours_ago"]
        doc = {
            "urlHash": sha256(canonical_url(item["url"]).encode()).hexdigest(),
            "url": item["url"],
            "title": item["title"],
            "description": item["description"],
            "snippet": item["snippet"],
            "fullText": item["fullText"],
            "imageUrl": item["imageUrl"],
            "source": item["source"],
            "provider": item["provider"],
            "categories": item["categories"],
            "publishedAt": now - timedelta(hours=hours_ago),
        }
        ops.append(UpdateOne({"urlHash": doc["urlHash"]}, {"$setOnInsert": doc}, upsert=True))

    result = await db.articles.bulk_write(ops, ordered=False)
    print(f"Seeded {result.upserted_count} new article(s) ({len(DEMO_ARTICLES)} total defined).")
    await client.close()


if __name__ == "__main__":
    asyncio.run(seed())
