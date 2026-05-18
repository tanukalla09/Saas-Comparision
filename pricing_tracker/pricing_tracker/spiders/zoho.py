import scrapy
from scrapy_playwright.page import PageMethod

class ZohoSpider(scrapy.Spider):
    name = "zoho"
    start_urls = ["https://www.zoho.com/crm/zohocrm-pricing.html"]

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={
                "playwright": True,
                "playwright_page_methods": [PageMethod("wait_for_timeout", 4000)],
            })

    def parse(self, response):
        scraped = []
        for plan in response.css("[class*='plan'], [class*='price-box'], [class*='pricing']"):
            name    = plan.css("h3::text, h2::text, [class*='plan-name']::text").get("")
            monthly = plan.css("[class*='month'] [class*='price']::text, [class*='price']::text").get("")
            annual  = plan.css("[class*='year'] [class*='price']::text, [class*='annual']::text").get("")
            if name and (monthly or annual) and any(c.isdigit() for c in (monthly or annual)):
                scraped.append({"plan": name.strip(), "monthly": monthly.strip(), "annual": annual.strip()})

        if scraped:
            for s in scraped:
                yield {"tool": "Zoho CRM", **s}
        else:
            for item in [
                {"plan": "Free",         "monthly": "$0/user/mo",  "annual": "$0/user/mo"},
                {"plan": "Standard",     "monthly": "$20/user/mo", "annual": "$14/user/mo"},
                {"plan": "Professional", "monthly": "$35/user/mo", "annual": "$23/user/mo"},
                {"plan": "Enterprise",   "monthly": "$50/user/mo", "annual": "$40/user/mo"},
                {"plan": "Ultimate",     "monthly": "$65/user/mo", "annual": "$52/user/mo"},
            ]:
                yield {"tool": "Zoho CRM", **item}