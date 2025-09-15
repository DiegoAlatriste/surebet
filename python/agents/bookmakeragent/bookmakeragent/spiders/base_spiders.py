# coding=utf-8
from json import JSONEncoder
from redis import StrictRedis, ConnectionError
from scrapy.http import HtmlResponse
from bookmakeragent.log import get_logger_instance
from bookmakeragent.settings import DRAW_KEY, AGENTS_CONFIG, REDIS_INSTANCE
from bookmakeragent.teams import TeamNormalizer
from bookmakeragent.pipelines import NAOddsPipeline, NAPlayersipeline, NAScoresPipeline, DebugPipeline


class DummyObject(object):
    def __init__(self, name):
        self.name = name


class SeleniumLiveSpider():

    def __init__(self,  *args, **kwargs):
        self.name = kwargs["bookmaker"]
        self.sport = kwargs["sport"]
        self.allowed_sports = AGENTS_CONFIG[self.name]['sports']
        self.channel = AGENTS_CONFIG[self.name]['channel']
        self.team_normalizer = TeamNormalizer()
        self.odds_checker = NAOddsPipeline()
        self.players_checker = NAPlayersipeline()
        self.scores_checker = NAScoresPipeline()
        self.debug_checker = DebugPipeline()
        self.number_of_requests = 0
        self.redis_db = StrictRedis(host=REDIS_INSTANCE['ip'],
                                    port=REDIS_INSTANCE['port'],
                                    db=REDIS_INSTANCE['database'])
        self.logger = get_logger_instance("spider.%s" % self.name.replace(' ', '').lower(), self.name)

    def scrape(self, html, current_url):
        response = HtmlResponse(current_url, body=html, encoding='utf-8')

        self.number_of_requests += 1
        scraped = 0
        dropped = 0
        for odds in self.parse(response):
            try:
                self.odds_checker.process_item(odds, None)
                self.players_checker.process_item(odds, None)
                self.scores_checker.process_item(odds, None)
                #self.debug_checker.process_item(odds, DummyObject(self.name))
                self.redis_db.publish(self.channel, str(JSONEncoder().encode(dict(odds))))
                scraped += 1
            except ConnectionError, conn:
                self.logger.warning("Redis might be down. Check VM status first")
                self.logger.warning(str(conn))
            except Exception,e:
                #print("\tDrop message %s" % odds)
                dropped += 1
                #print(str(e))
                pass

        self.logger.info("Invocation #: %d - Items scraped: %d - Items dropped: %d" % (self.number_of_requests, scraped, dropped))

    def build_odds(self, players, odds, sport):
        if len(odds) == 3:
            return {players[0]: odds[0], players[1]: odds[2], DRAW_KEY: odds[1]}
        else:
            return {players[0]: odds[0], players[1]: odds[1]}