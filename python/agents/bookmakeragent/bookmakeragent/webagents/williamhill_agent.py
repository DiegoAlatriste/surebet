# coding=utf-8
import re
import copy
import locale
from lxml import etree
from io import StringIO
from time import time, strftime, strptime
from urllib import quote
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from bookmakeragent.webagents import SeleniumAgent
from bookmakeragent.settings import *


class WilliamHillAgent(SeleniumAgent):

    def __init__(self, *args, **kwargs):
        SeleniumAgent.__init__(self, *args, **kwargs)

    def login(self):
        self.logger.info("Logging in at <%s>" % self.name)
        username = self.driver.find_element_by_name("tmp_username")
        password = self.driver.find_element_by_id("tmp_password")
        submit = self.driver.find_element_by_id("signInBtn")
        username.send_keys(self.settings["username"])
        password.send_keys(self.settings["password"])
        submit.click()

    def logout(self):
        self.logger.info("Logging out at <%s>" % self.name)
        disconnected = False
        try:
            WebDriverWait(self.driver, 1, poll_frequency=0.2).until(EC.visibility_of_element_located((By.NAME, "tmp_username")))
            disconnected = True
            self.logger.info("Already disconnected")
        except:
            pass
        if not disconnected:
            logout = self.driver.find_element_by_link_text("Salir")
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
        live_link = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.LINK_TEXT, "Apuestas En Directo")))
        live_link.click()

    def select_sport_impl(self, sport):
        combo_element = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.ID, "change_sport")))
        select = Select(combo_element)
        found = False
        for option in select.options:
            if option.text == self.settings["sports"][sport]:
                select.select_by_visible_text(option.text)
                found = True
                break
        if not found:
            raise KeyError("Sport selected <%s> not found in the allowed sport list <%s>" % (sport, self.settings["sports"]))

    def lower_case_matching(self, match):
        return match.group(1).lower()

    def encode_string(self, string):
        """
        team_away = team_away.replace("-", " ").replace(" ", "%2d").replace("/", "+").replace(".", "%2e")
        team_away = team_away.replace("ñ", "%c3%b1")
        """
        output = string.encode('utf-8') if type(string) == unicode else string
        output = quote(output)
        output = output.replace("%20", "%2d")
        output = re.sub(ur'(%[\d|\w]{2})', self.lower_case_matching, output)
        output = output.replace("/", "+").replace(".", "%2e")
        output = output.replace("%2d", "+")
        output = output.replace("-", "%2d").replace("'", "%2d")
        return output

    def get_href(self, bet):
        bets = bet["bets"]
        team_home = self.encode_string(bets[0]["event"]["raw_names"][0])
        team_away = self.encode_string(bets[0]["event"]["raw_names"][1])
        href = "%s%s%s" % (team_home, "+%e2%82%8b+", team_away)
        match_cell = self.driver.find_element_by_xpath("//a[contains(@href,\"%s\")]" % href)
        href_attr = match_cell.get_attribute("href")
        return href_attr

    def get_row_id(self, bet):
        href = self.get_href(bet)
        pattern = re.compile(ur'\/(\d+)\/')
        matcher = re.search(pattern, href)
        if not matcher is None:
            return "ip_row_%s" % matcher.group(1)
        else:
            raise LookupError("Row id not found from href <%s>" % href)

    def select_holders(self, bet):
        t0 = time()
        holder_indexes = self.get_holder_indexes(bet)
        self.logger.info("<get_holder_indexes> completed in <%0.1f> ms." % round((time()-t0)*1000))

        t0 = time()
        row_id = self.get_row_id(bet)
        self.logger.info("<get_row_id> completed in <%0.1f> ms." % round((time()-t0)*1000))

        t0 = time()
        row = self.driver.find_element_by_id(row_id)
        self.logger.info("<find_element_by_id> completed in <%0.1f> ms." % round((time()-t0)*1000))

        t0 = time()
        holders = row.find_elements_by_xpath("./td/div/div[@class='eventprice' or @class='eventpriceup' or @class='eventpricedown']")
        self.logger.info("<find_elements_by_class_name> completed in <%0.1f> ms." % round((time()-t0)*1000))

        t0 = time()
        self.check_holders(holders, holder_indexes)
        self.logger.info("<check_holders> completed in <%0.1f> ms." % round((time()-t0)*1000))

        for idx in holder_indexes:
            t0 = time()
            holder = holders[idx]
            self.logger.info("<holder_selected_to_click><%d> completed in <%0.1f> ms." % (idx, round((time()-t0)*1000)))
            t0 = time()
            holder.click()
            self.logger.info("<holder_click><%d> completed in <%0.1f> ms." % (idx, round((time()-t0)*1000)))
            if len(holder_indexes) > 1:
                xpath = "//div[@class='slipName']/strong"
                WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
                self.logger.debug("Bet slip is shown")

    def introduce_bet(self, bet):
        """
        NoSuchElementException: Message: Unable to locate element: {"method":"xpath",
        "selector":"//div[@class='slipName']/strong[starts-with(text(),'Kristina Mladenovic')]/../../div[@class='slipStake']/input"}
        stake_element = self.driver.find_element_by_xpath(xpath)
        """
        bets = bet["bets"]
        for bet_item in bets:
            amount = "{0:.2f}".format(bet_item["amount"])
            amount = amount.replace(".", ",")
            holder = self.get_holder_name(bet_item)
            xpath = "//div[@class='slipName']/strong[starts-with(text(),\"%s\")]" % holder
            xpath += "/../../div[@class='slipStake']/input"
            stake_element = self.driver.find_element_by_xpath(xpath)
            stake_element.send_keys(amount)

    def check_bet_type(self, document, holder):
        xpath = "//div[@id='slipHideSelections']/div/div[@class='slipSelection']/label[contains(text(), \"%s\")]" % holder
        results = document.xpath(xpath)
        if len(results) > 0:
            bet_name = results[0].text
            self.logger.info("Bet type found: %s" % bet_name)
            if "Ganador del partido" not in bet_name:
                raise LookupError("Bet type is not allowed <%s>" % bet_name)
            if "This event has started" in bet_name:
                raise StandardError("This event has already started. Please check your selection")
            if "Este evento ya ha comenzado" in bet_name:
                raise StandardError("This event has already started. Please check your selection")
            if "Apuesta suspendida" in bet_name:
                raise StandardError("Bet currently suspended")
        else:
            raise LookupError("Number of bet type found: %d" % len(results))

    def check_max_stake_allowed(self, document, holder, bet):
        xpath = "//div[@id='slipHideSelections']/div/div/div/div[@class='slipName']/strong[starts-with(text(),\"%s\")]" % holder
        xpath += "/../../../div[starts-with(@class,'slipTip')]/ul/li[contains(@id,'_max')]"
        results = document.xpath(xpath)
        if len(results) == 1:
            max_stake = results[0].text
            pattern = re.compile(ur'(\d+\.\d+)', re.UNICODE)
            matched = re.search(pattern, max_stake)
            if matched != None:
                maximum = float(matched.group(1))
                stake = bet["amount"]
                self.logger.info("Maximum stake allowed <%.2f> for required stake <%.2f>" % (maximum, stake))
                if stake > maximum:
                    raise ArithmeticError("Bet stake <%.2f> is above the upper bound allowed <%.2f>" % (stake, maximum))
        else:
            raise LookupError("Number of maximum bet stake found: %d" % len(results))

    def capture_bet_info(self, bet):
        updated_bets = copy.deepcopy(bet)
        bets = updated_bets["bets"]
        try:
            bet_slip = self.driver.find_element_by_xpath("//div[@id='betSlip']")
            bet_slip_html = bet_slip.get_attribute('outerHTML')
            parser = etree.HTMLParser()
            bet_slip_document = etree.parse(StringIO(bet_slip_html), parser)
            for bet_item in bets:
                holder = self.get_holder_name(bet_item)
                self.check_bet_type(bet_slip_document, bet_item["event"]["raw_names"][0])
                self.check_max_stake_allowed(bet_slip_document, holder, bet_item)
                xpath = "//div[@class='slipName']/strong[starts-with(text(),\"%s\")]/span" % holder
                odds_text = self.driver.find_element_by_xpath(xpath).text
                odds = float(odds_text) if not odds_text is None else None
                profit = round(odds * bet_item["amount"], 2) if not odds is None else None
                bet_item["odds"] = odds
                bet_item["profit"] = profit
        except Exception, e:
            self.logger.error("Exception capturing bet info")
            try:
                self.logger.exception(e)
            except:
                self.logger.warning("Error logging exception: %s" % e.message.encode('utf-8'))
            raise e
        return updated_bets

    def do_bet(self, bet):
        is_suspended = False
        try:
            xpath = "//div[@id='betSlip']//div[@id='slipHideSelections']/div[contains(@class,'slipError')]"
            WebDriverWait(self.driver, 1, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            is_suspended = True
            self.logger.info("Bet seems suspended. Manual intervention required")
        except:
            self.logger.error("Ready to click on bet button")
        if not is_suspended:
            xpath = "//div[@id='slipBtns']/div[@class='slipBtns']/div/input[@id='slipBtnPlaceBet']"
            bet_button = self.driver.find_element_by_xpath(xpath)
            bet_button.click()
            self.logger.info("Bet button clicked")
        else:
            raise StandardError("Bet seems suspended. Manual intervention required")

    def capture_commit_info(self, bet):
        """
        <div class="slipRow">
            <p>03 Jun 2015 - James Ward ₋ Igor Sijsling - Ganador del partido - En Directo </p>
            <p><strong>James Ward @&nbsp;<span id="slip_sgl_price902461949L">1.91</span></strong></p>
            <p>Importe : €5.40</p>
        </div>
        """
        updated_bets = copy.deepcopy(bet)
        bets = updated_bets["bets"]
        try:
            for bet_item in bets:
                holder = self.get_holder_name(bet_item)
                xpath = "//div[@class='slipRow']/p/strong[starts-with(text(),\"%s\")]/span" % holder
                odds_element = WebDriverWait(self.driver, 10, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
                #odds_text = self.driver.find_element_by_xpath(xpath).text
                odds_text = odds_element.text
                odds = float(odds_text) if not odds_text is None else None
                profit = round(odds * bet_item["amount"], 2) if not odds is None else None
                bet_item["odds"] = odds
                bet_item["profit"] = profit
        except Exception, e:
            self.logger.error("Exception capturing bet commit info")
            self.logger.exception(e)
        # finally:
        #     try:
        #         confirm_btn = self.driver.find_element_by_xpath("//div[@id='slipBtns']/div/input[@id='slipBtnConfirmBet']")
        #         confirm_btn.click()
        #     except:
        #         print('Failed to click on the continue button')

        return updated_bets

    def cancel_bet(self, bet):
        xpath = "//div[@id='slipTitle']/div[@id='slipHeader']/p/a[@class='linkable']"
        cancel_link = self.driver.find_element_by_xpath(xpath)
        cancel_link.click()

    def get_transaction_list(self):
        account = self.driver.find_element_by_link_text("Mi cuenta:")
        account.click()

        results = []
        pending = self.get_pending_transactions()
        holders = [bet['holder'] for bet in pending]
        self.driver.back()
        finished = self.get_finished_transaction()
        finished = [bet for bet in finished if bet['holder'] not in holders]
        if len(pending) > 0:
            results.extend(pending)
        if len(finished) > 0:
            results.extend(finished)

        try:
            self.is_disconnected()
        except:
            self.logger.error("Error checking session status")
        return results

    def extract_date_time(self, formatted_date):
        #19 Jul 15 / 12:31
        pattern = re.compile(ur'(.*?)\s+/\s+(\d+:\d+)', re.UNICODE)
        matched = re.match(pattern, formatted_date)
        bet_date = NA_VALUE
        bet_time = NA_VALUE
        if matched != None:
            locale.setlocale(locale.LC_TIME, 'spanish_spain')
            str_date = matched.group(1).replace(".", "")
            bet_datetime = strptime(str_date, '%d %b %y')
            bet_date = strftime('%Y/%m/%d', bet_datetime)
            bet_time = matched.group(2)
        return (bet_date, bet_time)

    def extract_players(self, bet_info):
        # Jonathan Eysseric ₋ Maxime Chazal &nbsp;–&nbsp; Ganador del partido - En Directo
        players = [NA_VALUE, NA_VALUE]
        pattern = re.compile(ur'(.*?)\s+₋\s+(.*?)\s+–\s+Ganador', re.UNICODE)
        matched = re.match(pattern, bet_info)
        if matched != None:
            players = [matched.group(1), matched.group(2)]
        return players

    def extract_holder_and_odds(self, holder_info):
        # Maxime Chazal @ 4.00
        pattern = re.compile(ur'\s*(.*?)\s+@\s+(\d+\.\d+)', re.UNICODE)
        matched = re.match(pattern, holder_info)
        if matched != None:
            return (matched.group(1), float(matched.group(2)))
        else:
            return (NA_VALUE, NA_VALUE)

    def extract_amount(self, bet_info):
        # eurosymbol3.05
        pattern = re.compile(ur'(\d+\.\d+)', re.UNICODE)
        matched = re.match(pattern, bet_info[1:]) # Remove euro symbol
        if matched != None:
            return float(matched.group(1))
        else:
            return NA_VALUE

    def extract_profit(self, bet_info):
        pattern = re.compile(ur'([-|+])\s+.(\d+\.\d+)', re.UNICODE)
        matched = re.match(pattern, bet_info)
        if matched != None:
            amount = float(matched.group(2)) if '+' == matched.group(1) else -float(matched.group(2))
            return amount
        else:
            return NA_VALUE

    def extract_players_holder_odds(self, bet_info):
        # Nicolas Boulpiquante ₋ Oscar Sabate-Bretos – Nicolas Boulpiquante @ 1.95
        players = [NA_VALUE, NA_VALUE]
        holder = NA_VALUE
        odds = NA_VALUE
        pattern = re.compile(ur'(.*?)\s+₋\s+(.*?)\s+–\s+(.*?)\s+@\s+(\d+\.\d+)', re.UNICODE)
        matched = re.match(pattern, bet_info)
        if matched != None:
            players = [matched.group(1), matched.group(2)]
            holder = matched.group(3)
            odds = float(matched.group(4))
        return (players, holder, odds)

    def get_pending_transactions(self):
        results = []
        try:
            link_text = 'Consultar todas las apuestas abiertas/pendientes.'
            pending_link = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.LINK_TEXT, link_text)))
            pending_link.click()
            xpath = "//table[@class='tableData tableList']/tbody/tr"
            rows = self.driver.find_elements_by_xpath(xpath)
            for row in rows:
                cells = row.find_elements_by_xpath("./td")
                bet = {}
                bet[TX_FIELD_NAME_STATUS] = BET_STATUS_PENDING
                if "No encontramos transacciones" in cells[0].text:
                    continue
                else:
                    bet_date, bet_time = self.extract_date_time(cells[0].text)
                    bet[TX_FIELD_NAME_DATE] = "%s %s" % (strftime(EVENT_DATE_FORMAT), bet_time)
                    bet[TX_FIELD_NAME_PLAYERS] = self.extract_players(cells[4].text)
                    bet[TX_FIELD_NAME_HOLDER], bet[TX_FIELD_NAME_ODDS] = self.extract_holder_and_odds(cells[5].text)
                    bet[TX_FIELD_NAME_AMOUNT] = self.extract_amount(cells[7].text)
                    if not bet[TX_FIELD_NAME_AMOUNT] == NA_VALUE:
                        bet[TX_FIELD_NAME_PROFIT] = -bet[TX_FIELD_NAME_AMOUNT]
                    else:
                        bet[TX_FIELD_NAME_PROFIT] = NA_VALUE
                if len(bet) > 1:
                    results.append(bet)
        except:
            self.logger.warning("No available pending bets for today")
        return results

    def get_finished_transaction(self):
        results = []
        holders = []
        try:
            link_text = 'Ver detalles de tus apuestas y transacciones'
            finished_link = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.LINK_TEXT, link_text)))
            finished_link.click()
            xpath = "//table[@class='tableData tableList']/tbody/tr"
            rows = self.driver.find_elements_by_xpath(xpath)
            for row in rows:
                cells = row.find_elements_by_xpath("./td")
                if len(cells) == 0:
                    continue
                bet = {}
                bet[TX_FIELD_NAME_STATUS] = BET_STATUS_FINISHED
                if "No encontramos transacciones" in cells[0].text:
                    continue
                else:
                    bet_date, bet_time = self.extract_date_time(cells[0].text)
                    if bet_date == strftime(EVENT_DATE_FORMAT):
                        bet[TX_FIELD_NAME_DATE] = "%s %s" % (strftime(EVENT_DATE_FORMAT), bet_time)
                    else:
                        break
                    if cells[1].text == "Rembolso":
                        bet[TX_FIELD_NAME_STATUS] = BET_STATUS_CANCELLED
                    bet[TX_FIELD_NAME_PLAYERS], bet[TX_FIELD_NAME_HOLDER], bet[TX_FIELD_NAME_ODDS] = self.extract_players_holder_odds(cells[2].text)
                    bet[TX_FIELD_NAME_PROFIT] = self.extract_profit(cells[3].text)
                    if bet[TX_FIELD_NAME_PROFIT] < 0:
                        bet[TX_FIELD_NAME_AMOUNT] = -bet[TX_FIELD_NAME_PROFIT]
                    else:
                        bet[TX_FIELD_NAME_AMOUNT] = round(bet[TX_FIELD_NAME_PROFIT] / bet[TX_FIELD_NAME_ODDS], 2)
                if len(bet) > 1:
                    if bet[TX_FIELD_NAME_HOLDER] not in holders:
                        holders.append(bet[TX_FIELD_NAME_HOLDER])
                        results.append(bet)
        except Exception, e:
            self.logger.error("Error when parsing finished bets")
            self.logger.exception(e)
        return results

    def get_balance(self):
        balance_text = self.driver.find_element_by_id('userBalance').text # 245.38
        pattern = re.compile(ur'(\d+(\.|,)\d+)')
        matcher = re.search(pattern, balance_text)
        balance = None
        if not matcher is None:
            balance = float(matcher.group(0).replace(',', '.'))
        return balance

    def get_html(self):
        try:
            t0 = time()
            div_container = WebDriverWait(self.driver, 1, poll_frequency=0.1).until(EC.visibility_of_element_located((By.ID, "contentA")))
            self.scraped_html = div_container.get_attribute('outerHTML')
            #self.logger.info("<get_html> completed in <%0.1f> ms." % round((time()-t0)*1000))
        except Exception, e:
            self.scraped_html = ""
            self.logger.warning("Failed to scrape the page source code")