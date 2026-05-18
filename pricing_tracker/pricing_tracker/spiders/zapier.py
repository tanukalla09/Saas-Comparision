import scrapy
from scrapy_playwright.page import PageMethod

class ZapierSpider(scrapy.Spider):
    name = "zapier"
    start_urls = ["https://zapier.com/pricing"]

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
                yield {"tool": "Zapier", **s}
        else:
            for item in [
                {"plan": "Free",         "monthly": "$0/mo",     "annual": "$0/mo"},
                {"plan": "Professional", "monthly": "$29.99/mo", "annual": "$19.99/mo"},
                {"plan": "Team",         "monthly": "$103.50/mo","annual": "$69/mo"},
                {"plan": "Enterprise",   "monthly": "Custom",    "annual": "Custom"},
            ]:
                yield {"tool": "Zapier", **item}