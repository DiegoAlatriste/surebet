from time import time
from selenium import webdriver
from selenium.webdriver.firefox.firefox_profile import FirefoxProfile
from bookmakeragent.log import get_logger_instance
from bookmakeragent.settings import AGENTS_CONFIG
from bookmakeragent.settings import DRAW_HOLDER


class SeleniumAgent():

    def __init__(self, *args, **kwargs):
        self.name = kwargs["bookmaker"]
        self.sport = kwargs["sport"]
        self.settings = AGENTS_CONFIG[self.name]
        self.start_url = self.settings['url']
        self.scraper_url = self.settings['url']
        self.scraped_html = None
        firefox_profile = FirefoxProfile()
        firefox_profile.set_preference('dom.ipc.plugins.enabled.libflashplayer.so', 'false')
        self.driver = webdriver.Firefox(firefox_profile=firefox_profile)
        self.driver.set_page_load_timeout(60)
        self.driver.maximize_window()
        self.logger = get_logger_instance("webagent.%s" % self.name.replace(' ', '').lower(), self.name)

    def start(self):
        self.driver.get(self.start_url)

    def close(self):
        self.driver.quit()

    def get_html(self):
        try:
            self.scraped_html = self.driver.page_source
        except Exception, e:
            self.scraped_html = ""
            self.logger.warning("Failed to scrape the page source code")

    def get_current_html(self):
        return self.scraped_html

    def get_current_url(self):
        return self.scraper_url

    def login(self):
        pass

    def logout(self):
        pass

    def is_disconnected(self):
        pass

    def go_home(self):
        destination = self.settings["url"]
        self.logger.info("Going home<%s> at <%s>" % (destination, self.name))
        self.driver.get(destination)

    def refresh(self):
        self.driver.refresh()
        self.select_sport()

    def go_live_events(self):
        pass

    def select_sport(self, sport=None):
        select_sport = sport if not sport == None else self.sport
        self.logger.info("Selecting sport <%s> at <%s>" % (select_sport, self.name))
        if not select_sport in self.settings["sports"]:
            raise KeyError("Sport selected <%s> not found in the allowed sport list <%s>" % (select_sport, self.settings["sports"]))

        self.select_sport_impl(select_sport)

        self.logger.info("Sport <%s> selected at <%s>" % (select_sport, self.name))
        self.sport = select_sport
        self.scraper_url = self.driver.current_url

    def select_sport_impl(self, sport):
        pass

    def select_holders(self, bet):
        pass

    def introduce_bet(self, bet):
        pass

    def capture_bet_info(self, bet):
        pass

    def capture_commit_info(self, bet):
        pass

    def cancel_bet(self, bet):
        pass

    def get_transaction_list(self):
        pass

    def get_balance(self):
        pass

    def prepare_bet(self, bet):
        try:
            t0 = time()
            self.select_holders(bet)
            self.logger.info("<select_holders> completed in <%0.1f> ms." % round((time()-t0)*1000))
        except Exception, e:
            self.logger.exception(e)
            raise LookupError("Holders might be suspended")

        try:
            t0 = time()
            self.introduce_bet(bet)
            self.logger.info("<introduce_bet> completed in <%0.1f> ms." % round((time()-t0)*1000))

            t0 = time()
            bet_info = self.capture_bet_info(bet)
            self.logger.info("<capture_bet_info> completed in <%0.1f> ms." % round((time()-t0)*1000))

            return bet_info
        except Exception, e:
            self.logger.exception(e)
            self.cancel_bet(bet)
            #raise StandardError("Error introducing the bet or capturing the bet info")
            raise e

    def bet(self, bet):
        t0 = time()
        self.do_bet(bet)
        self.logger.info("<do_bet> completed in <%0.1f> ms." % round((time()-t0)*1000))

        updated_bet = bet
        try:
            t0 = time()
            updated_bet = self.capture_commit_info(bet)
            self.logger.info("<capture_commit_info> completed in <%0.1f> ms." % round((time()-t0)*1000))
        except Exception, e:
            self.logger.error("Error capturing commit bet info")
            try:
                self.logger.exception(e)
            except:
                self.logger.warning("Error logging exception: %s" % e.message.encode('utf-8'))
        return updated_bet

    def do_bet(self, bet):
        pass

    def get_holder_name(self, bet):
        if bet["holder"] == DRAW_HOLDER:
            return "Empate"
        else:
            idx = bet["event"]["players"].index(bet["holder"])
            return bet["event"]["raw_names"][idx]

    def get_holder_indexes(self, bet):
        output = []
        bets = bet["bets"]
        for bet_item in bets:
            if len(bet_item["event"]["odds"]) == 3:
                if bet_item["holder"] in bet_item["event"]["players"]:
                    index = bet_item["event"]["players"].index(bet_item["holder"])
                    output.append(index if index == 0 else 2)
                else:
                    output.append(1)
            else:
                output.append(bet_item["event"]["players"].index(bet_item["holder"]))
        return output

    def check_holders(self, holders, indexes):
        if len(holders) < len(indexes):
            message = "# of available holders <%d> doesn't match the # of selected holder <%d>" % (len(holders),
                                                                                                   len(indexes))
            raise LookupError(message)
        for holder in holders:
            if (not holder.is_displayed()) or (not holder.is_enabled()):
                raise LookupError("Holders might be suspended")
        for index in indexes:
            if index >= len(holders):
                raise IndexError("Index out of range. Indexes <%s> and # of holders <%d>" % (indexes, len(holders)))
