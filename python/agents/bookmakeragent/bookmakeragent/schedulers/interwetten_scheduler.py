import time
from scrapy.http import HtmlResponse
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from bookmakeragent.schedulers.base_scheduler import *
from bookmakeragent.schedulers.plots import create_plots


class InterwettenScheduler(BookmakerScheduler):

    def __init__(self, **kwargs):
        BookmakerScheduler.__init__(self, **kwargs)
        self.spider = InterwettenSchedulerSpider()

    def init(self):
        self.go_scheduler()
        self.get_available_days()

    def go_scheduler(self):
        live_events = self.driver.find_element_by_link_text("Calendario de eventos")
        live_events.click()

    def get_available_days(self):
        self.available_days.append("today")

    def scrape_scheduled_events(self):
        results = {}
        for day in self.available_days:
            print("Capturing events for %s" % day)
            results[day] = {}
            for sport in self.spider.sports_allowed:
                print("\nCapturing events for sport %s" % sport)
                found = self.select_sport(sport)
                if found:
                    results[day][self.spider.sports_allowed[sport]] = self.parse_displayed_events()
                else:
                    print("Sport selected <%s> not found in the displayed combo" % sport)
        return results

    def select_sport(self, sport):
        combo_element = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.element_to_be_clickable((By.ID, "DDB_KindOfSport")))
        select_sport = Select(combo_element)
        time.sleep(3)
        found = False
        for option in select_sport.options:
            if option.text == sport:
                select_sport.select_by_visible_text(option.text)
                found = True
                button = self.driver.find_element_by_xpath("//div[@id='LiveBettingUpcomingEventsFilter']/span")
                button.click()
                time.sleep(3)
                self.spider.selected_sport = self.spider.sports_allowed[sport]
                break
        return found

    def parse_displayed_events(self):
        html = self.driver.page_source
        response = HtmlResponse(self.driver.current_url, body=html, encoding='utf-8')
        stats = self.spider.parse(response)
        return stats


class InterwettenSchedulerSpider(BaseSchedulerSpider):
    name = "Interwetten"

    def __init__(self, **kwargs):
        super(InterwettenSchedulerSpider, self).__init__(**kwargs)
        self.start_urls = ['https://www.interwetten.es/es/apuestas-deportivas/en-directo']

    def parse(self, response):
        stats = [0] * 48
        histogram = {}
        for row in response.xpath('//div[@id="LiveBettingUpcomingEvents"]/table/tbody/tr[contains(@class, "event")]'):
            element = row.xpath('./td[@class="startDate"]/text()').extract()
            if len(element) == 1:
                hour, time_range = self.extract_time_range(element[0])
                if hour not in histogram:
                    histogram[hour] = 0
                histogram[hour] += 1
                for interval in time_range:
                    stats[interval] += 1
        self.print_histogram(histogram, self.selected_sport)

        return stats


if __name__ == "__main__":
    scheduler = InterwettenScheduler()
    scheduler.start()
    results = scheduler.scrape_scheduled_events()
    scheduler.shutdown()
    create_plots(results, scheduler.spider.name)
