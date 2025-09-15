from scrapy.http import HtmlResponse
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from bookmakeragent.schedulers.base_scheduler import *
from bookmakeragent.settings import *
from bookmakeragent.schedulers.plots import create_plots


class WilliamHillScheduler(BookmakerScheduler):

    def __init__(self, **kwargs):
        BookmakerScheduler.__init__(self, **kwargs)
        self.spider = WilliamHillSchedulerSpider()

    def scrape_scheduled_events(self):
        xpath = "//ul[@id='breadcrumb']/li[text()='Horario - En Directo']"
        WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
        print("Scheduled games page loaded")
        html = self.driver.page_source
        response = HtmlResponse(self.driver.current_url, body=html, encoding='utf-8')
        print("Parsing page...")
        stats = self.spider.parse(response)
        return stats


class WilliamHillSchedulerSpider(BaseSchedulerSpider):
    name = "William Hill"

    def __init__(self, **kwargs):
        super(WilliamHillSchedulerSpider, self).__init__(**kwargs)
        self.start_urls = ['http://sports.williamhill.es/bet_esp/es/betlive/schedule']

    @staticmethod
    def extract_day(content):
        element = content.xpath('../caption/span/text()').extract()
        if len(element) == 1:
            pattern = re.compile(ur',\s+(\d+\s+\w+\s+\d+)', re.UNICODE)
            matching = re.search(pattern, element[0])
            if matching is not None:
                return matching.group(1)
        return NA_VALUE

    @staticmethod
    def extract_datetime(content):
        """
        Time is added after loading the page but it is coded in span id attribute
        Sample tzTime:br:1412521200:br:HH:mm_C:br:4
        When the match occurs today, there is not any easy way to extract the match time (Ajax loaded)
        The event time is loaded by JavaScript. All the information for today's matches is loaded in embeded
        JavaScript code: document.ev_list.create_prebuilt_event with a JSON structure as parameter.
        :param content:
        """
        match = content.xpath('./span/@id').extract()
        match_time = NA_VALUE

        if len(match) == 1:
            str_split = match[0].split(':br:')
            if len(str_split) > 1:
                timestamp = str_split[1]
                match_time = datetime.datetime.fromtimestamp(int(timestamp)).strftime('%H:%M')
        return match_time

    def parse(self, response):
        data = {}
        count = 0
        histogram = {}
        for day_container in response.xpath('//div[@id="contentHolder"]/div[@id="contentA"]/table/tbody'):
            count += 1
            if count > 1:
                break
            day = self.extract_day(day_container)
            print("Parsing games for day %s" % day)
            data[day] = {}
            for match in day_container.xpath('./tr'):
                if len(match.xpath('./td/span/span')) > 0:
                    match_time = self.extract_datetime(match.xpath('./td/span'))
                    sport_cell = match.xpath('./td/a/text()').extract()[1 if len(match.xpath('./td/a')) > 1 else 0]
                    if sport_cell in self.sports_allowed:
                        sport = self.sports_allowed[sport_cell]
                        self.selected_sport = sport
                        if self.selected_sport not in histogram:
                            histogram[self.selected_sport] = {}
                        if sport not in data[day]:
                            data[day][sport] = [0] * 48
                        hour, time_range = self.extract_time_range(match_time)
                        if hour not in histogram[self.selected_sport]:
                            histogram[self.selected_sport][hour] = 0
                        histogram[self.selected_sport][hour] += 1
                        for interval in time_range:
                            data[day][sport][interval] += 1

        for sport in histogram:
            self.print_histogram(histogram[sport], sport)

        return data


if __name__ == "__main__":
    scheduler = WilliamHillScheduler()
    scheduler.start()
    results = scheduler.scrape_scheduled_events()
    scheduler.shutdown()
    create_plots(results, scheduler.spider.name)
