# coding=utf-8
import copy
import re
from time import time, strftime, sleep
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from bookmakeragent.webagents import SeleniumAgent
from bookmakeragent.settings import *


class InterwettenAgent(SeleniumAgent):

    def __init__(self, *args, **kwargs):
        SeleniumAgent.__init__(self, *args, **kwargs)

    def login(self):
        self.logger.info("Logging in at <%s>" % self.name)
        xpath = "//div[@id='ui-dialog-title_id']/a[contains(@class,'ui-dialog-titlebar-close')]"
        try:
            close_button = WebDriverWait(self.driver, 5).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            if close_button and close_button.is_displayed():
                self.logger.info("Closing pop-up window before logging")
                close_button.click()
        except:
            self.logger.warning("No pop-up window shown before logging")

        username = self.driver.find_element_by_id("txtLoginUsername")
        username.clear()
        password = self.driver.find_element_by_id("txtLoginPasswordPlacebo")
        submit = self.driver.find_element_by_id("lnkLogin")
        username.send_keys(self.settings["username"])
        password.send_keys(self.settings["password"])
        submit.click()

        try:
            close_button = WebDriverWait(self.driver, 5).until(EC.visibility_of_element_located((By.CLASS_NAME, "ui-icon-closethick")))
            if close_button and close_button.is_displayed():
                close_button.click()
        except:
            self.logger.warning("No pop-up window shown after logging")

    def logout(self):
        self.logger.info("Logging out at <%s>" % self.name)
        if not self.is_disconnected():
            logout = self.driver.find_element_by_id("lnkLogout")
            logout.click()
        else:
            self.logger.info("Already disconnected")

    def is_disconnected(self):
        self.logger.info("Checking connection status at <%s>" % self.name)
        disconnected = False
        try:
            WebDriverWait(self.driver, 1, poll_frequency=0.1).until(EC.visibility_of_element_located((By.ID, "txtLoginUsername")))
            disconnected = True
        except:
            pass
        return disconnected

    def go_live_events(self):
        #https://www.interwetten.es/es/apuestas-deportivas/en-directo
        self.logger.info("Going live events section at <%s>" % self.name)
        live_events_link = self.driver.find_element_by_link_text("En directo")
        live_events_link.click()
        self.logger.info("Already in live events section")
        # TODO Rethink this!! self.warm_up()

    def click_holder(self, holder):
        WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of(holder))
        if holder.is_enabled() and holder.is_displayed():
            holder.click()

    def warm_up(self):
        self.logger.info("Warm-up")
        try:
            self.select_sport()
            xpath = "//div[@id='LiveBettingLiveEvents']/table/tbody/tr[starts-with(@class,'event')]"
            xpath += "/td[@class='groupBet ']/span/strong"
            holder = self.driver.find_element_by_xpath(xpath)
            self.click_holder(holder)
            holders = self.driver.find_elements_by_xpath(xpath)
            holder = holders[1] if len(holders) > 1 else holders[0]
            self.click_holder(holder)
        except:
            self.logger.warning("Exception during warm-up")

    def select_sport_impl(self, sport):
        # To avoid exception when searching for sport tab
        xpath = "//div[@id='LiveBettingKosTabs']/a/strong[text()='%s']" % self.settings["sports"][sport]
        sport_link = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
        sport_link.click()

    def check_multiple_bet_allowed(self, bet):
        if len(bet["bets"]) > 1:
            raise StandardError("Multiple bet is not allowed in this case")

    def get_holder_indexes(self, bet):
        output = []
        bets = bet["bets"]
        for bet_item in bets:
            if bet_item["holder"] in bet_item["event"]["players"]:
                index = bet_item["event"]["players"].index(bet_item["holder"])
                output.append(index if index == 0 else 2)
            else:
                output.append(1)
        return output

    def get_holder_description(self, bet_item):
        holder = bet_item["holder"]
        if holder == 'Draw':
            return 'X'
        else:
            return str(bet_item["event"]["players"].index(holder)+1)

    def add_bet_to_list(self):
        """
        This method is useless since Interwetten doesn't show a quick bet div anymore. It is kept just in case
        """
        try:
            t0 = time()
            self.logger.debug("Searching quick bet count...")
            qbet = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.ID, "BS_Quicklink_Betcount")))
            number_of_bets = qbet.text
            self.logger.debug("Quick bet count extracted <%s>." % number_of_bets)
            self.logger.info("<quick_bet_extract> completed in <%0.1f> ms." % round((time()-t0)*1000))

            if int(number_of_bets) == 0:
                t0 = time()
                self.logger.debug("Searching quick bet slip...")
                WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.ID, "QB_Control_Betslip")))
                self.logger.debug("Quick bet slip found.")
                self.logger.debug("<quick_bet_find> completed in <%0.1f> ms." % round((time()-t0)*1000))

                t0 = time()
                xpath = "//div[@id='QB_Control_Betslip']/p/a[@id='QB_Btn_AddBet']"
                self.logger.debug("Searching quick bet slip add button...")
                add_bet_button = self.driver.find_element_by_xpath(xpath)
                self.logger.debug("Quick bet slip add button found.")
                add_bet_button.click()
                self.logger.debug("Quick bet slip add button clicked.")
                self.logger.info("<quick_bet_click> completed in <%0.1f> ms." % round((time()-t0)*1000))
        except Exception, e:
            t0 = time()
            self.logger.debug("Searching header bet count...")
            number_of_bets = self.driver.find_element_by_id('BS_Header_Betcount').text
            self.logger.debug("Header bet count extracted <%s>." % number_of_bets)
            self.logger.info("<header_bet_count_extract> completed in <%0.1f> ms." % round((time()-t0)*1000))
            if int(number_of_bets) == 0:
                self.logger.exception(e)
                raise LookupError("Add bet button not found")

    def select_holders(self, bet):
        t0 = time()
        self.check_multiple_bet_allowed(bet)
        self.logger.debug("<check_multiple_bet_allowed> completed in <%0.1f> ms." % round((time()-t0)*1000))

        t0 = time()
        first_player = bet["bets"][0]["event"]["raw_names"][0]
        holder_indexes = self.get_holder_indexes(bet)
        self.logger.debug("<get_holder_indexes> completed in <%0.1f> ms." % round((time()-t0)*1000))

        t0 = time()
        xpath = "//div[@id='LiveBettingLiveEvents']/table/tbody/tr[starts-with(@class,'live')]/td[@class='team']"
        xpath += "/span/strong[text()=\"%s\"]/../../../td[@class='groupBet ']/span/strong" % first_player
        self.logger.debug("Searching holders...")
        holders = self.driver.find_elements_by_xpath(xpath)
        self.logger.debug("<searching_holders> completed in <%0.1f> ms." % round((time()-t0)*1000))

        t0 = time()
        self.logger.debug("Holders found.")
        self.check_holders(holders, holder_indexes)
        self.logger.debug("Holders checked.")
        self.logger.info("<check_holders> completed in <%0.1f> ms." % round((time()-t0)*1000))

        for idx in holder_indexes:
            t0 = time()
            holder = holders[idx]
            self.click_holder(holder)
            self.logger.debug("Holder <%d> clicked." % idx)
            self.logger.info("<click_holder> completed in <%0.1f> ms." % round((time()-t0)*1000))

            # t0 = time()
            # self.add_bet_to_list()
            # self.logger.debug("Bet <%d> added to the list." % idx)
            # self.logger.info("<add_bet_to_list> completed in <%0.1f> ms." % round((time()-t0)*1000))

        t0 = time()
        WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.text_to_be_present_in_element((By.ID, "BS_Header_Betcount"), "%d" % len(holder_indexes)))
        self.logger.info("<check_number_of_bets> completed in <%0.1f> ms." % round((time()-t0)*1000))

        t0 = time()
        self.logger.debug("Searching bet slip...")
        bet_container = self.driver.find_element_by_id("BS_Control_Betslip")
        self.logger.debug("Bet slip found.")
        self.logger.info("<find_bet_slip> completed in <%0.1f> ms." % round((time()-t0)*1000))

        if not bet_container.is_displayed():
            t0 = time()
            self.logger.debug("Searching bet slip header...")
            betslip = self.driver.find_element_by_xpath("//a[@id='BS_Betslip_Header']")
            betslip.click()
            self.logger.debug("Bet slip header clicked.")
            self.logger.info("<bet_slip_clicked> completed in <%0.1f> ms." % round((time()-t0)*1000))

    def introduce_bet(self, bet):
        bets = bet["bets"]
        for bet in bets:
            amount = "{0:.2f}".format(bet["amount"])
            amount = amount.replace(".", ",")

            t0 = time()
            holder = self.get_holder_description(bet)
            self.logger.info("<get_holder_description> completed in <%0.1f> ms." % round((time()-t0)*1000))
            #xpath = "//table[@id='BS_Content_Single']/tbody/tr/td[@class='tip']/span[text()='%s']" % holder
            #xpath += "/../../td[@class='amount']/input"

            t0 = time()
            #xpath = "//table[@id='BS_Content_Single']/tbody/tr/td[@class='amount']/input"
            self.logger.debug("Searching bet input text...")
            bet_slip = self.driver.find_element_by_id("BS_Content_Single")
            stake_element = bet_slip.find_element_by_xpath("./tbody/tr/td[@class='amount']/input")
            self.logger.debug("Bet input text found.")
            self.logger.info("<search_bet_input_text> completed in <%0.1f> ms." % round((time()-t0)*1000))

            try:
                t0 = time()
                stake_element.send_keys(Keys.CONTROL + "a")
                stake_element.send_keys(Keys.DELETE)
                stake_element.send_keys(amount)
                self.logger.debug("Bet amount written.")
                self.logger.info("<write_bet_amount> completed in <%0.1f> ms." % round((time()-t0)*1000))
            except Exception, e:
                self.logger.error("Exception writing bet amount")
                error_message_shown = None
                try:
                    self.logger.info("Capturing error message shown by the bookmaker")
                    error_message = bet_slip.find_element_by_xpath("./tbody/tr[starts-with(@id,'error')]/td")
                    self.logger.info("Error message element: %s" % error_message)
                    self.logger.info("Error message content: %s" % error_message.text)
                    error_message_shown = "Error message <%s> shown by the bookmaker" % error_message.text
                finally:
                    if error_message_shown:
                        raise StandardError(error_message_shown)
                    else:
                        raise e

    def capture_bet_info(self, bet):
        updated_bets = copy.deepcopy(bet)
        bets = updated_bets["bets"]
        try:
            for bet_item in bets:
                holder = self.get_holder_description(bet_item)
                #xpath = "//table[@id='BS_Content_Single']/tbody/tr/td[@class='tip']/span[text()='%s']" % holder
                #xpath += "/../../td[@class='quote']"
                xpath = "//table[@id='BS_Content_Single']/tbody/tr/td[@class='quote']"
                self.logger.debug("Searching new bet odds...")
                odds_text = self.driver.find_element_by_xpath(xpath).text.strip()
                self.logger.debug("New bet odds found.")
                odds = float(odds_text.replace(',','.')) if not odds_text is None else None
                profit = round(odds * bet_item["amount"], 2)
                bet_item["odds"] = odds
                bet_item["profit"] = profit
        except Exception, e:
            self.logger.error("Exception capturing bet info")
            self.logger.exception(e)
        return updated_bets

    def do_bet(self, bet):
        xpath = "//a[@id='BS_Button_Submit']"
        button = self.driver.find_element_by_xpath(xpath)
        if button.text == "ACTUALIZAR":
            self.logger.info("Bet odds has changed. Update required")
            button.click()
            self.logger.info("Update requested")
            result = WebDriverWait(self.driver, 1, poll_frequency=0.1).until(EC.text_to_be_present_in_element((By.XPATH, xpath),
                                                                                                              "COLOCAR BOLETO"))
            self.logger.info("Update completed. Result <%s> has a type <%s>" % (result, type(result)))
            button = self.driver.find_element_by_xpath(xpath)
            self.logger.info("Submit button text is: %s" % button.text)
            button.click()
            self.logger.debug("Bet done")
        elif button.text == "COLOCAR BOLETO":
            if button.is_displayed() and button.is_enabled():
                button.click()
                self.logger.debug("Bet button clicked")
            else:
                raise StandardError("Bet button not displayed. Manual intervention required")
        else:
            self.logger.warning("Bet button text unknown: %s" % button.text)
            raise StandardError("Bet seems suspended. Manual intervention required")

    def capture_commit_info(self, bet):
        self.check_bet_finished()
        result = self.check_bet_result()
        if "Su boleto de apuestas ha sido registrado" in result:
            updated_bets = copy.deepcopy(bet)
            bets = updated_bets["bets"]
            for bet_item in bets:
                profit = round(bet_item["odds"] * bet_item["amount"], 2) if not bet_item["odds"] is None else 'NA'
                bet_item["profit"] = profit
            self.undeploy_bet_slip()
            return updated_bets
        else:
            raise StandardError("Bet process failed. Reason: %s" % result)

    def check_bet_finished(self):
        xpath = "//div[@id='BS_Tab_BettingSlip']/div[starts-with(@class,'submit')]/span[@id='BS_Animation']"
        count = 0
        try:
            result = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            result_message = "%s" % result.text
            self.logger.info("Bet status: <%s>" % result_message)
            while 'Espere un momento, por favor' in result_message and count < 10:
                sleep(1)
                result = WebDriverWait(self.driver, 1, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
                result_message = "%s" % result.text
                self.logger.info("Bet status: <%s>" % result_message)
                count += 1
            return False
        except:
            self.logger.info("span[@id='BS_Animation'] element not visible anymore and count=%d" % count)
            return True

    def check_bet_result(self):
        result_message = NA_VALUE
        count = 0
        while result_message == NA_VALUE and count < 10:
            try:
                xpath = "//div[@id='BS_Tab_BettingSlip']/div[starts-with(@class,'submit')]/span[@id='BS_Error']"
                result = WebDriverWait(self.driver, 1, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
                result_message = "%s" % result.text
                self.logger.info("Bet result: <%s>" % result_message)
            except:
                self.logger.warning("span[@id='BS_Error'] element not visible")
            count += 1
            sleep(1)
        return result_message

    def undeploy_bet_slip(self):
        bet_container = self.driver.find_element_by_id("BS_Control_Betslip")
        if bet_container.is_displayed():
            bet_slip = self.driver.find_element_by_xpath("//a[@id='BS_Betslip_Header']")
            bet_slip.click()
            self.logger.debug("Bet slip undeployed successfully")

    def cancel_bet(self, bet):
        cancel_button = self.driver.find_element_by_xpath("//div/div/span[@title='Borrar todas las apuestas']")
        cancel_button.click()

    def get_transaction_list(self):
        account = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.LINK_TEXT, "Extracto de cuenta")))
        account.click()
        #history = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.PARTIAL_LINK_TEXT, "HISTORIAL")))
        #history.click()

        results = []
        transactions = self.get_transactions()
        if len(transactions) > 0:
            results.extend(transactions)

        return results

    def extract_date_time(self, formatted_date):
        # 20.06.2015 16:10
        pattern = re.compile(ur'(\d+)\.(\d+)\.(\d+)\s+(\d+:\d{2})', re.UNICODE)
        matched = re.match(pattern, formatted_date)
        if matched != None:
            return "%s/%s/%s" % (matched.group(3), matched.group(2), matched.group(1)), matched.group(4)
        else:
            return NA_VALUE, NA_VALUE

    def extract_status(self, cell):
        xpath = "./p/span"
        # span = WebDriverWait(self.driver, 1, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
        span = cell.find_element_by_xpath(xpath)
        title = span.get_attribute("title")
        if title == "Ganados" or title == "Perdida":
            return BET_STATUS_FINISHED
        elif title == "Abierta" or title == "":
            return BET_STATUS_PENDING
        elif "Cancel" in title:
            return BET_STATUS_CANCELLED
        else:
            return NA_VALUE

    def extract_status_players_holder_odds(self, cell):
        # <p id="Account_Transaction0">
        #   <span title="Ganados" class="sp icon x1919 won"></span>
        #   (live) Eysseric - Chazal (Partido) --&gt; Eysseric J.  / 1.65
        # </p>
        players = [NA_VALUE, NA_VALUE]
        holder = NA_VALUE
        odds = NA_VALUE
        pattern = re.compile(ur'(?:\(live\)\s+)?(.*?)\s+-\s+(.*?)\s+\(Partido\)\s+-->\s+(.*?)\s+/\s+(\d+\.\d+)', re.UNICODE)
        matched = re.match(pattern, cell.text)
        if matched != None:
            players = [matched.group(1), matched.group(2)]
            holder = matched.group(3) if not matched.group(3) == u'EMPATE' else " = ".join(players)
            odds = float(matched.group(4))
        status = self.extract_status(cell)
        return (status, players, holder, odds)

    def extract_profit(self, amount_info):
        pattern = re.compile(ur'(\d+[,|\.]\d+)', re.UNICODE)
        matched = re.match(pattern, amount_info)
        if matched != None:
            return float(matched.group(1).replace(',','.'))
        else:
            return NA_VALUE

    def get_transactions(self):
        results = []
        holders = []
        try:
            xpath = "//table[@class='user account']/tbody/tr"
            rows = self.driver.find_elements_by_xpath(xpath)
            for row in rows:
                cells = row.find_elements_by_xpath("./td")
                if len(cells) == 0:
                    continue

                bet = {}
                bet_date, bet_time = self.extract_date_time(cells[0].text)
                if bet_date == strftime(EVENT_DATE_FORMAT):
                    bet[TX_FIELD_NAME_DATE] = "%s %s" % (strftime(EVENT_DATE_FORMAT), bet_time)
                else:
                    break

                bet[TX_FIELD_NAME_STATUS], bet[TX_FIELD_NAME_PLAYERS], bet[TX_FIELD_NAME_HOLDER], bet[TX_FIELD_NAME_ODDS] = self.extract_status_players_holder_odds(cells[2])
                if bet[TX_FIELD_NAME_HOLDER] in holders:
                    continue

                credit = self.extract_profit(cells[3].text)
                debit = self.extract_profit(cells[4].text)
                if credit != NA_VALUE:
                    bet[TX_FIELD_NAME_PROFIT] = credit
                    bet[TX_FIELD_NAME_AMOUNT] = round(credit/bet[TX_FIELD_NAME_ODDS],2)
                elif debit != NA_VALUE:
                    bet[TX_FIELD_NAME_AMOUNT] = debit
                    bet[TX_FIELD_NAME_PROFIT] = -debit

                holders.append(bet[TX_FIELD_NAME_HOLDER])
                results.append(bet)
        except Exception, e:
            self.logger.error("Exception capturing executed bets for today")
            self.logger.exception(e)
        return results

    def get_balance(self):
        balance_text = self.driver.find_element_by_id('lblBalance').text # 87,13
        pattern = re.compile(ur'(\d+(\.|,)\d+)')
        matcher = re.search(pattern, balance_text)
        balance = None
        if not matcher is None:
            balance = float(matcher.group(0).replace(',', '.'))
        return balance
