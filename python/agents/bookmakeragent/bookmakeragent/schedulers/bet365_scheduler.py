from scrapy.http import HtmlResponse
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from bookmakeragent.schedulers.base_scheduler import *
from bookmakeragent.schedulers.plots import create_plots


class Bet365Scheduler(BookmakerScheduler):

    def __init__(self, **kwargs):
        BookmakerScheduler.__init__(self, **kwargs)
        self.spider = Bet365SchedulerSpider()

    def init(self):
        self.go_live_events()
        self.go_scheduler()
        self.get_available_days()

    def go_live_events(self):
        live_events = self.driver.find_element_by_link_text("Directo")
        live_events.click()

        li_element = live_events.find_element_by_xpath("..")
        while not li_element.get_attribute("class") == "On":
            live_events = self.driver.find_element_by_link_text("Directo")
            live_events.click()
            li_element = live_events.find_element_by_xpath("..")

    def go_scheduler(self):
        selected = False
        attempts = 0
        while (not selected) and (attempts < 3):
            try:
                xpath =  "//nav[@class='ipo-Overview_SportNavContainer']/div/div"
                xpath += "/h4[@class='ipo-Classification_Name' and text()='Calendario']"
                sport_link = self.driver.find_element_by_xpath(xpath)
                sport_link.click()
                selected = True
            except Exception, e:
                self.driver.refresh()
                try:
                    xpath = "//nav[@class='ipo-Overview_SportNavContainer']/div[starts-with(@class,'ipo-Overview_RightArrow')]"
                    arrow = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
                    arrow.click()
                except:
                    pass
                attempts += 1

    def get_available_days(self):
        day_selected = self.driver.find_element_by_id("ShowingScheduleDay")
        day_selected.click()
        days = self.driver.find_elements_by_xpath("//div[@id='DateMenuDropdown']/ul/li/span")
        counter = 0
        for day in days:
            self.available_days.append(day.get_attribute("id"))
            counter += 1
            if counter == 1:
                break

    def scrape_scheduled_events(self):
        results = {}
        print("Days available: %s" % self.available_days)
        for day in self.available_days:
            print("Capturing events for %s" % day)
            self.select_day(day)
            results[day] = self.parse_displayed_events()
        return results

    def select_day(self, day_id):
        days_select = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.element_to_be_clickable((By.ID, "ShowingScheduleDay")))
        days_select.click()
        print("\tDay list displayed")
        xpath = "//div[@id='DateMenuDropdown']/ul/li/span[@id='%s']" % day_id
        day_option = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
        print("\tDay option <%s> is displayed <%s> and is enabled <%s>" % (day_id, day_option.is_displayed(), day_option.is_enabled()))
        day_option.click()
        WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.ID, "Table_%s" % day_id)))

    def parse_displayed_events(self):
        html = self.driver.page_source
        response = HtmlResponse(self.driver.current_url, body=html, encoding='utf-8')
        stats = self.spider.parse(response)
        return stats


class Bet365SchedulerSpider(BaseSchedulerSpider):
    name = "bet365"

    def __init__(self, **kwargs):
        super(Bet365SchedulerSpider, self).__init__(**kwargs)
        self.start_urls = ['http://mobile.bet365.es']

    def parse(self, response):
        stats = {}
        histogram = {}
        sport = None
        sport_allowed = True
        for row in response.xpath('//section[@id="scheduleSection"]/div/table/tbody/tr'):
            class_name = row.xpath("./@class").extract()[0] if len(row.xpath("./@class").extract()) > 0 else NA_VALUE
            if class_name == 'sportHeader':
                sport = row.xpath("./td/text()").extract()[0]
                sport_allowed = sport in self.sports_allowed
                if sport_allowed:
                    sport = self.sports_allowed[sport]
                    self.selected_sport = sport
                    histogram[self.selected_sport] = {}
                    print("\t%s -> allowed %s" % (sport, sport_allowed))
                    stats[sport] = [0] * 48
            elif sport_allowed:
                element = row.xpath('./td/text()').extract()
                if len(element) == 1:
                    hour, time_range = self.extract_time_range(element[0])
                    if hour not in histogram[self.selected_sport]:
                        histogram[self.selected_sport][hour] = 0
                    histogram[self.selected_sport][hour] += 1
                    for interval in time_range:
                        stats[sport][interval] += 1

        for sport in histogram:
            self.print_histogram(histogram[sport], sport)

        return stats


if __name__ == "__main__":
    scheduler = Bet365Scheduler()
    scheduler.start()
    results = scheduler.scrape_scheduled_events()
    scheduler.shutdown()
    create_plots(results, scheduler.spider.name)
