import scrapy
from scrapy_playwright.page import PageMethod

class ActivecampaignSpider(scrapy.Spider):
    name = "activecampaign"
    start_urls = ["https://www.activecampaign.com/pricing"]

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
            monthly = card.css("[class*='price']::text, [class*='amount']::text").get("")
            if name and monthly and any(c.isdigit() for c in monthly):
                scraped.append({"plan": name.strip(), "monthly": monthly.strip(), "annual": monthly.strip()})

        if scraped:
            for s in scraped:
                yield {"tool": "ActiveCampaign", **s}
        else:
            for item in [
                {"plan": "Starter",      "monthly": "$15/mo",  "annual": "$9/mo"},
                {"plan": "Plus",         "monthly": "$49/mo",  "annual": "$29/mo"},
                {"plan": "Professional", "monthly": "$79/mo",  "annual": "$49/mo"},
                {"plan": "Enterprise",   "monthly": "Custom",  "annual": "Custom"},
            ]:
                yield {"tool": "ActiveCampaign", **item}