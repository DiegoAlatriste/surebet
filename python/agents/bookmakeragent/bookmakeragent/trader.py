import json
from threading import Thread
from threading import Timer
from threading import RLock
from pprint import pformat
from redis import StrictRedis
from time import time
from bookmakeragent.log import get_logger_instance
from bookmakeragent.accountant import BetAccountant
from bookmakeragent.settings import *
from bookmakeragent.factory import AgentFactory
from bookmakeragent.error_manager import *

class State():

    def __init__(self, action=ACTION_START, holder=None, page=None):
        self.action = action
        self.holder = holder
        self.page = page

    def __str__(self):
        return "{'action': '%s', 'holder': '%s', 'page': '%s'}" % (self.action,
                                                                   self.holder,
                                                                   self.page)

    def is_idle(self):
        return (self.action == ACTION_IDLE) and (not self.page == "logout")

    def is_action_valid(self, action):
        valid = False
        if action in ALLOWED_ACTIONS:
            if action == ACTION_PREPARE:
                valid = (self.action == ACTION_IDLE)
            elif action == ACTION_BET:
                valid = (self.action == ACTION_PREPARE)
            elif action == ACTION_CANCEL:
                valid = (self.action == ACTION_PREPARE)
            elif action == ACTION_QUIT or action == ACTION_RESET or action == ACTION_GET_BALANCE:
                # valid = (self.action == ACTION_IDLE)
                valid = True
            elif action in  [ACTION_REFRESH, ACTION_GET_TRANSACTION_LIST, ACTION_CHECK, ACTION_SELECT_SPORT]:
                valid = (self.action == ACTION_IDLE)
        return valid


#class BetTrader(Thread):
class BetTrader():

    def __init__(self, args):
        #Thread.__init__(self)
        factory = AgentFactory()
        parameters = None if len(args) == 1 else args[1:]
        self.settings, self.bookmaker, self.sport, self.webagent, self.spider = factory.getInstance(parameters)
        self.spider_thread = None
        self.lock = RLock()
        self.state = State()
        self.logger = get_logger_instance("trader", self.bookmaker)
        self._init_channel_connection()
        self._init_web_agent()
        self.accountant = BetAccountant(self.bookmaker)

    def _init_channel_connection(self):
        self.redis = StrictRedis(host=REDIS_INSTANCE['ip'], port=REDIS_INSTANCE['port'], db=REDIS_INSTANCE['database'])
        self.pubsub = self.redis.pubsub()
        self.pubsub.subscribe(TRADER_CHANNEL)

    def _init_web_agent(self):
        self.webagent.start()
        self.connect()
        self.logger.info("Agent for <%s> ready to process requests..." % self.bookmaker)

    def connect(self):
        try:
            self.login()
            self.go_live_events()
            self.webagent.select_sport()
        except Exception, e:
            self.logger.warn("Error starting the Selenium agent")
            self.logger.exception(e)
        finally:
            self.state.action = ACTION_IDLE

    def stop(self):
        try:
            self.spider_thread.cancel()
            self.spider_thread.join()
            if self.spider_thread.isAlive():
                self.logger.info("Spider thread is still alive for %s" % self.bookmaker)
                self.logger.info("Second attempt to cancel the spider thread for %s" % self.bookmaker)
                self.spider_thread.cancel()
            else:
                self.logger.info("Spider thread is no more alive for %s" % self.bookmaker)
            if self.spider_thread.finished:
                self.logger.info("Spider thread is finished for %s" % self.bookmaker)
            self.logger.info("Canceled spider thread")
        except Exception, e:
            self.logger.warning("Error while stopping the spider thread")
        self.pubsub.unsubscribe()
        self.logger.info("Instance <%s> unsubscribed and finished" % self.bookmaker)

        self.lock.acquire()
        try:
            self.webagent.logout()
            self.logger.info("Logging out")
            self.webagent.close()
            self.logger.info("Web agent closed")
        except Exception, e:
            self.logger.info("Error in logging out and closing the browser")
            self.logger.exception(e)
        self.lock.release()

    # def run(self):
    def start(self):
        for item in self.pubsub.listen():
            self.on_message(item)

    def subscribe_callback(self):
        self.logger.info("Subscribe correctly to Redis channel")
        self.logger.info("Trying to scrape data for the first time...")
        self.scrape()

    def on_message(self, item):
        try:
            message_type = item['type']
            if message_type == 'subscribe':
                self.subscribe_callback()
            elif message_type == 'message':
                message = json.loads(item['data'])
                destination = message['destination']
                if destination == self.bookmaker or destination == "*":
                    if 'action' in message:
                        if message['action'] in ALLOWED_ACTIONS:
                            self.perform_action(message)
                        else:
                            self.send_error_message("Unknown action <%s> in message" % (message['action']), message)
                    else:
                        self.send_error_message("'action' entry not found in message", message)
                else:
                    self.logger.debug("Message for <%s> ignored by <%s>" % (destination, self.bookmaker))
        except Exception, e:
            self.logger.error("An exception has been thrown in <on_message> caused by...")
            self.logger.error(pformat(item))
            self.logger.exception(e)

    def send_message(self, message):
        try:
            self.logger.info("Sending response to the manager...")
            message["destination"] = "Manager"
            self.logger.debug(pformat(message))
            self.redis.publish(TRADER_CHANNEL, str(json.JSONEncoder().encode(dict(message))))
        except Exception, e:
            self.logger.exception(e)
            raise MessageError("Message to the channel <%s> not sent. Content <%s>" % (TRADER_CHANNEL, message))

    def send_success_message(self, message):
        if "bets" in message:
            for bet in message["bets"]:
                bet["response"] = "OK"
        else:
            message["response"] = "OK"
        self.send_message(message)

    def send_error_message(self, content, message):
        if "bets" in message:
            for bet in message["bets"]:
                bet["response"] = "error"
                bet["error"] = content
        else:
            message["response"] = "error"
            message["error"] = content
        self.send_message(message)

    def perform_action(self, message):
        action = message['action']
        if not self.state.is_action_valid(action):
            self.send_error_message("Action requested <%s> not valid for the current state <%s>" % (action, self.state),
                                    message)
        else:
            t0 = time()
            self.lock.acquire()
            if action == ACTION_PREPARE:
                self.prepare_bet(message)
            elif action == ACTION_BET:
                self.bet(message)
            elif action == ACTION_CANCEL:
                self.cancel_bet(message)
            elif action == ACTION_QUIT:
                self.stop()
            elif action == ACTION_RESET:
                self.reset()
            elif action == ACTION_GET_BALANCE:
                self.get_balance()
            elif action == ACTION_REFRESH:
                self.refresh()
            elif action == ACTION_CHECK:
                self.check()
            elif action == ACTION_GET_TRANSACTION_LIST:
                self.get_transaction_list()
            elif action == ACTION_SELECT_SPORT:
                self.select_sport(message)
            self.lock.release()
            self.logger.info("Action <%s> completed in <%0.1f> ms." % (action, round((time()-t0)*1000)))

    def manage_spider_thread(self):
        if self.spider_thread:
            self.spider_thread.cancel()
        self.spider_thread = Timer(self.settings['scraping_period'], self.scrape)
        self.spider_thread.start()

    def scrape(self):
        self.lock.acquire()
        try:
            if self.state.is_idle():
                self.logger.debug("\tScraping data...")
                current_url = self.webagent.get_current_url()

                t = Thread(name='capturing_html', target=self.webagent.get_html)
                t.start()
                t.join(1)

                html = self.webagent.get_current_html()
                self.spider.scrape(html, current_url)
            else:
                self.logger.warn("Agent in the middle of a transaction. Scraping is not possible right now...")
        except Exception, e:
            self.logger.error("Error scraping data. Retrying in a few seconds...")
            self.logger.exception(e)
        self.lock.release()

        self.manage_spider_thread()

    def login(self):
        self.lock.acquire()
        try:
            t0 = time()
            self.state.page = "login"
            self.webagent.login()
            self.logger.info("Login completed in <%0.1f> ms." % round((time()-t0)*1000))
        except Exception, e:
            self.logger.error("Error logging in the user")
            self.logger.exception(e)
        self.lock.release()

    def go_home(self):
        self.lock.acquire()
        try:
            self.state.page = "home"
            self.webagent.go_home()
        except Exception, e:
            self.logger.error("Error going home page")
            self.logger.exception(e)
        self.lock.release()

    def go_live_events(self):
        self.lock.acquire()
        try:
            self.state.page = "live"
            self.webagent.go_live_events()
        except Exception, e:
            self.logger.error("Error going live events page")
            self.logger.exception(e)
        self.lock.release()

    def select_sport(self, message):
        self.logger.info("Changing sport...")
        response = {'action': ACTION_SELECT_SPORT, 'bookmaker': self.bookmaker, 'options' : message['options']}
        try:
            self.state.action = ACTION_SELECT_SPORT
            new_sport = message["options"]["sport"] if "options" in message and "sport" in message["options"] else None
            self.logger.info("Sport change from %s to %s" % (self.sport, new_sport))
            self.webagent.select_sport(sport=new_sport)
            self.send_success_message(response)
            self.sport = new_sport
            self.spider.sport = new_sport
        except Exception, e:
            self.logger.error("Error changing the sport")
            self.logger.exception(e)
            self.send_error_message("An error <%s> has been thrown executing method <select_sport>" % e.message, response)
        finally:
            self.state.action = ACTION_IDLE

    def refresh(self):
        self.logger.info("Refreshing page...")
        try:
            self.state.action = ACTION_REFRESH
            self.webagent.refresh()
        except Exception, e:
            self.logger.error("Error refreshing page")
            self.logger.exception(e)
        finally:
            self.state.action = ACTION_IDLE

    def reset(self):
        self.logger.info("Resetting...")
        self.logger.info("Current agent state: %s" % self.state)
        self.state.action = ACTION_IDLE
        self.logger.info("New agent state: %s" % self.state)

    def check(self):
        self.logger.info("Checking session status...")
        try:
            self.state.action = ACTION_CHECK
            if self.webagent.is_disconnected():
                self.connect()
        except Exception, e:
            self.logger.error("Error refreshing page")
            self.logger.exception(e)
        finally:
            self.state.action = ACTION_IDLE

    def prepare_bet(self, bet):
        self.logger.info("Preparing bet...")
        try:
            self.logger.debug(pformat(bet))
            self.state.action = ACTION_PREPARE
            updated_bet = self.webagent.prepare_bet(bet)
            self.send_success_message(updated_bet)
        except MessageError:
            pass
        except Exception, e:
            self.send_error_message("An error <%s> has been thrown executing method <prepare_bet>" % e.message, bet)
            self.state.action = ACTION_IDLE
            self.logger.exception(e)

    def bet(self, bet):
        self.logger.info("Betting...")
        try:
            self.logger.debug(pformat(bet))
            self.state.action = ACTION_BET
            updated_bet = self.webagent.bet(bet)
            self.send_success_message(updated_bet)
            self.accountant.persists(updated_bet)
        except MessageError:
            pass
        except Exception, e:
            self.send_error_message("An error <%s> has been thrown executing method <bet>" % e.message, bet)
            self.logger.exception(e)

        self.state.action = ACTION_IDLE

    def cancel_bet(self, bet):
        self.logger.info("Cancelling bet...")
        try:
            self.logger.debug(pformat(bet))
            self.state.action = ACTION_CANCEL
            self.webagent.cancel_bet(bet)
            self.send_success_message(bet)
        except MessageError:
            pass
        except Exception, e:
            self.send_error_message("An error <%s> has been thrown executing method <cancel_bet>" % e.message, bet)
            self.logger.exception(e)

        self.state.action = ACTION_IDLE

    def get_balance(self):
        self.logger.info("Getting balance...")
        response = {'action': ACTION_GET_BALANCE, 'bookmaker': self.bookmaker}
        try:
            self.state.action = ACTION_GET_BALANCE
            balance = self.webagent.get_balance()
            response['balance'] = balance
            self.send_success_message(response)
        except Exception, e:
            self.send_error_message("An error <%s> has been thrown executing method <get_balance>" % e.message, response)
            self.logger.exception(e)
        self.state.action = ACTION_IDLE

    def get_transaction_list(self):
        """
        Transaction definition:
        status: {'pending', 'finished', 'cancel'}
        players: [Player Home, Player Away]
        holder: Player name
        odds: float
        amount: float
        profit: float
        date: datetime formatted as string
        :return:
        """
        self.logger.info("Getting transaction list...")
        response = {'action': ACTION_GET_TRANSACTION_LIST, 'bookmaker': self.bookmaker}
        try:
            self.state.action = ACTION_GET_TRANSACTION_LIST
            transactions = self.webagent.get_transaction_list()
            response['transactions'] = transactions
            self.send_success_message(response)
        except Exception, e:
            self.send_error_message("An error <%s> has been thrown executing method <get_transaction_list>" % e.message, response)
            self.logger.exception(e)
        finally:
            self.state.action = ACTION_IDLE
            try:
                self.go_live_events()
                self.webagent.select_sport()
            except Exception, e:
                self.logger.warn("Error doing go_live_events or select_sport. Manual intervention required")
