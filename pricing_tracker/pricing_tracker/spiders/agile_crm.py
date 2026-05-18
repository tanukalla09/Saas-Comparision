import scrapy
from scrapy_playwright.page import PageMethod

class AgileCrmSpider(scrapy.Spider):
    name = "agile_crm"
    start_urls = ["https://www.agilecrm.com/pricing"]

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, meta={
                "playwright": True,
                "playwright_page_methods": [PageMethod("wait_for_timeout", 3000)],
            })

    def parse(self, response):
        for plan in response.css(".pricing-box, [class*='plan'], [class*='price-box']"):
            name = plan.css("h3::text, [class*='plan-name']::text, h2::text").get()
            price = plan.css(".price::text, [class*='price']::text, h4::text").get()
            if name and price and any(c.isdigit() for c in price):
                yield {"tool": "Agile CRM", "plan": name.strip(), "price": price.strip()}