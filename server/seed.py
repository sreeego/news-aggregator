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
    {
        "title": "Browser Engines Agree on Shared Local-First Sync Standard",
        "description": "Major browser vendors published a draft specification making offline document syncing faster and simpler for web apps.",
        "snippet": "The standard defines conflict-free merge hooks and background quota rules so PWAs behave consistently across devices.",
        "fullText": (
            "Major browser vendors published a draft specification making offline document syncing faster and simpler for web apps. "
            "The standard defines conflict-free merge hooks and background quota rules so PWAs behave consistently across devices. "
            "Developers testing the preview noted smaller bundle sizes because custom retry queues are no longer needed. "
            "Public comment on the first working draft remains open through next spring."
        ),
        "url": "https://example.com/news/local-first-sync-standard",
        "imageUrl": "https://picsum.photos/seed/browser/800/450",
        "source": "Web Standards Journal",
        "provider": "seed",
        "categories": ["tech"],
        "hours_ago": 25,
    },
    {
        "title": "Solar Microgrids Lower Backup Costs for Rural Clinics",
        "description": "Health ministries reported a forty percent drop in generator fuel spending after pairing rooftop panels with smart inverters.",
        "snippet": "Vaccine refrigerators maintained steady temperatures through multi-day monsoon outages in pilot districts.",
        "fullText": (
            "Health ministries reported a forty percent drop in generator fuel spending after pairing rooftop panels with smart inverters. "
            "Vaccine refrigerators maintained steady temperatures through multi-day monsoon outages in pilot districts. "
            "Remote telemetry alerts technicians before battery banks dip below safe reserve thresholds. "
            "Funding partners plan to expand the program to two hundred additional clinics next fiscal year."
        ),
        "url": "https://example.com/news/solar-microgrids-clinics",
        "imageUrl": "https://picsum.photos/seed/solar/800/450",
        "source": "Global Development Wire",
        "provider": "seed",
        "categories": ["global", "tech"],
        "hours_ago": 28,
    },
    {
        "title": "Quarterly Retail Earnings Beat Expectations on Store Pickups",
        "description": "Several mid-size chains posted stronger margins as curbside orders reduced last-mile delivery expenses.",
        "snippet": "Executives said loyalty app users placed repeat orders twice as often as one-time web shoppers.",
        "fullText": (
            "Several mid-size chains posted stronger margins as curbside orders reduced last-mile delivery expenses. "
            "Executives said loyalty app users placed repeat orders twice as often as one-time web shoppers. "
            "Inventory turnover improved in home goods and seasonal apparel categories across suburban markets. "
            "Wall Street analysts raised full-year operating cash flow estimates following the earnings calls."
        ),
        "url": "https://example.com/news/retail-earnings-pickups",
        "imageUrl": "https://picsum.photos/seed/retail/800/450",
        "source": "Market Ledger",
        "provider": "seed",
        "categories": ["finance"],
        "hours_ago": 31,
    },
    {
        "title": "High-Speed Night Trains Add New Cross-Border Sleeper Routes",
        "description": "Rail operators unveiled redesigned private cabins aimed at business travelers skipping short-haul evening flights.",
        "snippet": "Advance ticket bookings for the summer schedule jumped thirty-five percent in the first week.",
        "fullText": (
            "Rail operators unveiled redesigned private cabins aimed at business travelers skipping short-haul evening flights. "
            "Advance ticket bookings for the summer schedule jumped thirty-five percent in the first week. "
            "Each carriage features sound-dampened compartments, reliable satellite Wi-Fi, and dedicated bicycle racks. "
            "Transport planners hope the timetable encourages lower-carbon weekend travel between neighboring capitals."
        ),
        "url": "https://example.com/news/night-trains-sleeper-routes",
        "imageUrl": "https://picsum.photos/seed/trains/800/450",
        "source": "Continental Herald",
        "provider": "seed",
        "categories": ["global"],
        "hours_ago": 34,
    },
    {
        "title": "Women's Cricket Franchise Expands to Eight City Teams",
        "description": "League organizers confirmed two new expansion clubs ahead of next season's player draft and broadcast auction.",
        "snippet": "Rising stadium attendance and youth academy sign-ups fueled the decision to widen the competition.",
        "fullText": (
            "League organizers confirmed two new expansion clubs ahead of next season's player draft and broadcast auction. "
            "Rising stadium attendance and youth academy sign-ups fueled the decision to widen the competition. "
            "Both new franchises will operate dedicated regional training centers for under-19 prospects. "
            "Captains praised the expanded calendar for giving emerging bowlers more high-pressure match experience."
        ),
        "url": "https://example.com/news/womens-cricket-expansion",
        "imageUrl": "https://picsum.photos/seed/cricket/800/450",
        "source": "Boundary Line",
        "provider": "seed",
        "categories": ["sports"],
        "hours_ago": 37,
    },
    {
        "title": "Startup Unveils Rust-Based Database Tooling for Small Teams",
        "description": "A zero-config migration CLI promises faster schema checks inside continuous integration pipelines.",
        "snippet": "Early adopters said dry-run rollback previews caught breaking column renames before deployment.",
        "fullText": (
            "A zero-config migration CLI promises faster schema checks inside continuous integration pipelines. "
            "Early adopters said dry-run rollback previews caught breaking column renames before deployment. "
            "The single static binary runs across Linux, macOS, and Windows without requiring a runtime environment. "
            "Maintainers announced enterprise audit logging features will follow later in the roadmap."
        ),
        "url": "https://example.com/news/rust-database-tooling",
        "imageUrl": "https://picsum.photos/seed/rustdb/800/450",
        "source": "DevOps Digest",
        "provider": "seed",
        "categories": ["tech"],
        "hours_ago": 40,
    },
    {
        "title": "Commodity Funds Rebalance Toward Copper and Grid Metals",
        "description": "Portfolio managers cited steady demand from substation upgrades and data center power expansions.",
        "snippet": "Mining firms emphasized disciplined capital spending after volatile price swings over the previous cycle.",
        "fullText": (
            "Portfolio managers cited steady demand from substation upgrades and data center power expansions. "
            "Mining firms emphasized disciplined capital spending after volatile price swings over the previous cycle. "
            "Long-term supply contracts with cable manufacturers have helped stabilize regional smelter utilization. "
            "Market strategists noted that recycling rates are gradually filling a larger share of secondary supply."
        ),
        "url": "https://example.com/news/copper-grid-metals-funds",
        "imageUrl": "https://picsum.photos/seed/copper/800/450",
        "source": "Capital Review",
        "provider": "seed",
        "categories": ["finance"],
        "hours_ago": 43,
    },
    {
        "title": "Maritime Agencies Agree on Digital Port Clearance Protocol",
        "description": "Unified electronic manifests aim to shave hours off customs inspections at busy container terminals.",
        "snippet": "Twenty-two port authorities signed onto the pilot phase linking cargo insurers and shipping brokers.",
        "fullText": (
            "Unified electronic manifests aim to shave hours off customs inspections at busy container terminals. "
            "Twenty-two port authorities signed onto the pilot phase linking cargo insurers and shipping brokers. "
            "Automated validation flags missing hazard declarations before vessels leave their prior berth. "
            "Trade groups estimate paperless handoffs could save mid-sized exporters thousands of dollars per shipment."
        ),
        "url": "https://example.com/news/digital-port-clearance",
        "imageUrl": "https://picsum.photos/seed/ports/800/450",
        "source": "Global Trade Post",
        "provider": "seed",
        "categories": ["global", "finance"],
        "hours_ago": 46,
    },
    {
        "title": "Marathon Training Groups Adopt Real-Time Pacing Wearables",
        "description": "Recreational runners are swapping rigid spreadsheets for adaptive alerts tuned to wind and elevation.",
        "snippet": "Local coaches say fewer athletes hit the late-race wall when pacing adjusts gradually on rolling hills.",
        "fullText": (
            "Recreational runners are swapping rigid spreadsheets for adaptive alerts tuned to wind and elevation. "
            "Local coaches say fewer athletes hit the late-race wall when pacing adjusts gradually on rolling hills. "
            "Battery improvements now let GPS watches sample heart rate continuously through five-hour finishes. "
            "Club organizers reported record completion rates at this month's autumn city marathon."
        ),
        "url": "https://example.com/news/marathon-pacing-wearables",
        "imageUrl": "https://picsum.photos/seed/marathon/800/450",
        "source": "Endurance Weekly",
        "provider": "seed",
        "categories": ["sports", "tech"],
        "hours_ago": 49,
    },
    {
        "title": "City Libraries Launch Shared Audio Archive of Local History",
        "description": "Neighborhood volunteers digitized hundreds of oral-history cassettes spanning six decades of civic life.",
        "snippet": "Listeners can search transcripts by street name, festival, or decade directly from the public web portal.",
        "fullText": (
            "Neighborhood volunteers digitized hundreds of oral-history cassettes spanning six decades of civic life. "
            "Listeners can search transcripts by street name, festival, or decade directly from the public web portal. "
            "Elementary schools plan to incorporate selected clips into regional social studies units next term. "
            "Archivists credited donated audio equipment for accelerating the restoration timetable by nearly a year."
        ),
        "url": "https://example.com/news/library-audio-archive",
        "imageUrl": "https://picsum.photos/seed/library/800/450",
        "source": "Civic Note",
        "provider": "seed",
        "categories": ["global"],
        "hours_ago": 52,
    },
    {
        "title": "Regional Basketball Finals Go to Game Seven After Buzzer-Beater",
        "description": "A contested corner three-pointer capped a seventeen-point fourth-quarter comeback before a sold-out crowd.",
        "snippet": "Defense tightened in the final four minutes, forcing three consecutive shot-clock violations.",
        "fullText": (
            "A contested corner three-pointer capped a seventeen-point fourth-quarter comeback before a sold-out crowd. "
            "Defense tightened in the final four minutes, forcing three consecutive shot-clock violations. "
            "The winning guard finished with twenty-nine points and eight assists across forty-one minutes of play. "
            "Both rosters now get two days of recovery before tipping off Friday's decisive series finale."
        ),
        "url": "https://example.com/news/basketball-finals-game-seven",
        "imageUrl": "https://picsum.photos/seed/hoops/800/450",
        "source": "Court Report",
        "provider": "seed",
        "categories": ["sports"],
        "hours_ago": 55,
    },
    {
        "title": "Small Businesses Shift Short-Term Cash Into Treasury Ladders",
        "description": "Automated sweeping tools have made staggered short-duration bills accessible beyond large corporate treasuries.",
        "snippet": "Founders cite predictable liquidity as a buffer against uneven seasonal invoice cycles.",
        "fullText": (
            "Automated sweeping tools have made staggered short-duration bills accessible beyond large corporate treasuries. "
            "Founders cite predictable liquidity as a buffer against uneven seasonal invoice cycles. "
            "Accounting platforms now sync accrued yields directly into monthly cash-flow statements. "
            "Financial advisors still remind owners to keep operating payroll funds inside immediately accessible accounts."
        ),
        "url": "https://example.com/news/small-business-treasury-ladders",
        "imageUrl": "https://picsum.photos/seed/treasury/800/450",
        "source": "Enterprise Finance",
        "provider": "seed",
        "categories": ["finance"],
        "hours_ago": 58,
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
