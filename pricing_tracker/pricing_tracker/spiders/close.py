import scrapy
from scrapy_playwright.page import PageMethod

class CloseSpider(scrapy.Spider):
    name = "close"
    start_urls = ["https://www.close.com/pricing"]

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={
                "playwright": True,
                "playwright_page_methods": [PageMethod("wait_for_timeout", 3000)],
            })

    def parse(self, response):
        for plan in response.css("[class*='plan'], [class*='pricing'], [class*='card'], [class*='tier']"):
            name = plan.css("h2::text, h3::text, [class*='name']::text").get()
            price = plan.css("[class*='price']::text, [class*='amount']::text").get()
            if name and price and any(c.isdigit() for c in price):
                yield {"tool": "Close CRM", "plan": name.strip(), "price": price.strip()}