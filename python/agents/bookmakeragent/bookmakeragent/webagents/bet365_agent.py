import copy
import re
from time import strftime

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from bookmakeragent.webagents import SeleniumAgent
from bookmakeragent.settings import *


class Bet365Agent(SeleniumAgent):

    def __init__(self, *args, **kwargs):
        SeleniumAgent.__init__(self, *args, **kwargs)

    def login(self):
        self.logger.info("Logging in at <%s>" % self.name)
        xpath = "//div[starts-with(@class, 'hm-WideHeaderPod_Login')]"
        login = WebDriverWait(self.driver, 10, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
        login.click()
        modal_login_window = self.driver.find_element_by_id("LogInPopUp")
        username = modal_login_window.find_element_by_name("username")
        password = modal_login_window.find_element_by_name("password")
        submit = modal_login_window.find_element_by_id("LogInPopUpBttn")
        username.send_keys(self.settings["username"])
        password.send_keys(self.settings["password"])
        submit.click()

        accept = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.ID, "LogInContinue")))
        # accept = self.driver.find_element_by_id("LogInContinue")
        accept.click()

    def logout(self):
        self.logger.info("Logging out at <%s>" % self.name)
        if not self.is_disconnected():
            self.show_menu()
            logout = self.driver.find_element_by_xpath("//div[starts-with(@class, 'mmmm-MembersLinkRow') and text()='Salir']")
            logout.click()
        else:
            self.logger.info("Already disconnected")

    def is_disconnected(self):
        self.logger.info("Checking connection status at <%s>" % self.name)
        disconnected = False
        try:
            WebDriverWait(self.driver, 1, poll_frequency=0.1).until(EC.visibility_of_element_located((By.CLASS_NAME, "login")))
            disconnected = True
        except:
            pass
        return disconnected

    def go_live_events(self):
        self.logger.info("Going live events section at <%s>" % self.name)
        live_events = self.driver.find_element_by_link_text("Directo")
        live_events.click()
        # check if live has been launched
        li_element = live_events.find_element_by_xpath("..")
        while (not li_element.get_attribute("class") == "On"):
            live_events = self.driver.find_element_by_link_text("Directo")
            live_events.click()
            li_element = live_events.find_element_by_xpath("..")
            self.logger.debug("Parent class name: %s" % li_element.get_attribute("class"))

    def move_scroll_up(self, retry=False):
        try:
            # ipo-MobileOverview MobileOverviewContainer
            xpath = "//div[starts-with(@class, 'ipo-MobileOverview')]"
            WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            self.logger.info("Already in the live events sections. Scrolling the page up")
            script = 'var container = document.getElementsByClassName("ipo-MobileOverview ");'
            script += 'container[0].scrollTop = 0;'
            self.driver.execute_script(script)
        except Exception, e:
            if retry:
                self.logger.warning("Error scrolling window up. Retrying...")
                self.go_live_events()
            else:
                self.logger.error("Error scrolling window up.")
                self.logger.exception(e)

    def select_sport_impl(self, sport):
        selected = False
        attempts = 0
        while (not selected) and (attempts < 3):
            try:
                self.move_scroll_up(retry=True)
                xpath =  "//nav[@class='ipo-Overview_SportNavContainer']/div/div"
                xpath += "/h4[@class='ipo-Classification_Name' and text()='%s']" % self.settings["sports"][sport]
                sport_link = self.driver.find_element_by_xpath(xpath)
                sport_link.click()
                selected = True
            except Exception, e:
                self.logger.warn("Error selecting sport <%s>" % sport)
                self.logger.info("Trying after refreshing the page")
                self.driver.refresh()
                attempts += 1

    def select_holders(self, bet):
        """
        ElementNotVisibleException: Message: Element is not currently visible and so may  not be interacted with
        holder.click()
        """
        self.move_scroll_up()
        holder_indexes = self.get_holder_indexes(bet)
        first_player = bet["bets"][0]["event"]["raw_names"][0]
        xpath = "//span[@class='ipo-Fixture_Truncator' and text()=\"%s\"]/../../../../div/div/span[@class='ipo-Participant_OppOdds ']" % first_player
        holders = self.driver.find_elements_by_xpath(xpath)
        self.check_holders(holders, holder_indexes)
        count = 0
        number_bets = len(holder_indexes)
        for idx in holder_indexes:
            holder = holders[idx]
            holder.click()
            count += 1
            if number_bets > 1 and count < number_bets:
                bet_pop_up = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.ID, "BetSlipCloseIcon")))
                bet_pop_up.click()
        if number_bets > 1:
            self.driver.set_window_size(800, 600) # To force the bet slip to be shown
            bet_link = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.ID, "betslipBarContent")))
            bet_link.click()
            self.driver.maximize_window()

    def build_xpath_to_introduce_bet(self, holder_name):
        """
        <div class="selectionRow">
            <div class="restrictedMultiple"></div>
            <div class="removeColumn"><a href="javascript:void(0);" class="remove"></a></div>
            <div class="selection">
                <div class="selectionDescription">Marius Copil</div>
                <div class="fullSlipMode">Ganador del encuentro</div>
                <div class="fullSlipMode">Marius Copil v Norbert Gombos</div>
            </div>
            <div class="odds">1.75</div>
            <div class="stake">
                <input data-inp-type="sngstk" class="stk" value="" placeholder="Imp." type="number">
                <div class="stakeToReturn">Ganancias<span>&nbsp;0,00</span></div>
            </div>
        </div>
        """
        if not "/" in holder_name:
            xpath = "//div[@class='selectionRow']/div[@class='selection']"
            xpath += "/div[@class='selectionDescription' and text()=\"%s\"]" % holder_name
            xpath += "/../../div[@class='stake']/input[@class='stk']"
            return xpath
        else:
            holders = holder_name.split("/")
            xpath = "//div[@class='selectionRow']/div[@class='selection']"
            xpath += "/div[@class='selectionDescription']/text()[starts-with(.,\"%s/\")]" % holders[0]
            xpath += "/../../../div[@class='stake']/input[@class='stk']"
            return xpath

    def build_xpath_to_capture_info(self, holder_name):
        if not "/" in holder_name:
            xpath = "//div[@class='selectionRow']/div[@class='selection']"
            xpath += "/div[@class='selectionDescription' and text()=\"%s\"]" % holder_name
            xpath += "/../../div[@class='odds']"
            return xpath
        else:
            holders = holder_name.split("/")
            xpath = "//div[@class='selectionRow']/div[@class='selection']"
            xpath += "/div[@class='selectionDescription']/text()[starts-with(.,\"%s/\")]" % holders[0]
            xpath += "/../../../div[@class='odds']"
            return xpath

    def build_xpath_to_capture_commit_info(self, holder_name):
        if not "/" in holder_name:
            xpath = "//div[@class='selectionRow']"
            xpath += "/div[@class='selectionDescription' and contains(text(),\"%s\")]" % holder_name
            xpath += "/div[@class='odds']"
            return xpath
        else:
            holders = holder_name.split("/")
            xpath = "//div[@class='selectionRow']"
            xpath += "/div[@class='selectionDescription']/text()[starts-with(.,\"%s/\")]" % holders[0]
            xpath += "/../../div[@class='odds']"
            return xpath

    def introduce_bet(self, bet):
        bets = bet["bets"]
        if len(bets) > 1:
            self.force_to_show_bet_slip()

        for bet_item in bets:
            amount = "{0:.2f}".format(bet_item["amount"])
            amount = amount.replace(".", ",")
            holder = self.get_holder_name(bet_item)
            xpath = self.build_xpath_to_introduce_bet(holder)
            try:
                stake_element = WebDriverWait(self.driver, 5, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
                # stake_element = self.driver.find_element_by_xpath(xpath)
                stake_element.send_keys(amount)
                stake_element.send_keys("\t")
            except TimeoutException, e:
                xpath = "//div[@class='selectionRow']/div[@class='selection']/div[@class='selectionDescription']"
                holder_element = WebDriverWait(self.driver, 1, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
                if not holder == holder_element.text:
                    raise StandardError("Holder required <%s> doesnt match holder shown <%s>" % (holder, holder_element.text))
                else:
                    raise e
            except Exception, e:
                raise e

    def capture_bet_info(self, bet):
        updated_bets = copy.deepcopy(bet)
        bets = updated_bets["bets"]
        try:
            for bet_item in bets:
                holder = self.get_holder_name(bet_item)
                xpath = self.build_xpath_to_capture_info(holder)
                odds_element = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
                odds_text = odds_element.text
                # odds_text = self.driver.find_element_by_xpath(xpath).text
                odds = float(odds_text) if not odds_text is None else None
                profit = round(odds * bet_item["amount"], 2) if not odds is None else None
                bet_item["odds"] = odds
                bet_item["profit"] = profit
        except Exception, e:
            self.logger.error("Exception capturing bet info")
            self.logger.exception(e)
        return updated_bets

    def do_bet(self, bet):
        try:
            xpath = "//form[@id='BetSlipForm']/div[@id='bsDiv']/ul/li[@class='footer']"
            xpath += "/a[not(contains(@class,'hidden'))]/button"
            button = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            if 'Apostar' in button.text:
                button.click()
                self.logger.debug("<Apostar> button has been clicked")
            elif 'Aceptar' in button.text:
                self.logger.debug("Odds might be changed during bet process. Searching updated odds...")
                xpath = "//form[@id='BetSlipForm']/div[@id='bsDiv']/ul/li"
                xpath += "/ul/li[contains(@class,'oddsChange')]/div/div[@class='stake']/div/span"
                profit_element = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
                profit_text = profit_element.text
                # profit_text = self.driver.find_element_by_xpath(xpath).text
                self.logger.debug("Profit text is before: <%s>" % profit_text)
                profit_text = profit_text.strip().replace(',', '.')
                self.logger.debug("Profit text is after : <%s>" % profit_text)
                profit = float(profit_text) if not profit_text is None else 0
                if profit >= STAKE_AMOUNT:
                    self.logger.debug("Still profitable bet")
                    button.click()
                    self.logger.debug("<Aceptar> button has been clicked")
                    xpath = "//form[@id='BetSlipForm']/div[@id='bsDiv']/ul/li[@class='footer']"
                    xpath += "/a/button[contains(text()[last()],'Apostar')]"
                    button = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
                    button.click()
                    self.logger.debug("<Apostar> button has been clicked")
                else:
                    raise StandardError("Bet is not profitable anymore. Manual intervention required")
            else:
                self.logger.error("The button text is <%s>. Exception is going to be thrown" % button.text)
                raise StandardError("Not controlled option")
        except StandardError as inst:
            self.logger.error("StandardError catch <%s>" % inst)
            self.logger.exception(inst)
            raise
        except Exception, e:
            self.logger.exception(e)
            raise StandardError("Bet seems suspended. Manual intervention required")

    def extract_odds(self, text):
        pattern = re.compile(ur'(\d+(\.|,)\d+)')
        matcher = re.search(pattern, text)
        odds = None
        if not matcher is None:
            odds = float(matcher.group(0).replace(',', '.'))
        return odds

    def capture_commit_info(self, bet):
        updated_bets = copy.deepcopy(bet)
        bets = updated_bets["bets"]
        try:
            for bet_item in bets:
                holder = self.get_holder_name(bet_item)
                xpath = self.build_xpath_to_capture_commit_info(holder)
                #odds_text = self.driver.find_element_by_xpath(xpath).text
                odds_element = WebDriverWait(self.driver, 15, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
                odds_text = odds_element.text
                odds = self.extract_odds(odds_text)
                profit = round(odds * bet_item["amount"], 2) if not odds is None else None
                bet_item["odds"] = odds
                bet_item["profit"] = profit

            xpath = "//div[@id='betslipContainer']/form/div[@id='bsDiv']/ul/li[@class='footerLinks']"
            xpath += "/a/button[text()='Continuar']"
            continue_btn = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            # continue_btn = self.driver.find_element_by_xpath(xpath)
            continue_btn.click()
            self.logger.debug('<Continuar> button found and clicked')
        except Exception, e:
            self.logger.error("Exception capturing bet info")
            self.logger.exception(e)
        return updated_bets

    def force_to_show_bet_slip(self):
        try:
            xpath = "//div[@id='betslipContainer']"
            WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            self.logger.debug("Bet slip already shown")
        except Exception, e:
            xpath = "//div[@id='betslipBarContent']"
            bar = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
            bar.click()
            self.logger.debug("Bet slip forced to be shown")

    def cancel_bet(self, bet):
        self.force_to_show_bet_slip()
        xpath = "//li[@class='betslipHeader']/a[@class='removeAll']"
        cancel = WebDriverWait(self.driver, 2, poll_frequency=0.1).until(EC.visibility_of_element_located((By.XPATH, xpath)))
        # cancel = self.driver.find_element_by_xpath("//li[@class='betslipHeader']/a[@class='removeAll']")
        cancel.click()

    def show_menu(self):
        xpath = "//div[starts-with(@class, 'hm-WideHeaderPod_UserInfo')]/div[starts-with(@class, 'hm-WideHeaderPod_Icon')]"
        menu = self.driver.find_element_by_xpath(xpath)
        menu.click()

    def get_transaction_list(self):
        self.show_menu()
        history = self.driver.find_element_by_xpath("//div[starts-with(@class, 'mmmm-MembersLinkRow') and text()='Historial']")
        history.click()

        results = []
        pending = self.get_pending_transactions()
        finished = self.get_finished_transaction()
        if len(pending) > 0:
            self.logger.info("Found %d pending transactions" % len(pending))
            results.extend(pending)
        if len(finished) > 0:
            self.logger.info("Found %d finished transactions" % len(finished))
            results.extend(finished)

        # Go back
        try:
            self.driver.get(self.start_url)
            self.go_live_events()
            self.select_sport()
        except:
            self.logger.error("Error going back to sport pages")

        return results

    def select_option(self, option_text):
        bet_type_select = Select(self.driver.find_element_by_xpath("//select[@class='fd histDDL']"))
        found = False
        for option in bet_type_select.options:
            if option.text == option_text:
                bet_type_select.select_by_visible_text(option.text)
                found = True
                break
        if not found:
            self.logger.warning("Bet type option fot found <%s>" % option_text)
        else:
            show_button = self.driver.find_element_by_xpath("//a[@class='btn btnGo']")
            show_button.click()

    def extract_date_time(self, date_info):
        # 1 15/06/2015 13:00:04 (date)
        pattern = re.compile(ur'(\d+)/(\d+)/(\d+)\s+(\d+:\d+)', re.UNICODE)
        matched = re.match(pattern, date_info)
        bet_date = NA_VALUE
        bet_time = NA_VALUE
        if matched != None:
            bet_date = "%s/%s/%s" % (matched.group(3), matched.group(2), matched.group(1))
            bet_time = matched.group(4)
        return (bet_date, bet_time)

    def extract_holder_odds(self, bet_info):
        # 0 Natalia Vikhlyantseva&nbsp;@&nbsp;1.57 (holder @ odds)
        pattern = re.compile(ur'(.*?)\s+@\s+(\d+\.\d+)', re.UNICODE)
        matched = re.match(pattern, bet_info)
        holder = NA_VALUE
        odds = NA_VALUE
        if matched != None:
            holder = matched.group(1)
            odds = float(matched.group(2))
        return (holder, odds)

    def extract_amount(self, date_info):
        # 2 7,00 (amount)
        # 3 11,00 (profit)
        pattern = re.compile(ur'(\d+[\.|,]\d+)', re.UNICODE)
        matched = re.match(pattern, date_info)
        amount = NA_VALUE
        if matched != None:
            amount = float(matched.group(1).replace(',','.'))
        return amount

    def extract_bet(self, bet_element, bet_type):
        bet = {}
        cells = bet_element.find_elements_by_tag_name("td")
        bet[TX_FIELD_NAME_STATUS] = bet_type
        bet[TX_FIELD_NAME_PLAYERS] = [NA_VALUE, NA_VALUE]
        bet_date, bet_time = self.extract_date_time(cells[1].text)
        if bet_date == strftime(EVENT_DATE_FORMAT):
            bet[TX_FIELD_NAME_DATE] = "%s %s" % (strftime(EVENT_DATE_FORMAT), bet_time)
        else:
            return {}
        bet[TX_FIELD_NAME_HOLDER], bet[TX_FIELD_NAME_ODDS] = self.extract_holder_odds(cells[0].text)
        bet[TX_FIELD_NAME_AMOUNT] = self.extract_amount(cells[2].text)
        profit = self.extract_amount(cells[3].text)
        bet[TX_FIELD_NAME_PROFIT] = profit if profit > 0 else -bet[TX_FIELD_NAME_AMOUNT]
        return bet

    def get_transactions(self, description):
        results = []
        try:
            self.select_option(description)
            bets = self.driver.find_elements_by_class_name('betResultsRow')
            bet_type = BET_STATUS_PENDING if "pendientes" in description else BET_STATUS_FINISHED
            for bet in bets:
                bet_extracted = self.extract_bet(bet, bet_type)
                if bet_extracted[TX_FIELD_NAME_AMOUNT] == bet_extracted[TX_FIELD_NAME_PROFIT]:
                    bet_extracted[TX_FIELD_NAME_STATUS] = BET_STATUS_CANCELLED
                if len(bet_extracted) == 0:
                    break
                else:
                    results.append(bet_extracted)
        except:
            """
            <div id="error">
                <span id="ctl00_main_SportsHistorySearchControl_lblError" class="error">No existen datos consistentes con este criterio. Modifique su criterio, por favor.</span>
            </div>
            """
            self.logger.warning("No available bets under option <%s> for today" % description)
        return results

    def get_pending_transactions(self):
        return self.get_transactions("Apuestas en Deportes pendientes")

    def get_finished_transaction(self):
        return self.get_transactions("Apuestas en Deportes determinadas")

    def get_balance(self):
        xpath = "//div[starts-with(@class, 'hm-WideHeaderPod_UserBalance')]"
        balance_text = self.driver.find_element_by_xpath(xpath).text # 172,30 EUR
        pattern = re.compile(ur'(\d+(\.|,)\d+)')
        matcher = re.search(pattern, balance_text)
        balance = None
        if not matcher is None:
            balance = float(matcher.group(0).replace(',', '.'))
        return balance
