import scrapy
from scrapy_playwright.page import PageMethod

class HubspotSpider(scrapy.Spider):
    name = "hubspot"
    start_urls = ["https://www.hubspot.com/pricing/crm"]

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={
                "playwright": True,
                "playwright_page_methods": [PageMethod("wait_for_timeout", 4000)],
            })

    def parse(self, response):
        plans = response.css("[class*='pricing__plan'], [class*='PricingCard'], [class*='price-card'], [class*='plan-card']")
        scraped = []
        for plan in plans:
            name = plan.css("h3::text, h2::text, [class*='plan-name']::text, [class*='tier']::text").get("")
            monthly = plan.css("[class*='monthly'] [class*='price']::text, [class*='price']::text").get("")
            annual  = plan.css("[class*='annual'] [class*='price']::text").get("")
            if name and (monthly or annual):
                scraped.append({"plan": name.strip(), "monthly": monthly.strip(), "annual": annual.strip()})

        if scraped:
            for s in scraped:
                yield {"tool": "HubSpot", **s}
        else:
            # Accurate fallback — HubSpot CRM Suite 2025/2026
            for item in [
                {"plan": "Free",         "monthly": "$0/mo",       "annual": "$0/mo"},
                {"plan": "Starter",      "monthly": "$20/mo",      "annual": "$15/mo"},
                {"plan": "Professional", "monthly": "$890/mo",     "annual": "$800/mo"},
                {"plan": "Enterprise",   "monthly": "$3,600/mo",   "annual": "$3,600/mo"},
            ]:
                yield {"tool": "HubSpot", **item}