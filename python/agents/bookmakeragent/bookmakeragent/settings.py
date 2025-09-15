# -*- coding: utf-8 -*-

# Scrapy settings for bookmakeragent project
#
# For simplicity, this file contains only the most important settings by
# default. All the other settings are documented here:
#
#     http://doc.scrapy.org/en/latest/topics/settings.html
#
from scrapy import log


BOT_NAME = 'bookmakeragent'

SPIDER_MODULES = ['bookmakeragent.spiders']
WEBAGENT_MODULES = ['bookmakeragent.webagents']
NEWSPIDER_MODULE = 'bookmakeragent.spiders'

COOKIES_ENABLED = False
DOWNLOAD_TIMEOUT = 5 # In seconds
RETRY_ENABLED = True # False in DEBUG
RETRY_TIMES = 2
LOG_LEVEL = log.INFO

ITEM_PIPELINES = {'oddsextractor.pipelines.NAOddsPipeline': 100,
                  'oddsextractor.pipelines.NAScoresPipeline': 200,
                  'oddsextractor.pipelines.NAPlayersipeline': 300,
                  'oddsextractor.pipelines.NAStartDatePipeline': 400,
                  #'oddsextractor.pipelines.DebugPipeline': 500}
                  'oddsextractor.pipelines.RedisPipeline': 1000}

MONGODB_INSTANCE = 'mongodb://192.168.56.40:27017'
REDIS_INSTANCE = {'ip':'192.168.56.30', 'port':6379, 'database':0}
LIVE_COLLECTOR_CHANNEL = 'live-odds'
TRADER_CHANNEL = 'Trader'

NA_VALUE = 'NA'
DRAW_KEY = 'Draw'
INTERMISSION_KEY = 'Intermission'
TIMESTAMP_FORMAT = '%Y/%m/%d %H:%M:%S'
EVENT_DATETIME_FORMAT = '%Y/%m/%d %H:%M'
EVENT_DATE_FORMAT = '%Y/%m/%d'
COMPETITION_CONFIG_FILE = 'competitions.yaml'
FOOTBALL_KEY = 'Football'
BASKETBALL_KEY = 'Basketball'
TENNIS_KEY = 'Tennis'
HANDBALL_KEY = 'Handball'
FIELD_NAME_TIMESTAMP = 'timestamp'
FIELD_NAME_SPORT = 'sport'
FIELD_NAME_BOOKMAKER = 'bookmaker'
FIELD_NAME_MATCH_START_TIME = 'event_start_time'
FIELD_NAME_MATCH_CURRENT_MINUTE = 'event_current_minute'
FIELD_NAME_MATCH_CURRENT_PART = 'event_current_part'
FIELD_NAME_IS_LIVE= 'live'
FIELD_NAME_IS_SUSPENDED= 'suspended'
FIELD_NAME_COMPETITION = 'competition'
FIELD_NAME_PLAYERS = 'players'
FIELD_NAME_RAW_PLAYER_NAMES = 'raw_names'
FIELD_NAME_SCORES = 'scores'
FIELD_NAME_DETAILED_SCORES = 'detailed_scores'
FIELD_NAME_ODDS = 'odds'
TX_FIELD_NAME_STATUS = 'status'
TX_FIELD_NAME_PLAYERS = 'players'
TX_FIELD_NAME_HOLDER = 'holder'
TX_FIELD_NAME_ODDS = 'odds'
TX_FIELD_NAME_AMOUNT = 'stake'
TX_FIELD_NAME_PROFIT = 'profit'
TX_FIELD_NAME_DATE = 'date'
BET_STATUS_PENDING = 'pending'
BET_STATUS_FINISHED = 'finished'
BET_STATUS_CANCELLED = 'canceled'
KEEP_ALIVE_PERIOD = 12*60 # in seconds
DRAW_HOLDER = "Draw"
ACTION_START = "start"
ACTION_IDLE = "idle"
ACTION_PREPARE = "prepare"
ACTION_BET = "bet"
ACTION_CANCEL = "cancel"
ACTION_QUIT = "quit"
ACTION_GET_BALANCE = "get-balance"
ACTION_GET_TRANSACTION_LIST = "get-transaction-list"
ACTION_REFRESH = "refresh"
ACTION_CHECK = "check"
ACTION_RESET = "reset"
ACTION_SELECT_SPORT = "select-sport"
ALLOWED_ACTIONS = [ACTION_PREPARE,
                   ACTION_BET,
                   ACTION_CANCEL,
                   ACTION_QUIT,
                   ACTION_GET_BALANCE,
                   ACTION_REFRESH,
                   ACTION_CHECK,
                   ACTION_GET_TRANSACTION_LIST,
                   ACTION_RESET,
                   ACTION_SELECT_SPORT]
STAKE_AMOUNT = 10

AGENTS_CONFIG = {'William Hill': {'classes': {'webagent': 'WilliamHillAgent', 'spider': 'WilliamHillSpider'},
                                  'sports': {'Football': u'Fútbol', 'Tennis': 'Tenis'},
                                  'url': 'http://sports.williamhill.es/bet_esp/es/betlive/all',
                                  'scraping_period': 1,
                                  'username': '<YOUR_USERNAME>',
                                  'password': '<YOUR_PASSWORD>',
                                  'channel': LIVE_COLLECTOR_CHANNEL},
                 'bet365': {'classes': {'webagent': 'Bet365Agent', 'spider': 'Bet365Spider'},
                            'sports': {'Football': u'Fútbol', 'Tennis': u'Tenis'},
                            'url': 'https://mobile.bet365.es/',
                            'scraping_period': 1,
                            'username': '<YOUR_USERNAME>',
                            'password': '<YOUR_PASSWORD>',
                            'channel': LIVE_COLLECTOR_CHANNEL},
                 'Sportium': {'classes': {'webagent': 'SportiumAgent', 'spider': 'SportiumSpider'},
                              'sports': {'Football': 'FOOT', 'Tennis': 'TENN'},
                              'url': 'http://sports.sportium.es/es/',
                              'scraping_period': 2,
                              'username': '<YOUR_USERNAME>',
                              'password': '<YOUR_PASSWORD>',
                              'channel': LIVE_COLLECTOR_CHANNEL},
                 'Interwetten': {'classes': {'webagent': 'InterwettenAgent', 'spider': 'InterwettenSpider'},
                                 'sports': {'Football': u'Fútbol', 'Tennis': 'Tenis'},
                                 'url': 'https://www.interwetten.es/es/apuestas-deportivas/en-directo',
                                 'scraping_period': 1,
                                 'username': '<YOUR_USERNAME>',
                                 'password': '<YOUR_PASSWORD>',
                                 'channel': LIVE_COLLECTOR_CHANNEL}}


# Crawl responsibly by identifying yourself (and your website) on the user-agent
USER_AGENT = "Mozilla/5.0 (Windows NT 6.2; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/27.0.1453.93 Safari/537.36"
