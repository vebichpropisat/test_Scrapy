# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy
from scrapy import Field


class FlowerItem(scrapy.Item):
    url = Field()
    name = Field()
    dates = Field()
    variants_price = Field()
    description = Field()
    composition = Field()
    colors = Field()
    info = Field()
    images_urls = Field()
