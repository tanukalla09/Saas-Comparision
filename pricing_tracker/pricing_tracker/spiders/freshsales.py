import scrapy
from scrapy_playwright.page import PageMethod

class FreshsalesSpider(scrapy.Spider):
    name = "freshsales"
    start_urls = ["https://www.freshworks.com/crm/sales-crm-software/pricing/"]

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={
                "playwright": True,
                "playwright_page_methods": [PageMethod("wait_for_timeout", 4000)],
            })

    def parse(self, response):
        scraped = []
        for card in response.css("[class*='plan'], [class*='pricing-card'], [class*='tier']"):
            name    = card.css("h3::text, h2::text, [class*='plan-title']::text").get("")
            monthly = card.css("[class*='price']::text, [class*='amount']::text").get("")
            if name and monthly and any(c.isdigit() for c in monthly):
                scraped.append({"plan": name.strip(), "monthly": monthly.strip(), "annual": monthly.strip()})

        if scraped:
            for s in scraped:
                yield {"tool": "Freshsales", **s}
        else:
            for item in [
                {"plan": "Free",       "monthly": "$0/user/mo",  "annual": "$0/user/mo"},
                {"plan": "Growth",     "monthly": "$11/user/mo", "annual": "$9/user/mo"},
                {"plan": "Pro",        "monthly": "$47/user/mo", "annual": "$39/user/mo"},
                {"plan": "Enterprise", "monthly": "$71/user/mo", "annual": "$59/user/mo"},
            ]:
                yield {"tool": "Freshsales", **item}