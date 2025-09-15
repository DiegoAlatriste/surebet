# coding=utf-8
import re
import time
from bookmakeragent.settings import *
from bookmakeragent.items import OddsItem
from bookmakeragent.spiders import SeleniumLiveSpider


class Bet365Spider(SeleniumLiveSpider):

    def __init__(self, *args, **kwargs):
        SeleniumLiveSpider.__init__(self, *args, **kwargs)

    def extract_odds(self, game):
        participants = game.xpath("./div[starts-with(@class,'ipo-OverviewMarket')]/div[starts-with(@class,'ipo-Participant')]")
        odds = [NA_VALUE, NA_VALUE, NA_VALUE] if len(participants) == 3 else [NA_VALUE, NA_VALUE]
        index = 0
        for participant in participants:
            className = participant.xpath('./@class').extract()
            if 'Suspended' not in className:
                odds_element = participant.xpath("./span[starts-with(@class,'ipo-Participant_OppOdds')]/text()").extract()
                if len(odds_element) > 0:
                    if odds_element[0]!= '' and odds_element[0] != 'SP':
                        odds[index] = float(odds_element[0])
            index += 1
        return odds

    def is_suspended(self, game):
        participants = game.xpath("./div[starts-with(@class,'ipo-OverviewMarket')]/div[starts-with(@class,'ipo-Participant')]")
        for participant in participants:
            class_name = participant.xpath('./@class').extract()
            if 'Suspended' in class_name[0]:
                return True
        return False

    def extract_teams(self, game):
        team_home = NA_VALUE
        team_away = NA_VALUE
        teams = game.xpath("./div/div/div[@class='ipo-Fixture_CompetitorName']/span/text()").extract()
        if len(teams) == 2:
            team_home = teams[0]
            team_away = teams[1]
        return [team_home, team_away]

    def extract_scores(self, game):
        score_home = NA_VALUE
        score_away = NA_VALUE
        detailed_scores = NA_VALUE
        if self.sport in [FOOTBALL_KEY, BASKETBALL_KEY, HANDBALL_KEY]:
            scores = game.xpath("./div/div/div[starts-with(@class,'ipo-Fixture_CompetitorScores')]/span/text()").extract()
            score_home = 0
            score_away = 0
            if len(scores) == 2:
                if len(scores[0]) > 0 and scores[0] != u'\xa0':
                    score_home = int(scores[0])
                    score_away = int(scores[1])
        elif self.sport == TENNIS_KEY:
            # <div class="scores sets">
            #   <span class="PointNode">3</span>
            #   <span class="PointNode">6</span>
            #   <span class="PointNode">3</span>
            # </div>
            scores = game.xpath("./div/div/div[starts-with(@class,'ipo-Fixture_CompetitorScores')]/span/text()").extract()
            try:
                scores_numeric = [int(score) for score in scores]
            except:
                return [score_home, score_away]
            scores_home = scores_numeric[0:len(scores_numeric)/2]
            scores_away = scores_numeric[len(scores_numeric)/2:len(scores_numeric)]
            number_of_sets = len(scores_home)
            score_home = 0
            score_away = 0
            detailed_scores = [scores_home, scores_away]
            for set in range(number_of_sets):
                home_set = int(scores_home[set])
                away_set = int(scores_away[set])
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

        if self.sport == FOOTBALL_KEY:
            current_minute = game.xpath("./div/div/div[starts-with(@class,'ipo-Fixture_GameInfo')]/text()").extract()
            if current_minute != None and len(current_minute) > 0:
                current_minute = self.match_current_minute(current_minute[0])
        elif self.sport == BASKETBALL_KEY:
            current_time = game.xpath("./div/div/div[starts-with(@class,'ipo-Fixture_GameInfo')]/text()").extract()
            if len(current_time) == 2:
                current_minute = self.match_current_minute(current_time[0])
                current_part = self.match_current_part(current_time[1])
        elif self.sport == HANDBALL_KEY:
            current_time = game.xpath("./div/div/div[starts-with(@class,'ipo-Fixture_GameInfo')]/text()").extract()
            if len(current_time) == 2:
                current_minute = self.match_current_minute(current_time[0])
                current_part = self.match_current_part(current_time[1])
        elif self.sport == TENNIS_KEY:
            scores = game.xpath("./div/div/div[starts-with(@class,'ipo-Fixture_CompetitorScores')]/span/text()").extract()
            current_part = len(scores) / 2

        return current_minute, current_part

    def extract_competition(self, competition):
        return competition.xpath("./div/div[@class='ipo-Competition_Name']/text()").extract()

    def extract_sport(self, container):
        sport_description = container.xpath("//div[starts-with(@class,'ipo-ClassificationHeader')]/text()").extract()[0]
        for sport_key, sport_translation in self.allowed_sports.iteritems():
            if sport_translation == sport_description:
                return sport_key
        return sport_description

    def parse_game(self, game, competition):
        teams = self.extract_teams(game)
        scores, detailed_scores = self.extract_scores(game)
        current_minute, current_part = self.extract_current_time(game)
        team_home = self.team_normalizer.standardize(teams[0])
        team_away = self.team_normalizer.standardize(teams[1])
        players = [team_home, team_away]
        odds_info = self.extract_odds(game)
        suspended = self.is_suspended(game)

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
        sport = self.extract_sport(response)
        if sport == self.sport:
            competitions = response.xpath("//div[starts-with(@class,'ipo-CompetitionBase')]")
            if len(competitions) > 0:
                for competition_element in competitions:
                    competition = self.extract_competition(competition_element)
                    competition = competition[0] if len(competition) > 0 else NA_VALUE
                    # Including in-play games and incoming ones
                    # To just include in-play games use selector 'ipo-Fixture ipo-Fixture_TimedFixture'
                    for game in competition_element.xpath("./div[starts-with(@class,'ipo-Fixture')]"):
                        yield self.parse_game(game, competition)
            else:
                for game in response.xpath("//div[starts-with(@class,'ipo-Fixture ')]"):
                    yield self.parse_game(game, NA_VALUE)
        else:
            self.logger.warning("Sport scraped <%s> is different from sport selected <%s>" % (sport, self.sport))