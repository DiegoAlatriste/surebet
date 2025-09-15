# coding=utf-8
import re
import time
from bookmakeragent.settings import *
from bookmakeragent.items import OddsItem
from bookmakeragent.spiders import SeleniumLiveSpider


class SportiumSpider(SeleniumLiveSpider):

    def __init__(self, *args, **kwargs):
        SeleniumLiveSpider.__init__(self, *args, **kwargs)

    def extract_odds(self, game):
        odds_elements = game.xpath("./td/div/button/span/span[@class='price dec']/text()").extract()
        odds = [NA_VALUE, NA_VALUE, NA_VALUE] if len(odds_elements) == 3 else [NA_VALUE, NA_VALUE]
        if not self.is_suspended(game):
            index = 0
            for odds_element in odds_elements:
                if odds_element[0] != '':
                    odds[index] = float(odds_element)
                index += 1
        return odds

    def is_suspended(self, game):
        disabled = game.xpath("./td/div/button[@disabled]")
        return (len(disabled) > 0)

    def extract_teams(self, game):
        team_home = NA_VALUE
        team_away = NA_VALUE
        teams = game.xpath("./td/div/button/span/span/span/span/text()").extract()
        if len(teams) == 2:
            team_home = teams[0]
            team_away = teams[1]
        elif len(teams) == 3:
            team_home = teams[0]
            team_away = teams[2]
        return [team_home, team_away]

    def extract_scores(self, game):
        score_home = NA_VALUE
        score_away = NA_VALUE
        detailed_scores = NA_VALUE
        if self.sport in [FOOTBALL_KEY, BASKETBALL_KEY, HANDBALL_KEY]:
            scores = game.xpath("./td[@class='event-scoreboard']/div/span[contains(@class,'score')]/text()").extract()
            if len(scores) > 0:
                scores_array = scores[0].split('-')
                if len(scores_array) == 2:
                    score_home = int(scores_array[0])
                    score_away = int(scores_array[1])
        elif self.sport == TENNIS_KEY:
            scores = game.xpath("./td[@class='event-scoreboard']/div/table/tbody/tr/td[@class='games-per-set']/span/text()").extract()
            scores_numeric = [int(score) if score != '-' else 0 for score in scores]
            scores_home = scores_numeric[0:len(scores_numeric)/2]
            scores_away = scores_numeric[len(scores_numeric)/2:len(scores_numeric)]
            number_of_sets = len(scores_home)
            score_home = 0
            score_away = 0
            detailed_scores = [[], []]
            for set in range(number_of_sets):
                if scores_home[set] != '-' and scores_away[set] != '-':
                    home_set = int(scores_home[set])
                    away_set = int(scores_away[set])
                    detailed_scores[0].append(home_set)
                    detailed_scores[1].append(away_set)
                    if (home_set == 6 and away_set < 5) or (home_set == 7):
                        score_home += 1
                    elif (away_set == 6 and home_set <5) or (away_set == 7):
                        score_away += 1
        return [score_home, score_away], detailed_scores

    def match_current_minute(self, match_time):
        pattern = re.compile(ur'(\d+):(\d+)', re.UNICODE)
        matching = pattern.search(match_time)
        if matching != None:
            return int(matching.group(1))
        return NA_VALUE

    def match_current_part(self, match_time):
        pattern = re.compile(ur'(\d+).*', re.UNICODE)
        matching = pattern.search(match_time)
        if matching != None:
            return int(matching.group(1))
        return NA_VALUE

    def extract_current_time(self, game):
        current_minute = NA_VALUE
        current_part = NA_VALUE

        if self.sport in [FOOTBALL_KEY, BASKETBALL_KEY, HANDBALL_KEY]:
            minute = game.xpath("./td[contains(@class,'time')]/div/span[contains(@class,'clock')]/text()").extract()
            part = game.xpath("./td[contains(@class,'time')]/div/span[@class='period']/text()").extract()
            if minute != None:
                current_minute = self.match_current_minute(minute[0])
            if part != None and len(part) > 0:
                current_part = self.match_current_part(part[0])
        elif self.sport == TENNIS_KEY:
            scores = game.xpath("./td[@class='event-scoreboard']/div/table/tbody/tr/td[@class='games-per-set']/span/text()").extract()
            sets = 0
            for score in scores:
                if score != '-':
                    sets += 1
            current_part = sets / 2

        return current_minute, current_part

    def extract_competition(self, game):
        return NA_VALUE

    def parse_game(self, game):
        competition = self.extract_competition(game)
        current_minute, current_part = self.extract_current_time(game)
        teams = self.extract_teams(game)
        scores, detailed_scores = self.extract_scores(game)
        odds_info = self.extract_odds(game)
        team_home = self.team_normalizer.standardize(teams[0])
        team_away = self.team_normalizer.standardize(teams[1])
        suspended = self.is_suspended(game)
        players = [team_home, team_away]

        odds = OddsItem()
        odds[FIELD_NAME_TIMESTAMP] = time.strftime(TIMESTAMP_FORMAT)
        odds[FIELD_NAME_SPORT] = self.sport
        odds[FIELD_NAME_BOOKMAKER] = self.name
        odds[FIELD_NAME_COMPETITION] = competition
        odds[FIELD_NAME_MATCH_START_TIME] = time.strftime(EVENT_DATE_FORMAT) + " 00:00"
        if current_minute != NA_VALUE:
            odds[FIELD_NAME_MATCH_CURRENT_MINUTE] = current_minute
        if current_part != NA_VALUE:
            odds[FIELD_NAME_MATCH_CURRENT_PART] = current_part
        if detailed_scores != NA_VALUE:
            odds[FIELD_NAME_DETAILED_SCORES] = detailed_scores
        odds[FIELD_NAME_IS_LIVE] = True
        odds[FIELD_NAME_IS_SUSPENDED] = suspended
        odds[FIELD_NAME_PLAYERS] = players
        odds[FIELD_NAME_RAW_PLAYER_NAMES] = teams
        odds[FIELD_NAME_SCORES] = scores
        odds[FIELD_NAME_ODDS] = self.build_odds(players, odds_info, self.sport)
        return odds

    def parse(self, response):
        for sport_container in response.xpath("//div[starts-with(@id,'inplay-tab')]"):
            id = sport_container.xpath("./@id").extract()
            if len(id) == 1:
                sport_id = id[0]
                pattern = re.compile(ur'inplay-tab-(\w+)', re.UNICODE)
                matching = pattern.search(sport_id)
                if matching != None:
                    if matching.group(1) == self.allowed_sports[self.sport]:
                        for game in sport_container.xpath("./div/div/div[@class='pager-page']/table/tbody/tr"):
                            yield self.parse_game(game)
