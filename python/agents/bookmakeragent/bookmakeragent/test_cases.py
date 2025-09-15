# coding=utf-8
import logging

BET_FOOTBALL_SINGLE_TEMPLATE = '{"action":"%s","source":"1432322548939","destination":"%s","yield":16.13,"bets":[{"amount": 1,"holder":"%s","odds": 2.40,"event": {"bookmaker":"%s","players": ["%s","%s"],"raw_names": ["%s","%s"],"sport":"%s", "odds":{"%s": 1, "Draw":3, "%s":2}}}]}'
BET_FOOTBALL_DOUBLE_TEMPLATE = '{"action":"%s","source":"1432322548939","destination":"%s","yield":16.13,"bets":[{"amount": 1,"holder":"%s","odds": 2.40,"event": {"bookmaker":"%s","players": ["%s","%s"],"raw_names": ["%s","%s"],"sport":"%s", "odds":{"%s": 1, "Draw":3, "%s":2}}},{"amount": 0.95,"holder":"%s","odds": 2.40,"event": {"bookmaker":"%s","players": ["%s","%s"],"raw_names": ["%s","%s"],"sport":"%s", "odds":{"%s": 1, "Draw":3, "%s":2}}}]}'
BET_TENNIS_TEMPLATE = '{"action":"%s","source":"1432322548939","destination":"%s","yield":1.13,"bets":[{"amount": 1,"holder":"%s","odds": 1.04,"event": {"bookmaker":"%s","players": ["%s","%s"],"raw_names": ["%s","%s"],"sport":"%s", "odds":{"%s": 1,"%s":2}}}]}'
QUIT_MESSAGE = '{"action": "quit", "destination": "*"}'

# Football -------------------------------------------------------------------------------------------------------------
# "Hull","Manchester United"
# "HULL","MANCHESTER UNITED"
# {"action":"prepare","source":"1432322548939","destination":"bet365","yield":16.13,"bets":[{"amount": 1.95,"holder":"HULL","odds": 2.40,"event": {"bookmaker":"bet365","players": ["HULL","MANCHESTER UNITED"],"raw_names": ["Hull","Manchester United"],"sport":"Football", "odds":{"HULL": 1, "Draw":3, "MANCHESTER UNITED":2}}}]}
# {"action":"cancel","source":"1432322548939","destination":"bet365","yield":16.13,"bets":[{"amount": 1.95,"holder":"HULL","odds": 2.40,"event": {"bookmaker":"bet365","players": ["HULL","MANCHESTER UNITED"],"raw_names": ["Hull","Manchester United"],"sport":"Football", "odds":{"HULL": 1, "Draw":3, "MANCHESTER UNITED":2}}}]}
# {"action":"prepare","source":"1432322548939","destination":"bet365","yield":16.13,"bets":[{"amount": 1.75,"holder":"HULL","odds": 2.40,"event": {"bookmaker":"bet365","players": ["HULL","MANCHESTER UNITED"],"raw_names": ["Hull","Manchester United"],"sport":"Football", "odds":{"HULL": 1, "Draw":3, "MANCHESTER UNITED":2}}},{"amount": 0.95,"holder":"Draw","odds": 2.40,"event": {"bookmaker":"bet365","players": ["HULL","MANCHESTER UNITED"],"raw_names": ["Hull","Manchester United"],"sport":"Football", "odds":{"HULL": 1, "Draw":3, "MANCHESTER UNITED":2}}}]}
# {"action":"cancel","source":"1432322548939","destination":"bet365","yield":16.13,"bets":[{"amount": 1.75,"holder":"HULL","odds": 2.40,"event": {"bookmaker":"bet365","players": ["HULL","MANCHESTER UNITED"],"raw_names": ["Hull","Manchester United"],"sport":"Football", "odds":{"HULL": 1, "Draw":3, "MANCHESTER UNITED":2}}},{"amount": 0.95,"holder":"Draw","odds": 2.40,"event": {"bookmaker":"bet365","players": ["HULL","MANCHESTER UNITED"],"raw_names": ["Hull","Manchester United"],"sport":"Football", "odds":{"HULL": 1, "Draw":3, "MANCHESTER UNITED":2}}}]}
# {"action":"prepare","source":"1432322548939","destination":"bet365","yield":16.13,"bets":[{"amount": 1.85,"holder":"HULL","odds": 2.40,"event": {"bookmaker":"bet365","players": ["HULL","MANCHESTER UNITED"],"raw_names": ["Hull","Manchester United"],"sport":"Football", "odds":{"HULL": 1, "Draw":3, "MANCHESTER UNITED":2}}},{"amount": 0.55,"holder":"MANCHESTER UNITED","odds": 2.40,"event": {"bookmaker":"bet365","players": ["HULL","MANCHESTER UNITED"],"raw_names": ["Hull","Manchester United"],"sport":"Football", "odds":{"HULL": 1, "Draw":3, "MANCHESTER UNITED":2}}}]}
# {"action":"cancel","source":"1432322548939","destination":"bet365","yield":16.13,"bets":[{"amount": 1.85,"holder":"HULL","odds": 2.40,"event": {"bookmaker":"bet365","players": ["HULL","MANCHESTER UNITED"],"raw_names": ["Hull","Manchester United"],"sport":"Football", "odds":{"HULL": 1, "Draw":3, "MANCHESTER UNITED":2}}},{"amount": 0.55,"holder":"MANCHESTER UNITED","odds": 2.40,"event": {"bookmaker":"bet365","players": ["HULL","MANCHESTER UNITED"],"raw_names": ["Hull","Manchester United"],"sport":"Football", "odds":{"HULL": 1, "Draw":3, "MANCHESTER UNITED":2}}}]}
# Tennis ---------------------------------------------------------------------------------------------------------------
# "MIKHAIL KUKUSHKIN","DUDI SELA"
# "Mikhail Kukushkin","Dudi Sela"
# {"action":"prepare","source":"1432322548939","destination":"bet365","yield":16.13,"bets":[{"amount": 0.95,"holder":"MIKHAIL KUKUSHKIN","odds": 1.04,"event": {"bookmaker":"bet365","players": ["MIKHAIL KUKUSHKIN","DUDI SELA"],"raw_names": ["Mikhail Kukushkin","Dudi Sela"],"sport":"Tennis", "odds":{"MIKHAIL KUKUSHKIN": 1,"DUDI SELA":2}}}]}
# {"action":"cancel","source":"1432322548939","destination":"bet365","yield":16.13,"bets":[{"amount": 0.95,"holder":"MIKHAIL KUKUSHKIN","odds": 1.04,"event": {"bookmaker":"bet365","players": ["MIKHAIL KUKUSHKIN","DUDI SELA"],"raw_names": ["Mikhail Kukushkin","Dudi Sela"],"sport":"Tennis", "odds":{"MIKHAIL KUKUSHKIN": 1,"DUDI SELA":2}}}]}
# {"action":"prepare","source":"1432322548939","destination":"bet365","yield":16.13,"bets":[{"amount": 1.95,"holder":"DUDI SELA","odds": 8.50,"event": {"bookmaker":"bet365","players": ["MIKHAIL KUKUSHKIN","DUDI SELA"],"raw_names": ["Mikhail Kukushkin","Dudi Sela"],"sport":"Tennis", "odds":{"MIKHAIL KUKUSHKIN": 1,"DUDI SELA":2}}}]}
# {"action":"cancel","source":"1432322548939","destination":"bet365","yield":16.13,"bets":[{"amount": 1.95,"holder":"DUDI SELA","odds": 8.50,"event": {"bookmaker":"bet365","players": ["MIKHAIL KUKUSHKIN","DUDI SELA"],"raw_names": ["Mikhail Kukushkin","Dudi Sela"],"sport":"Tennis", "odds":{"MIKHAIL KUKUSHKIN": 1,"DUDI SELA":2}}}]}
# Common ---------------------------------------------------------------------------------------------------------------
# {"action": "quit", "destination": "*"}

def generate_football_cases(bookmaker, teams):
    capitalized_teams = [team.upper() for team in teams]

    print("\nFootball single bet:")
    params = ("prepare", bookmaker, capitalized_teams[0], bookmaker, capitalized_teams[0], capitalized_teams[1],
              teams[0], teams[1], "Football", capitalized_teams[0], capitalized_teams[1])
    print(BET_FOOTBALL_SINGLE_TEMPLATE % params)
    params = ("cancel", bookmaker, capitalized_teams[0], bookmaker, capitalized_teams[0], capitalized_teams[1],
              teams[0], teams[1], "Football", capitalized_teams[0], capitalized_teams[1])
    print(BET_FOOTBALL_SINGLE_TEMPLATE % params)

    print("\nFootball double bet (with Draw):")
    params = ("prepare", bookmaker, capitalized_teams[0], bookmaker, capitalized_teams[0], capitalized_teams[1],
              teams[0], teams[1], "Football", capitalized_teams[0], capitalized_teams[1], "Draw", bookmaker,
              capitalized_teams[0], capitalized_teams[1], teams[0], teams[1], "Football",
              capitalized_teams[0], capitalized_teams[1])
    print(BET_FOOTBALL_DOUBLE_TEMPLATE % params)
    params = ("cancel", bookmaker, capitalized_teams[0], bookmaker, capitalized_teams[0], capitalized_teams[1],
              teams[0], teams[1], "Football", capitalized_teams[0], capitalized_teams[1], "Draw", bookmaker,
              capitalized_teams[0], capitalized_teams[1], teams[0], teams[1], "Football",
              capitalized_teams[0], capitalized_teams[1])
    print(BET_FOOTBALL_DOUBLE_TEMPLATE % params)

    print("\nFootball double bet (without Draw):")
    params = ("prepare", bookmaker, capitalized_teams[0], bookmaker, capitalized_teams[0], capitalized_teams[1],
              teams[0], teams[1], "Football", capitalized_teams[0], capitalized_teams[1], capitalized_teams[1],
              bookmaker, capitalized_teams[0], capitalized_teams[1], teams[0], teams[1], "Football",
              capitalized_teams[0], capitalized_teams[1])
    print(BET_FOOTBALL_DOUBLE_TEMPLATE % params)
    params = ("cancel", bookmaker, capitalized_teams[0], bookmaker, capitalized_teams[0], capitalized_teams[1],
              teams[0], teams[1], "Football", capitalized_teams[0], capitalized_teams[1], capitalized_teams[1],
              bookmaker, capitalized_teams[0], capitalized_teams[1], teams[0], teams[1], "Football",
              capitalized_teams[0], capitalized_teams[1])
    print(BET_FOOTBALL_DOUBLE_TEMPLATE % params)

def generate_tennis_cases(bookmaker, players):
    capitalized_players = [player.upper() for player in players]

    print("\nTennis home bet:")
    params = ("prepare", bookmaker, capitalized_players[0], bookmaker, capitalized_players[0], capitalized_players[1],
              players[0], players[1], "Tennis", capitalized_players[0], capitalized_players[1])
    print(BET_TENNIS_TEMPLATE % params)
    params = ("cancel", bookmaker, capitalized_players[0], bookmaker, capitalized_players[0], capitalized_players[1],
              players[0], players[1], "Tennis", capitalized_players[0], capitalized_players[1])
    print(BET_TENNIS_TEMPLATE % params)
    params = ("bet", bookmaker, capitalized_players[0], bookmaker, capitalized_players[0], capitalized_players[1],
              players[0], players[1], "Tennis", capitalized_players[0], capitalized_players[1])
    print(BET_TENNIS_TEMPLATE % params)

    print("\nTennis away bet:")
    params = ("prepare", bookmaker, capitalized_players[1], bookmaker, capitalized_players[0], capitalized_players[1],
              players[0], players[1], "Tennis", capitalized_players[0], capitalized_players[1])
    print(BET_TENNIS_TEMPLATE % params)
    params = ("cancel", bookmaker, capitalized_players[1], bookmaker, capitalized_players[0], capitalized_players[1],
              players[0], players[1], "Tennis", capitalized_players[0], capitalized_players[1])
    print(BET_TENNIS_TEMPLATE % params)
    params = ("bet", bookmaker, capitalized_players[1], bookmaker, capitalized_players[0], capitalized_players[1],
              players[0], players[1], "Tennis", capitalized_players[0], capitalized_players[1])
    print(BET_TENNIS_TEMPLATE % params)

def generate_sport_cases(sport, bookmaker, teams):
    if sport == "Football":
        generate_football_cases(bookmaker, teams)
    elif sport == "Tennis":
        generate_tennis_cases(bookmaker, teams)

def generate_test_cases(bookmaker, dict_teams):
    for sport in dict_teams:
        generate_sport_cases(sport, bookmaker, dict_teams[sport])

    print("\nCommon messages:")
    print(QUIT_MESSAGE)


if __name__ == "__main__":
    bookmaker = "Sportium"
    teams = {"Football": ["Holanda", "EE.UU."], "Tennis" : ["Polona Hercog", "Aleksandra Krunic"]}
    generate_test_cases(bookmaker, teams)

    formatter = logging.Formatter("%(asctime)s [%(levelname)-5.5s] [%(name)-18s] %(message)s")
    logger = logging.getLogger()
    #logger.setLevel(logging.DEBUG)
    handler = logging.StreamHandler()
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.info("Me cago en tu puta madre")