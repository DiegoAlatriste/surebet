# -*- coding: utf-8 -*-

# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: http://doc.scrapy.org/en/latest/topics/item-pipeline.html

from json import JSONEncoder
from redis import StrictRedis
from scrapy.exceptions import DropItem
from bookmakeragent.settings import *


# Remove any OddsItem with all its odds values equals NA
class DebugPipeline(object):

    def process_item(self, item, spider):
        if FIELD_NAME_DETAILED_SCORES in item:
            print('%s;%s;%s;' % (item[FIELD_NAME_PLAYERS], item[FIELD_NAME_DETAILED_SCORES], item[FIELD_NAME_SCORES]))
        else:
            print('%s;%s;%s;%s' % (item[FIELD_NAME_IS_SUSPENDED], item[FIELD_NAME_PLAYERS], item[FIELD_NAME_SCORES], item[FIELD_NAME_ODDS]))
        return item

class NAOddsPipeline(object):

    def process_item(self, item, spider):
        suspended = item[FIELD_NAME_IS_SUSPENDED] if FIELD_NAME_IS_SUSPENDED in item else False
        if item.__class__.__name__ == 'OddsItem': #TODO Improve this!!
            na_values = 0
            for odds in item[FIELD_NAME_ODDS].values():
                if odds == NA_VALUE:
                    na_values += 1
            if (na_values == len(item[FIELD_NAME_ODDS].values())) and (not suspended):
                #print "\nDropItem:%s\n" % item
                raise DropItem("Empty %s item" % FIELD_NAME_ODDS)
        return item

class NAStartDatePipeline(object):

    def process_item(self, item, spider):
        if item[FIELD_NAME_MATCH_START_TIME] == NA_VALUE:
            raise DropItem("Empty %s item" % FIELD_NAME_MATCH_START_TIME)
        return item

class NAPlayersipeline(object):

    def process_item(self, item, spider):
        is_OK = True
        for player in item[FIELD_NAME_PLAYERS]:
            if player == NA_VALUE or len(player) == 0:
                is_OK = False
        if not is_OK:
            #print "\nDropItem:%s\n" % item
            raise DropItem("Empty %s item" % FIELD_NAME_PLAYERS)
        return item

class NAScoresPipeline(object):

    def process_item(self, item, spider):
        if item.__class__.__name__ == 'OddsItem':
            na_values = 0
            if item[FIELD_NAME_IS_LIVE]:
                for score in item[FIELD_NAME_SCORES]:
                    if score == NA_VALUE:
                        na_values += 1
                if na_values == len(item[FIELD_NAME_SCORES]):
                    #print "\nDropItem:%s\n" % item
                    # raise DropItem("Empty %s item" % FIELD_NAME_SCORES)
                    item[FIELD_NAME_SCORES] = [0, 0]
        return item

class RedisPipeline(object):

    def __init__(self):
        self.collector = REDIS_INSTANCE
        self.channel = None
        self.redis_db = StrictRedis(host=self.collector['ip'],
                                    port=self.collector['port'],
                                    db=self.collector['database'])

    def open_spider(self, spider):
        self.channel = AGENTS_CONFIG[spider.__class__.__name__]['channel']

    def process_item(self, item, spider):
        self.redis_db.publish(self.channel, str(JSONEncoder().encode(dict(item))))
        return item
