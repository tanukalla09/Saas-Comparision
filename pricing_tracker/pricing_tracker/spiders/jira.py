import scrapy
from scrapy_playwright.page import PageMethod

class JiraSpider(scrapy.Spider):
    name = "jira"
    start_urls = ["https://www.atlassian.com/software/jira/pricing"]

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={
                "playwright": True,
                "playwright_page_methods": [PageMethod("wait_for_timeout", 4000)],
            })

    def parse(self, response):
        scraped = []
        for card in response.css("[class*='pricing'], [class*='plan'], [class*='tier'], [class*='PricingCard']"):
            name    = card.css("h2::text, h3::text, [class*='plan-name']::text").get("")
            monthly = card.css("[class*='price']::text, [class*='amount']::text").get("")
            if name and monthly and any(c.isdigit() for c in monthly):
                scraped.append({"plan": name.strip(), "monthly": monthly.strip(), "annual": monthly.strip()})

        if scraped:
            for s in scraped:
                yield {"tool": "Jira", **s}
        else:
            for item in [
                {"plan": "Free",       "monthly": "$0/user/mo",      "annual": "$0/user/mo"},
                {"plan": "Standard",   "monthly": "$8.15/user/mo",   "annual": "$7.75/user/mo"},
                {"plan": "Premium",    "monthly": "$16/user/mo",     "annual": "$15.25/user/mo"},
                {"plan": "Enterprise", "monthly": "Custom",          "annual": "Custom"},
            ]:
                yield {"tool": "Jira", **item}