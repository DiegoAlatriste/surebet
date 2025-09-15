# -*- coding: utf-8 -*-

# Define here the models for your scraped items
#
# See documentation in:
# http://doc.scrapy.org/en/latest/topics/items.html
import scrapy


class OddsItem(scrapy.Item):
    # Timestamp data extraction: YYYY-mm-DD HH:MM
    timestamp = scrapy.Field()
    # Sport name: Football, Basketball, Tennis, Handball
    sport = scrapy.Field()
    # Bookmaker company name: bet365, William Hill, Sportium, Interwetten
    bookmaker = scrapy.Field()
    # Competition name: Text extracted from the bookmaker web page or NA otherwise
    competition = scrapy.Field()
    # Event start datetime: YYYY-mm-DD HH:MM if available or NA otherwise
    event_start_time = scrapy.Field()
    # Event current minute
    event_current_minute = scrapy.Field()
    # Event current part: 2 stands for second half, 3 stands for third set
    event_current_part = scrapy.Field()
    # Boolean: true (game in play) or false (game to play)
    live = scrapy.Field()
    # Boolean: true (game odds are suspended) or false (otherwise)
    suspended = scrapy.Field()
    # Player names not normalized but without special characters and in upper case letters
    players = scrapy.Field()
    # Player names as appear in the bookmaker web page
    raw_names = scrapy.Field()
    # Player scores in the same order that in players array
    scores = scrapy.Field()
    # Player detailed scores in tennis case. Otherwise NA
    detailed_scores = scrapy.Field()
    # Map for odds offered by the bookmaker: <player name>: <odds for player name's win>
    # Use 'Draw' as player name for football matches
    odds = scrapy.Field()
