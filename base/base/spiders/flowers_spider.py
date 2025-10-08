import re
import scrapy
from base.items import FlowerItem


class FlowersSpider(scrapy.Spider):
    name = "flowers"
    start_urls = ["https://www.fleurop.de/alle-blumenstraeusse?p=1&order=revenue"]

    def parse(self, response):
        flowers_links = response.xpath('//a[contains(@class, "product-image-link")]/@href')
        if not flowers_links:
            return
        yield from response.follow_all(flowers_links, self.parse_flower)

        current_page = int(response.url.split("p=")[1].split("&")[0])
        next_page = current_page + 1
        next_url = f"https://www.fleurop.de/alle-blumenstraeusse?p={next_page}&order=revenue"
        yield scrapy.Request(next_url, callback=self.parse)

    def parse_flower(self, response):
        item = FlowerItem()
        item['url'] = response.url
        item['name'] = response.xpath('//div[contains(@class, "product-heading")]/h1/text()').get()
        item['dates'] = response.xpath('//div[@class="deliveryPeriod"]/text()').re_first(r"\s*Verfügbar\s*(.*)")
        variants = response.xpath('//div[@class="option-label"]/text()').re(r"(\b[A-Z]{1,2}\b)")
        if not variants:
            price = response.xpath('//p[@class="product-detail-price"]/text()').re_first(r'([\d,]+\s*€)')
            item['variants_price'] = price.replace('\xa0', ' ')
        else:
            prices = response.xpath('//div[@class="option-price"]/text()').re(r'([\d,]+\s*€)')
            prices = [p.replace('\xa0', ' ') for p in prices]
            item['variants_price'] = dict(zip(variants, prices))
        item['description'] = response.xpath('//div[contains(@class, "description-content")]/text()').re_first(r"\s*(.*)")
        item['description'] += " ".join(" ".join(response.xpath('//div[contains(@class, "description-content")]/p//text()').getall()).split())
        item['composition'] = response.xpath('//div[@class="blossom-name"]/text()').re(r"([A-Za-zÄÖÜäöüß]+)")
        item['colors'] = response.xpath('//div[@class="color-name"]/text()').re(r"([A-Za-zÄÖÜäöüß]+)")
        info = response.xpath('string(//div[contains(@class, "pdp-delivery-content")])').get()
        item['info'] = re.sub(r'\s+', ' ', info).strip()
        item['images_urls'] = response.xpath('//main//img/@src').getall()
        return item