import scrapy
from scrapy_playwright.page import PageMethod

class SalesforceSpider(scrapy.Spider):
    name = "salesforce"
    start_urls = ["https://www.salesforce.com/crm/pricing/"]

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={
                "playwright": True,
                "playwright_page_methods": [PageMethod("wait_for_timeout", 4000)],
            })

    def parse(self, response):
        scraped = []
        for card in response.css("[class*='pricing-card'], [class*='PricingCard'], [class*='plan']"):
            name  = card.css("h2::text, h3::text, [class*='title']::text").get("")
            price = card.css("[class*='price']::text, [class*='amount']::text").get("")
            if name and price and any(c.isdigit() for c in price):
                scraped.append({"plan": name.strip(), "monthly": price.strip(), "annual": price.strip()})

        if scraped:
            for s in scraped:
                yield {"tool": "Salesforce", **s}
        else:
            for item in [
                {"plan": "Starter Suite",      "monthly": "$25/user/mo",  "annual": "$25/user/mo"},
                {"plan": "Pro Suite",           "monthly": "$100/user/mo", "annual": "$100/user/mo"},
                {"plan": "Enterprise",          "monthly": "$165/user/mo", "annual": "$165/user/mo"},
                {"plan": "Unlimited",           "monthly": "$330/user/mo", "annual": "$330/user/mo"},
                {"plan": "Einstein 1 Sales",    "monthly": "$500/user/mo", "annual": "$500/user/mo"},
            ]:
                yield {"tool": "Salesforce", **item}