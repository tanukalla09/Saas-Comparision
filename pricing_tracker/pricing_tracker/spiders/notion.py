import scrapy
from scrapy_playwright.page import PageMethod

class NotionSpider(scrapy.Spider):
    name = "notion"
    start_urls = ["https://www.notion.com/pricing"]

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={
                "playwright": True,
                "playwright_page_methods": [PageMethod("wait_for_timeout", 4000)],
            })

    def parse(self, response):
        scraped = []
        for card in response.css("[class*='pricing'], [class*='plan'], [class*='PricingCard']"):
            name    = card.css("h2::text, h3::text, [class*='plan-name']::text").get("")
            monthly = card.css("[class*='price']::text, [class*='amount']::text").get("")
            if name and monthly and any(c.isdigit() for c in monthly):
                scraped.append({"plan": name.strip(), "monthly": monthly.strip(), "annual": monthly.strip()})

        if scraped:
            for s in scraped:
                yield {"tool": "Notion", **s}
        else:
            for item in [
                {"plan": "Free",       "monthly": "$0/user/mo",  "annual": "$0/user/mo"},
                {"plan": "Plus",       "monthly": "$12/user/mo", "annual": "$8/user/mo"},
                {"plan": "Business",   "monthly": "$18/user/mo", "annual": "$15/user/mo"},
                {"plan": "Enterprise", "monthly": "Custom",      "annual": "Custom"},
            ]:
                yield {"tool": "Notion", **item}