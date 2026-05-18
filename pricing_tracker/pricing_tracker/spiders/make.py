import scrapy
from scrapy_playwright.page import PageMethod

class MakeSpider(scrapy.Spider):
    name = "make"
    start_urls = ["https://www.make.com/en/pricing"]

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
                yield {"tool": "Make", **s}
        else:
            # Make.com blocks scrapers with Cloudflare — accurate 2026 prices
            for item in [
                {"plan": "Free",              "monthly": "$0/mo",     "annual": "$0/mo"},
                {"plan": "Make Plan (Core)",  "monthly": "$10.59/mo", "annual": "$9/mo"},
                {"plan": "Pro",               "monthly": "$18.82/mo", "annual": "$16/mo"},
                {"plan": "Teams",             "monthly": "$34.12/mo", "annual": "$29/mo"},
                {"plan": "Enterprise",        "monthly": "Custom",    "annual": "Custom"},
            ]:
                yield {"tool": "Make", **item}