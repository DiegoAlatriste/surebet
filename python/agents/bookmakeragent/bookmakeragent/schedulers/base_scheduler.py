import re
import datetime
from selenium import webdriver
from scrapy import Spider
from bookmakeragent.settings import *


class BookmakerScheduler():

    def __init__(self, **kwargs):
        self.driver = webdriver.Firefox()
        self.driver.implicitly_wait(10)
        self.driver.maximize_window()
        self.available_days = []
        self.spider = None

    def start(self):
        self.driver.get(self.spider.start_urls)
        self.init()

    def init(self):
        pass

    def scrape_scheduled_events(self):
        pass

    def shutdown(self):
        self.driver.close()


class BaseSchedulerSpider(Spider):

    def __init__(self, **kwargs):
        super(BaseSchedulerSpider, self).__init__(**kwargs)
        self.allowed_domains = [self.name]
        self.selected_sport = None
        self.sports_allowed = dict((value, key) for (key, value) in AGENTS_CONFIG[self.name]['sports'].iteritems())

    def extract_time_range(self, content):
        pattern = re.compile(ur'(\d+):(\d+)', re.UNICODE)
        matching = re.search(pattern, content)
        if matching is not None:
            hour = int(matching.group(1))
            minute = int(matching.group(2))/30
            lower_bound = hour * 2 + minute
            upper_bound = hour * 2 + minute + 5 if self.selected_sport == FOOTBALL_KEY else hour * 2 + minute + 4
            return content, range(lower_bound, upper_bound if upper_bound < 49 else 48)
        return NA_VALUE, []

    def parse(self, response):
        pass

    @staticmethod
    def get_hours(datestr, delta_in_minutes):
        pattern = re.compile(ur'\d+\.\d+\.\d+, \d+:\d+', re.UNICODE)
        matching = re.search(pattern, datestr)
        start_date = None
        if matching is not None:
            start_date = datetime.datetime.strptime(datestr, '%d.%m.%Y, %H:%M')
        else:
            start_date = datetime.datetime.strptime("%s, %s" % (datetime.date.today().strftime('%d.%m.%Y'), datestr), '%d.%m.%Y, %H:%M')
        end_date = start_date + datetime.timedelta(minutes=delta_in_minutes)
        return start_date.strftime("%H:%M"), end_date.strftime("%H:%M")

    def print_histogram(self, data, sport):
        print("\nHistogram for %s\n======================" % sport)
        print("START #GAMES BET_TIME")
        for hour in sorted(data.keys()):
            hours = self.get_hours(hour, 75)
            print("%5s %6d %8s" % (hours[0], data[hour], hours[1]))
