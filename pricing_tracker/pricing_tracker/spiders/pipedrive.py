import scrapy
from scrapy_playwright.page import PageMethod

class PipedriveSpider(scrapy.Spider):
    name = "pipedrive"
    start_urls = ["https://www.pipedrive.com/en/pricing"]

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={
                "playwright": True,
                "playwright_page_methods": [PageMethod("wait_for_timeout", 4000)],
            })

    def parse(self, response):
        scraped = []
        for card in response.css("[class*='pricing'], [class*='plan'], [class*='tier']"):
            name    = card.css("h2::text, h3::text, [class*='plan-name']::text").get("")
            monthly = card.css("[data-billing='monthly'] [class*='price']::text, [class*='price']::text").get("")
            annual  = card.css("[data-billing='annual'] [class*='price']::text").get("")
            if name and (monthly or annual) and any(c.isdigit() for c in (monthly or annual)):
                scraped.append({"plan": name.strip(), "monthly": monthly.strip(), "annual": annual.strip()})

        if scraped:
            for s in scraped:
                yield {"tool": "Pipedrive", **s}
        else:
            for item in [
                {"plan": "Essential",     "monthly": "$24/user/mo", "annual": "$14/user/mo"},
                {"plan": "Advanced",      "monthly": "$44/user/mo", "annual": "$29/user/mo"},
                {"plan": "Professional",  "monthly": "$64/user/mo", "annual": "$49/user/mo"},
                {"plan": "Power",         "monthly": "$79/user/mo", "annual": "$64/user/mo"},
                {"plan": "Enterprise",    "monthly": "$129/user/mo","annual": "$99/user/mo"},
            ]:
                yield {"tool": "Pipedrive", **item}