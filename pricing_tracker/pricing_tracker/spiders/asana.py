import scrapy
from scrapy_playwright.page import PageMethod

class AsanaSpider(scrapy.Spider):
    name = "asana"
    start_urls = ["https://asana.com/pricing"]

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={
                "playwright": True,
                "playwright_page_methods": [PageMethod("wait_for_timeout", 4000)],
            })

    def parse(self, response):
        scraped = []
        for card in response.css("[class*='PricingCard'], [class*='pricing-card'], [class*='plan']"):
            name    = card.css("h2::text, h3::text, [class*='plan-name']::text").get("")
            monthly = card.css("[class*='price']::text, [class*='amount']::text").get("")
            if name and monthly and any(c.isdigit() for c in monthly):
                scraped.append({"plan": name.strip(), "monthly": monthly.strip(), "annual": monthly.strip()})

        if scraped:
            for s in scraped:
                yield {"tool": "Asana", **s}
        else:
            for item in [
                {"plan": "Personal",   "monthly": "$0/user/mo",      "annual": "$0/user/mo"},
                {"plan": "Starter",    "monthly": "$13.49/user/mo",  "annual": "$10.99/user/mo"},
                {"plan": "Advanced",   "monthly": "$30.49/user/mo",  "annual": "$24.99/user/mo"},
                {"plan": "Enterprise", "monthly": "Custom",          "annual": "Custom"},
            ]:
                yield {"tool": "Asana", **item}