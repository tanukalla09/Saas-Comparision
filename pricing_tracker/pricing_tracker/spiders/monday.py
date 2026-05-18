import scrapy
from scrapy_playwright.page import PageMethod

class MondaySpider(scrapy.Spider):
    name = "monday"
    start_urls = ["https://monday.com/pricing"]

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={
                "playwright": True,
                "playwright_page_methods": [PageMethod("wait_for_timeout", 4000)],
            })

    def parse(self, response):
        for plan in response.css("[class*='plan'], [class*='tier'], [class*='PricingPlan'], [class*='pricing']"):
            name = plan.css("h2::text, h3::text, [class*='title']::text, [class*='name']::text").get()
            price = plan.css("[class*='price']::text, [class*='amount']::text").get()
            if name and price and any(c.isdigit() for c in price):
                yield {"tool": "Monday CRM", "plan": name.strip(), "price": price.strip()}