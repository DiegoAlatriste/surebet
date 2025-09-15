import copy
import time
import datetime
import ast
from pymongo import MongoClient
from bson.objectid import ObjectId
from pprint import pformat, pprint
from bookmakeragent.log import get_logger_instance
from bookmakeragent.settings import MONGODB_INSTANCE


class BetAccountant():
    """
    MongoDB command line commands

    Inserts:
    {"betGroupId" : "1449696354892", "potentialYield" : 5.17, "profit" : -1.0, "timestamp" : "2015/12/09 22:25:48", "odds" : 9.00, "stake" : 1.0, "players" : [ "BAYER LEVERKUSEN", "BARCELONA" ], "finished" : false, "bookmaker" : "bet365", "sport" : "Football", "holder" : "BARCELONA", "event" : {} }
    db.bets.insert()

    Updates:
    db.bets.update({ "_id" : ObjectId("5602943195031f266f2ee718")}, {"$set": {"timestamp": "2015/09/23 12:56:12"}})
    db.bets.update({ "_id" : ObjectId("5650572a9346341264b4f255")}, {"$set": {"profit": -0.80, "finished": true}})
    db.bets.update({ "_id" : ObjectId("56435bf193463420f4ed5d08")}, {"$set": {"finished": true}})
    db.bets.update({ "_id" : ObjectId("563b8ce708c60ab228e0619d")}, {"$set": {"betGroupId": "1446742826240"}})

    Searches:
    db.bets.find({"profit": 0})
    db.bets.find({"sport": "Football"})
    db.bets.find({ "_id" : ObjectId("563b8ce708c60ab228e0619d")})

    Change timezone in Ubuntu:
    sudo dpkg-reconfigure tzdata

    Import backup into a <collection>:
    mongoimport --db <database> --collection <collection> --file <filename>

    Add new field in a collection:
    db[<collection_name>].find().forEach(function(bet){bet[<new_field>] = new Date(bet.timestamp); db[<collection_name>].save(bet);})

    """

    def __init__(self, bookmaker):
        self.client = MongoClient(MONGODB_INSTANCE, connect=False)
        self.db = self.client.projects
        self.collection = self.db["bets.%d" % datetime.datetime.now().year]
        self.bookmaker = bookmaker
        self.logger = get_logger_instance("accountant", self.bookmaker)

    def key_workaround(self, dict_value):
        new_dict = {}
        for key, value in dict_value.items():
            new_dict[key.replace(".", "")] = value
        return new_dict

    def create_documents(self, bet):
        documents = []
        players = bet['bets'][0]['event']['players']
        bookmaker = bet['bets'][0]['event']['bookmaker']
        sport = bet['bets'][0]['event']['sport']
        bet_group_id = bet['source']
        potential_yield = bet['yield']
        for bet_item in bet['bets']:
            document = {}
            document['betGroupId'] = bet_group_id
            document['timestamp'] = time.strftime('%Y/%m/%d %H:%M:%S')
            document['commitDateTime'] = datetime.datetime.now()
            document['bookmaker'] = bookmaker
            document['sport'] = sport
            document['finished'] = False
            document['stake'] = bet_item['amount']
            document['odds'] = bet_item['odds']
            document['profit'] = -bet_item['amount']
            document['potentialYield'] = potential_yield
            document['holder'] = bet_item['holder']
            # document['game'] = "%s vs %s" % (players[0], players[1])
            document['players'] = players
            event_info = copy.deepcopy(bet_item['event'])
            del event_info['players']
            del event_info['bookmaker']
            del event_info['sport']
            event_info['odds'] = self.key_workaround(event_info['odds'])
            document['event'] = event_info
            documents.append(document)

        return documents

    def persists(self, bet):
        try:
            bets = self.create_documents(bet)
            self.logger.debug("Saving bets for the following bet:")
            self.logger.debug(pformat(bet))
            self.logger.debug("Bet items contained in the previous one:")
            self.logger.debug(pformat(bets))
            self.collection.insert(bets)
            self.logger.info("Bet stored successfully")
        except Exception, e:
            self.logger.error("Failed to save in MongoDB the following bet:")
            self.logger.error(pformat(bet))
            self.logger.exception(e)

    def find_one(self):
        return self.collection.find_one()

    def registry_winnings(self, bet_id):
        bet = self.collection.find_one({'_id': ObjectId(bet_id)})
        key = bet['betGroupId']
        bet['profit'] = round(bet['stake'] * bet['odds'], 2)
        self.collection.save(bet)
        self.collection.update_many({'betGroupId': key}, {'$set': {'finished': True}})

    def fix_profit_calculation(self):
        profitable_bets = self.collection.find({'profit': {'$gt': 0}})
        for bet in profitable_bets:
            print("%s -> %s -> %.2f" % (bet["bookmaker"], bet["holder"], bet["profit"]))
            # bet["profit"] = round(bet["profit"]-bet["stake"], 2)
            # self.collection.save(bet)


def test():
    accountant = BetAccountant('bet365')
    accountant.fix_profit_calculation()

    bet = {u'action': u'bet', u'bets': [{u'amount': 6, u'event': {u'bookmaker': u'William Hill',
                                                                  u'competition': u'ATP Challenger Tour - Mosc\xfa,Ganadordel partido',
                                                                  u'event_start_time': u'2015/06/12 00:00',
                                                                  u'live': True,
                                                                  u'odds': {u'DANIEL MUNOZ DE LA NAVA': 1.72,
                                                                            u'MARCEL GRANOLLERS': 2},
                                                                  u'players': [u'MARCEL GRANOLLERS',
                                                                               u'DANIEL MUNOZ DE LA NAVA'],
                                                                  u'raw_names': [u'Marcel Granollers',
                                                                                 u'Daniel Mu\xf1oz de La Nava'],
                                                                  u'scores': [0, 0], u'sport': u'Tennis',
                                                                  u'suspended': False,
                                                                  u'timestamp': u'2015/06/12 12:42:02'},
                                         u'holder': u'DANIEL MUNOZ DE LA NAVA', u'odds': 1.95}],
           u'destination': 'Manager', u'source': u'1434105722429', u'yield': 9.32}
    bet = {u'action': u'bet', u'yield': 7.4, u'bets': [{u'amount': 3, u'event': {u'bookmaker': u'William Hill',
                                                                                 u'competition': u'ITF Tour - Serbia F7,Ganador del partido',
                                                                                 u'event_start_time': u'2015/07/30 00:00',
                                                                                 u'live': True,
                                                                                 u'odds': {u'MATEJ SABANOV': 3.4,
                                                                                           u'MIKI JANKOVIC': 1.3},
                                                                                 u'players': [u'MATEJ SABANOV',
                                                                                              u'MIKI JANKOVIC'],
                                                                                 u'raw_names': [u'Matej Sabanov',
                                                                                                u'Miki Jankovic'],
                                                                                 u'scores': [0, 0], u'sport': u'Tennis',
                                                                                 u'suspended': False,
                                                                                 u'timestamp': u'2015/07/30 12:05:29'},
                                                        u'holder': u'MATEJ SABANOV', u'odds': 3.4, 'profit': 10.2,
                                                        'response': 'OK'}], u'destination': 'Manager',
           u'source': u'1438250734756'}
    bet = {u'action': u'bet', u'yield': 7.4, u'bets': [{u'amount': 7,
                                                        u'event': {u'bookmaker': u'bet365', u'competition': u'NA',
                                                                   u'event_current_part': 1,
                                                                   u'event_start_time': u'2015/07/30 00:00',
                                                                   u'live': True, u'odds': {u'MATEJ SABANOV': 2.25,
                                                                                            u'MIKI JANKOVIC': 1.57},
                                                                   u'players': [u'MATEJ SABANOV', u'MIKI JANKOVIC'],
                                                                   u'raw_names': [u'Matej Sabanov', u'Miki Jankovic'],
                                                                   u'scores': [0, 0], u'sport': u'Tennis',
                                                                   u'suspended': False,
                                                                   u'timestamp': u'2015/07/30 12:05:28'},
                                                        u'holder': u'MIKI JANKOVIC', u'odds': 1.57, 'profit': 10.99,
                                                        'response': 'OK'}], u'destination': 'Manager',
           u'source': u'1438250734756'}
    bet = {u'action': u'bet', u'yield': 3.73, u'bets': [{u'amount': 5.05, u'event': {u'bookmaker': u'William Hill',
                                                                                     u'competition': u'ITF Tour - Austria F6,Ganador del partido',
                                                                                     u'event_current_part': 2,
                                                                                     u'event_start_time': u'2015/07/30 00:00',
                                                                                     u'live': True,
                                                                                     u'odds': {u'PETER NAGY': 1.7,
                                                                                               u'SEBASTIAN OFNER': 2.05},
                                                                                     u'players': [u'PETER NAGY',
                                                                                                  u'SEBASTIAN OFNER'],
                                                                                     u'raw_names': [u'Peter Nagy',
                                                                                                    u'Sebastian Ofner'],
                                                                                     u'scores': [0, 1],
                                                                                     u'sport': u'Tennis',
                                                                                     u'suspended': False,
                                                                                     u'timestamp': u'2015/07/30 15:14:06'},
                                                         u'holder': u'SEBASTIAN OFNER', u'odds': 2.05, 'profit': 10.35,
                                                         'response': 'OK'}], u'destination': 'Manager',
           u'source': '1438262051161'}
    bet = {u'action': u'bet', u'yield': 3.73, u'bets': [{u'amount': 4.95,
                                                         u'event': {u'bookmaker': u'Sportium', u'competition': u'NA',
                                                                    u'event_current_part': 1,
                                                                    u'event_start_time': u'2015/07/30 00:00',
                                                                    u'live': True, u'odds': {u'PETER NAGY': 2.1,
                                                                                             u'SEBASTIAN OFNER': 1.666},
                                                                    u'players': [u'PETER NAGY', u'SEBASTIAN OFNER'],
                                                                    u'raw_names': [u'Peter Nagy', u'Sebastian Ofner'],
                                                                    u'scores': [0, 1], u'sport': u'Tennis',
                                                                    u'suspended': False,
                                                                    u'timestamp': u'2015/07/30 15:14:06'},
                                                         u'holder': u'PETER NAGY', u'odds': 2.1, 'response': 'OK'}],
           u'destination': 'Manager', u'source': '1438262051161'}
    print("\nOriginal bet document")
    pprint(bet)
    saved_bet = accountant.create_documents(bet)
    pprint(saved_bet)
    accountant.persists(bet)
    saved_bet = accountant.find_one()
    print("\nNew bet document")
    pprint(saved_bet)
    accountant.registry_winnings('55bdebb5934634227c40d32a')

def generate_project_pipeline(fields, axis):
    """
    {"$project": {"month": { "$month": "$commitDateTime" }, "profit": "$profit", "bookmaker": "$bookmaker"}}
    {'$project': {'dayOfWeek': { '$dayOfWeek': '$commitDateTime' }}}
    :param fields:
    :param axis:
    :return:
    """
    items = []
    requires_project = False
    for column in axis:
        if 'time' in column:
            requires_project = True
            items.append("'%s': { '$%s': '$commitDateTime'}" % (column[5:], column[5:]))
        else:
            items.append("'%s': '$%s'" % (column, column))
    for field in fields:
        items.append("'%s': '$%s'" % (field, field))
    return None if not requires_project else "{'$project': {%s}}" % ", ".join(items)

def generate_groupby_pipeline(fields, axis):
    id_field = "'$%s'" % axis[0] if len(axis) == 1 else "{%s}" % ", ".join(["'{0}': '${0}'".format(item if "time" not in item else item[5:]) for item in axis])
    variables = ", ".join(["'%s': {'$sum': %s}" % (field, 1 if field == 'bets' else "'$%s'" % field) for field in fields])
    return "{'$group': {'_id': %s, %s}}" % (id_field, variables)

def generate_sort_pipeline(fields, axis):
    return "{'$sort':{'_id': 1}}"

def test_aggregates(fields, axis):
    """
    Variables  include numberOfBets, profit and stake
    Axis include time=month,time=weekday, bookmaker and sport
    :param variables: list of variables to be included in the response
    :param axis: variables by which records are grouped
    :return:
    """
    accountant = BetAccountant('bet365')
    pipeline_list = []
    project = generate_project_pipeline(fields, axis)
    if project:
        pipeline_list.append(project)
    group_by = generate_groupby_pipeline(fields, axis)
    if group_by:
        pipeline_list.append(group_by)
    order_by = generate_sort_pipeline(fields, axis)
    if order_by:
        pipeline_list.append(order_by)
    pipeline_str = "[%s]" % ",".join(pipeline_list)

    print("Pipeline list")
    pprint(pipeline_list)
    print("Pipeline string: %s" % pipeline_str)

    pipeline = ast.literal_eval(pipeline_str)
    print("Results:")
    for record in accountant.collection.aggregate(pipeline):
        pprint(record)


if __name__ == "__main__":
    fields = ['bets', 'profit', 'stake']
    axis = ['bookmaker', 'time.month', 'sport']
    test_aggregates(fields, axis)
