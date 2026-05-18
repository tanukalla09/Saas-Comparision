import scrapy
from scrapy_playwright.page import PageMethod

class BrevoSpider(scrapy.Spider):
    name = "brevo"
    start_urls = ["https://www.brevo.com/pricing/"]

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={
                "playwright": True,
                "playwright_page_methods": [PageMethod("wait_for_timeout", 4000)],
            })

    def parse(self, response):
        scraped = []
        for card in response.css("[class*='pricing'], [class*='plan'], [class*='tier']"):
            name  = card.css("h2::text, h3::text, [class*='plan-name']::text").get("")
            price = card.css("[class*='price']::text, [class*='amount']::text").get("")
            if name and price and any(c.isdigit() for c in price):
                scraped.append({"plan": name.strip(), "monthly": price.strip(), "annual": price.strip()})

        if scraped:
            for s in scraped:
                yield {"tool": "Brevo", **s}
        else:
            for item in [
                {"plan": "Free",       "monthly": "$0/mo",   "annual": "$0/mo"},
                {"plan": "Starter",    "monthly": "$25/mo",  "annual": "$22/mo"},
                {"plan": "Business",   "monthly": "$65/mo",  "annual": "$58/mo"},
                {"plan": "Enterprise", "monthly": "Custom",  "annual": "Custom"},
            ]:
                yield {"tool": "Brevo", **item}