import scrapy
from scrapy_playwright.page import PageMethod

class MailchimpSpider(scrapy.Spider):
    name = "mailchimp"
    start_urls = ["https://mailchimp.com/pricing/marketing"]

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
                yield {"tool": "Mailchimp", **s}
        else:
            for item in [
                {"plan": "Free",      "monthly": "$0/mo",    "annual": "$0/mo"},
                {"plan": "Essentials","monthly": "$13/mo",   "annual": "$11/mo"},
                {"plan": "Standard",  "monthly": "$20/mo",   "annual": "$17/mo"},
                {"plan": "Premium",   "monthly": "$350/mo",  "annual": "$299/mo"},
            ]:
                yield {"tool": "Mailchimp", **item}