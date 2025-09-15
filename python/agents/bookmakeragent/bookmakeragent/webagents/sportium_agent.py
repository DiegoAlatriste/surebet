# coding=utf-8
import re
import copy
import locale
from time import time, strftime, strptime, sleep
from threading import Thread
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from bookmakeragent.webagents import SeleniumAgent
from bookmakeragent.settings import *


class SportiumAgent(SeleniumAgent):

    def __init__(self, *args, **kwargs):
        SeleniumAgent.__init__(self, *args, **kwargs)

    def login(self):
        self.logger.info("Logging in at <%s>" % self.name)
        # username = self.driver.find_element_by_name("username")
        username = WebDriverWait(self.driver, 20, poll_frequency=0.1).until(EC.visibility_of_element_located((By.NAME, "username")))
        password = self.driver.find_element_by_name("password")
        submit = self.driver.find_element_by_class_name("log-in")
        username.send_keys(self.settings["username"])
        password.send_keys(self.settings["password"])
        submit.click()

        try:
            modal_class = "last-login" # "generic-msg-content last-login body"
            modal = WebDriverWait(self.driver, 10).until(EC.visibility_of_element_located((By.CLASS_NAME, modal_class)))
            close_button = modal.find_element_by_class_name("close_overlay")
            close_button.click()
        except:
            self.logger.warning("Error closing pop-up message")

    def logout(self):
        self.logger.info("Logging out at <%s>" % self.name)
        disconnected = False
        try:
            WebDriverWait(self.driver, 1, poll_frequency=0.1).until(EC.visibility_of_element_located((By.NAME, "username")))
            disconnected = True
            self.logger.info("Already disconnected")
        except:
            pass
        if not disconnected:
            logout = self.driver.find_element_by_name("do-logout")
            logout.click()
        else:
            self.logger.info("Already disconnected")

    def is_disconnected(self):
        self.logger.info("Checking connection status at <%s>" % self.name)
        try:
            self.logger.info("Reconnecting at <%s>" % self.name)
            # Every session check should reconnect the agent for the sake of the bet process
            self.logout()
            self.login()
            self.go_live_events()
            self.select_sport()
        except Exception, e:
            self.logger.warning("Error reconnecting the agent")
            self.logger.exception(e)
        return False

    def go_live_events(self):
        self.logger.info("Going live events section at <%s>" % self.name)
        logo_link = self.driver.find_element_by_xpath("//div[@id='header-area']/div/div/h1/a")
        logo_link.click()

    def select_sport_impl(self, sport):
        href = "#inplay-tab-%s" % self.settings["sports"][sport]
        sport_link = self.driver.find_element_by_xpath("//a[@href='%s']" % href)
        sport_link.click()

    def get_event_id(self, event):
        class_content = event.get_attribute("class")
        pattern = re.compile(ur'(ev-\d+)')
        matcher = re.search(pattern, class_content)
        if not matcher is None:
            return matcher.group(1)
        else:
            raise LookupError("Event id not found in the class attribute <%s>" % class_content)

    def capture_pagination_info(self, sport):
        container = self.driver.find_element_by_id("inplay-tab-%s" % self.settings["sports"][sport])
        pagination = container.find_element_by_class_name("pager-position").text
        pattern = re.compile(ur'(\d+)\s*/\s*(\d+)')
        matcher = re.search(pattern, pagination)
        if not matcher is None:
            return int(matcher.group(1)), int(matcher.group(2))
        else:
            return None, None

    def forward_page(self, sport):
        container = self.driver.find_element_by_id("inplay-tab-%s" % self.settings["sports"][sport])
        forward = container.find_element_by_name("pager-forward")
        forward.click()

    def backward_page(self, sport):
        container = self.driver.find_element_by_id("inplay-tab-%s" % self.settings["sports"][sport])
        forward = container.find_element_by_name("pager-back")
        forward.click()

    def change_page(self, bets, sport, xpath):
        current_page, total_page = self.capture_pagination_info(sport)
        for page in range(total_page):
            self.forward_page(sport)
            current_page += 1
            bet_element = self.driver.find_element_by_xpath(xpath)
            if bet_element.is_displayed():
                break
        return current_page

    def move_to_page(self, bets, sport, event_id):
        current_page = 1
        holder = self.get_holder_name(bets[0])
        xpath = "//div[@class='pager-page']/table/tbody/tr/td/div"
        xpath += "/button[contains(@title,'%s') and contains(@class ,'%s')]" % (holder, event_id)
        bet_element = self.driver.find_element_by_xpath(xpath)
        if not bet_element.is_displayed():
            current_page = self.change_page(bets, sport, xpath)
        return current_page

    def return_to_page(self, page, sport):
        for page in range(page-1):
            self.backward_page(sport)

    def click_holders(self, bets, event_id):
        for bet in bets:
            holder = self.get_holder_name(bet)
            xpath = "//table/tbody/tr/td[starts-with(@class,'seln')]/div/"
            xpath += "/button[contains(@title,'%s') and contains(@class ,'%s')]" % (holder, event_id)
            bet_element = self.driver.find_element_by_xpath(xpath)
            bet_element.click()

    def get_event_info(self, bets):
        """
        Armenia Sub´19
        NoSuchElementException: Message: Unable to locate element: {"method":"xpath","selector":"//button[@title='Armenia Sub\xb419']"}
        """
        sport = bets[0]["event"]["sport"]
        first_player = bets[0]["event"]["raw_names"][0]
        event = self.driver.find_element_by_xpath("//button[contains(@title,'%s')]" % first_player)
        event_id = self.get_event_id(event)
        return (sport, event_id)

    def check_multiple_bet_allowed(self, bet):
        if len(bet["bets"]) > 1:
            raise StandardError("Multiple bet is not allowed in this case")
        # Takes 5'' by default to do this check programmatically
        # restricted = self.driver.find_elements_by_class_name("mult-restricted")
        # if len(restricted) > 0:
        #     if restricted[0].is_displayed() and restricted[0].is_enabled():
        #         self.cancel_bet(bet)
        #         raise StandardError("Multiple bet is not allowed in this case")

    def select_holders(self, bet):
        bets = bet["bets"]
        t0 = time()
        sport, event_id = self.get_event_info(bets)
        self.logger.info("<get_event_info> completed in <%0.1f> ms." % round((time()-t0)*1000))
        t0 = time()
        current_page = self.move_to_page(bets, sport, event_id)
        self.logger.info("<move_to_page> completed in <%0.1f> ms." % round((time()-t0)*1000))
        t0 = time()
        self.click_holders(bets, event_id)
        self.logger.info("<click_holders> completed in <%0.1f> ms." % round((time()-t0)*1000))
        t0 = time()
        self.return_to_page(current_page, sport)
        self.logger.info("<return_to_page> completed in <%0.1f> ms." % round((time()-t0)*1000))
        t0 = time()
        self.check_multiple_bet_allowed(bet)
        self.logger.info("<check_multiple_bet_allowed> completed in <%0.1f> ms." % round((time()-t0)*1000))

    def introduce_bet(self, bet):
        bets = bet["bets"]
        for bet in bets:
            amount = "{0:.2f}".format(bet["amount"])
            amount = amount.replace(".", ",")
            holder = self.get_holder_name(bet)
            xpath = "//table[@class='betslip-sections']/tbody/tr/td/div/div[text()='%s']" % holder
            xpath += "/../../../td[@class='stake']/input[@class='stake']"
            stake_element = WebDriverWait(self.driver, 4, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            # stake_element = self.driver.find_element_by_xpath(xpath)
            # TODO Review this. Repeat tests
            stake_element.send_keys(amount)

    def capture_bet_info(self, bet):
        updated_bets = copy.deepcopy(bet)
        bets = updated_bets["bets"]
        try:
            for bet_item in bets:
                holder = self.get_holder_name(bet_item)
                xpath = "//table[@class='betslip-sections']/tbody/tr/td/div/div[text()='%s']" % holder
                xpath += "/../../../td[@class='price']/div/div/span[contains(@class,'dec')]"
                odds_element = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
                # odds_text = self.driver.find_element_by_xpath(xpath).text.strip()
                odds = float(odds_element.text.strip()) if not odds_element.text.strip() is None else None
                profit = round(odds * bet_item["amount"], 2)
                bet_item["odds"] = odds
                bet_item["profit"] = profit
        except Exception, e:
            self.logger.error("Exception capturing bet info")
            self.logger.exception(e)
        return updated_bets

    def do_bet(self, bet):
        is_suspended = False
        try:
            xpath = "//td[@class='error-cell']/div/ul/li[@class='error' and contains(text(),'suspendido')]"
            WebDriverWait(self.driver, 1, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            is_suspended = True
        except:
            self.logger.info("Bet seems OK. Ready to click bet button")

        if not is_suspended:
            xpath = "//button[@name='place_slip' and text()='Apostar']"
            bet_button = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            # bet_button = self.driver.find_element_by_xpath("//button[@name='place_slip' and text()='Apostar']")
            bet_button.click()
            self.logger.info("Bet button clicked")
        else:
            raise StandardError("Bet seems suspended. Manual intervention required")

    def clean_bet_slip(self):
        try:
            xpath = "//div[@id='betslip-container']/div[@id='betslip']/table/tbody/tr[@class='top-options']/td/div/"
            xpath += "button[@name='empty_slip']"
            self.logger.debug("Searching clean bet slip")
            empty_button = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            # empty_button = self.driver.find_element_by_xpath(xpath)
            self.logger.debug("Clean bet slip button clicked")
            empty_button.click()
        except:
            print("Previous bet result is still shown. Manual intervention required")

    def capture_commit_info(self, bet):
        updated_bets = copy.deepcopy(bet)
        xpath = "//div[@id='betslip-container']/div[@id='betslip']/table/tbody/tr[@class='subtitle']/td"
        result = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
        result_message = "%s" % result.text
        self.logger.debug("Bet status: <%s>" % result_message)
        count = 0
        while 'Tramitando apuesta' == result_message and count < 10:
            sleep(1)
            result = WebDriverWait(self.driver, 1, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            result_message = "%s" % result.text
            self.logger.debug("Bet status: <%s>" % result_message)
            count += 1
            if 'Tu apuesta se ha realizado' == result_message:
                bets = updated_bets["bets"]
                for bet_item in bets:
                    holder = self.get_holder_name(bet_item)
                    xpath = "//div[@id='betslip-container']/div[@id='betslip']/table/tbody/tr/td[@class='bs-seln']/div"
                    xpath += "/span[text()='%s']/../span[contains(@class, 'dec')]" % holder
                    odds_element = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
                    odds_text = odds_element.text.strip()
                    odds = float(odds_text) if not odds_text is None else None
                    profit = round(odds * bet_item["amount"], 2)
                    bet_item["odds"] = odds
                    bet_item["profit"] = profit
                self.logger.debug("Bet odds and profit updated")
                self.clean_bet_slip()
            elif 'La apuesta NO se ha realizado' == result_message:
                raise StandardError("Bet not completed. Manual intervention required")
            else:
                self.logger.warn("Result message for the bet not valid <%s>" % result_message)
        return updated_bets

    def cancel_bet(self, bet):
        # cancel_button = self.driver.find_element_by_name("empty_slip")
        cancel_button = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.NAME, "empty_slip")))
        cancel_button.click()

    def go_history(self):
        xpath = "//a[@title='Historial de apuestas']"
        history = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
        self.logger.info("Historial link text %s" % history.text)
        history.click()
        self.logger.info("Historial link clicked")

    def click_logo(self):
        xpath = "//a[@class='logo default-logo']/img"
        logo_image = WebDriverWait(self.driver, 3, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
        self.logger.info("Logo image found")
        logo_image.click()
        self.logger.info("Logo image clicked")

    def get_transaction_list(self):
        results = []

        try:
            account = self.driver.find_element_by_link_text("MI CUENTA")
            account.click()
            self.logger.info("Mi cuenta link cliked")
            # history = WebDriverWait(self.driver, 10).until(EC.visibility_of_element_located((By.PARTIAL_LINK_TEXT, "HISTORIAL")))
            t = Thread(name='clicking_history', target=self.go_history)
            t.start()
            t.join(6)

            transactions = self.get_transactions()
            if len(transactions) > 0:
                results.extend(transactions)
            self.logger.info("Transaction list obtained")

            t = Thread(name='clicking_logo', target=self.click_logo)
            t.start()
            t.join(5)

        except Exception, e:
            self.logger.warning("Exception clicking on the logo to go home")
            self.logger.exception(e)

        return results

    def extract_date_time(self, formatted_date):
        # 19 Jun 12:10
        pattern = re.compile(ur'(.*?)\s+(\d+:\d+)', re.UNICODE)
        matched = re.match(pattern, formatted_date)
        bet_date = NA_VALUE
        bet_time = NA_VALUE
        if matched != None:
            locale.setlocale(locale.LC_TIME, 'spanish_spain')
            bet_datetime = strptime("%s %s" % (matched.group(1), strftime("%Y")), '%d %b %Y')
            bet_date = strftime('%Y/%m/%d', bet_datetime)
            bet_time = matched.group(2)
        return (bet_date, bet_time)

    def extract_players(self, players_info):
        pattern = re.compile(ur'(.*?)\s+-\s+(.*)', re.UNICODE)
        matched = re.match(pattern, players_info)
        players = [NA_VALUE, NA_VALUE]
        if matched != None:
            players = [matched.group(1), matched.group(2)]
        return players

    def extract_amount_currency(self, bet_info):
        # eurosymbol3.05
        pattern = re.compile(ur'(\d+\.\d+)', re.UNICODE)
        matched = re.match(pattern, bet_info[1:]) # Remove euro symbol
        if matched != None:
            return float(matched.group(1))
        else:
            return NA_VALUE

    def extract_amount(self, bet_info):
        # eurosymbol3.05
        pattern = re.compile(ur'(\d+\.\d+)', re.UNICODE)
        matched = re.match(pattern, bet_info) # Remove euro symbol
        if matched != None:
            return float(matched.group(1))
        else:
            return NA_VALUE

    def extract_status(self, status_info):
        if "Pendiente" == status_info:
            return BET_STATUS_PENDING
        elif "Anulada" == status_info:
            return BET_STATUS_CANCELLED
        else:
            return BET_STATUS_FINISHED

    def extract_profit(self, profit, amount):
        if "-" in profit:
            return -amount
        else:
            extracted_profit = self.extract_amount_currency(profit)
            if extracted_profit == 0:
                return -amount
            else:
                return self.extract_amount_currency(profit)

    def get_transactions(self):
        results = []
        try:
            xpath = "//iframe[@title='open-bets-iframe']"
            iframe = WebDriverWait(self.driver, 15, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            self.driver.switch_to.frame(iframe)
            xpath = "//table[@class='bet-history']/tbody/tr[@class='overview expander-button']"
            #rows = WebDriverWait(self.driver, 10, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            rows = self.driver.find_elements_by_xpath(xpath)
            for row in rows:
                cells = row.find_elements_by_xpath("./td")

                bet = {}
                bet_date, bet_time = self.extract_date_time(cells[0].text)
                if bet_date == strftime(EVENT_DATE_FORMAT):
                    bet[TX_FIELD_NAME_DATE] = "%s %s" % (strftime(EVENT_DATE_FORMAT), bet_time)
                else:
                    break
                bet[TX_FIELD_NAME_HOLDER] = NA_VALUE
                bet[TX_FIELD_NAME_PLAYERS] = self.extract_players(cells[3].text)
                bet[TX_FIELD_NAME_AMOUNT] = self.extract_amount_currency(cells[4].text)
                bet[TX_FIELD_NAME_ODDS] = self.extract_amount(cells[5].text)
                bet[TX_FIELD_NAME_PROFIT] = self.extract_profit(cells[6].text, bet[TX_FIELD_NAME_AMOUNT])
                bet[TX_FIELD_NAME_STATUS] = self.extract_status(cells[7].text)

                results.append(bet)
            self.driver.switch_to.default_content()
        except Exception, e:
            self.logger.warning("No available pending bets for today")
            self.logger.exception(e)
        return results

    def get_balance(self):
        xpath = "//span[@id='balance_id']/span[contains(@class,'total-balance-value')]"
        balance_text = self.driver.find_element_by_xpath(xpath).text #...186,68...
        pattern = re.compile(ur'(\d+(\.|,)\d+)')
        matcher = re.search(pattern, balance_text)
        balance = None
        if not matcher is None:
            balance = float(matcher.group(0).replace(',', '.'))
        return balance
