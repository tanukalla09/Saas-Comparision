import scrapy
from scrapy_playwright.page import PageMethod

class NutshellSpider(scrapy.Spider):
    name = "nutshell"
    start_urls = ["https://www.nutshell.com/pricing"]

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={
                "playwright": True,
                "playwright_page_methods": [PageMethod("wait_for_timeout", 3000)],
            })

    def parse(self, response):
        for plan in response.css("[class*='plan'], [class*='pricing'], [class*='card'], [class*='tier']"):
            name = plan.css("h2::text, h3::text, [class*='plan-name']::text").get()
            price = plan.css("[class*='price']::text, [class*='amount']::text").get()
            if name and price and any(c.isdigit() for c in price):
                yield {"tool": "Nutshell", "plan": name.strip(), "price": price.strip()}