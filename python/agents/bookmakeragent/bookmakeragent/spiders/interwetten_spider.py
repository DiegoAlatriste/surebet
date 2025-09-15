# coding=utf-8
import re
import time
from bookmakeragent.settings import *
from bookmakeragent.items import OddsItem
from bookmakeragent.spiders import SeleniumLiveSpider


class InterwettenSpider(SeleniumLiveSpider):

    def __init__(self, *args, **kwargs):
        SeleniumLiveSpider.__init__(self,   *args, **kwargs)

    def extract_odds(self, game):
        suspended, number_holders = self.is_suspended(game)
        if suspended:
            return [NA_VALUE, NA_VALUE, NA_VALUE] if number_holders == 3 else [NA_VALUE, NA_VALUE]

        odds_elements = game.xpath("./td[@class='groupBet ']/span/strong/label[@class='q']/text()").extract()
        odds = [NA_VALUE, NA_VALUE, NA_VALUE] if len(odds_elements) == 3 else [NA_VALUE, NA_VALUE]
        index = 0
        for odds_element in odds_elements:
            if odds_element != '':
                odds[index] = float(odds_element.replace(',','.'))
            index += 1
        return odds

    def is_suspended(self, game):
        content = game.xpath("./td[@class='groupBet ']/text()").extract()
        if len(content) == 0:
            locked = game.xpath("./td[@class='groupBet ']/span/strong[contains(@class,'locked')]/label[@class='q']/text()").extract()
            return (len(locked) > 0, len(locked))
        elif content[0] == u'\xa0':
            return (True, 2 if self.sport == TENNIS_KEY else 3)
        else:
            return (False, 3)

    def extract_teams(self, game):
        team_home = NA_VALUE
        team_away = NA_VALUE
        teams = game.xpath("./td[@class='team']/span/strong/text()").extract()
        if len(teams) == 2:
            team_home = teams[0]
            team_away = teams[1]
        return [team_home, team_away]

    def extract_scores(self, game):
        score_home = NA_VALUE
        score_away = NA_VALUE
        detailed_scores = NA_VALUE

        try:
            scores = game.xpath("./td[contains(@class,'result')]/span[contains(@id,'score')]/text()").extract()
            if len(scores) == 1:
                scores_array = scores[0].split(':')
                if len(scores[0]) > 0 :
                    score_home = int(scores_array[0])
                    score_away = int(scores_array[1])
            if self.sport == TENNIS_KEY:
                last_set_scores = [score_home, score_away]
                scores = game.xpath("./td[@class='gameTime']/@title").extract()
                pattern = re.compile(ur'Sets:\s+(\d+)\s*:\s*(\d+)', re.MULTILINE)
                matching = pattern.search(scores[0])
                if matching is not None:
                    score_home = int(matching.group(1))
                    score_away = int(matching.group(2))
                pattern = re.compile(ur'Set\s\d:\s+(\d+)\s+:\s+(\d+)', re.MULTILINE)
                matching = re.findall(pattern, scores[0])
                if matching is not None and len(matching) > 0:
                    detailed_scores = [[int(match[0]) for match in matching], [int(match[1]) for match in matching]]
                    if score_home + score_away == len(matching):
                        detailed_scores[0].append(last_set_scores[0])
                        detailed_scores[1].append(last_set_scores[1])
                    else:
                        detailed_scores[0][len(detailed_scores[0])-1] = last_set_scores[0]
                        detailed_scores[1][len(detailed_scores[1])-1] = last_set_scores[1]
                else:
                    detailed_scores = [[0], [0]]
        except:
            pass

        return [score_home, score_away], detailed_scores

    def extract_current_time(self, game):
        current_minute = NA_VALUE
        current_part = NA_VALUE

        minute = game.xpath("./td[@class='gameTime']/span/text()").extract()
        minute = minute[0] if minute != None and len(minute) > 0 else NA_VALUE

        part = game.xpath("./td[@class='gameTime']/@title").extract()
        part = part[0] if part != None and len(part) > 0 else NA_VALUE

        if self.sport == FOOTBALL_KEY:
            parts = part.split('\n')
            if len(parts) == 3:
                if parts[2] == 'Primer tiempo':
                    current_minute = int(minute[:-1])
                    current_part = 1
                elif parts[2] == 'Segundo tiempo':
                    current_minute = int(minute[:-1])
                    current_part = 2
                else:
                    current_minute = 45
                    current_part = INTERMISSION_KEY
        elif self.sport == BASKETBALL_KEY:
            pass
        elif self.sport == HANDBALL_KEY:
            pass
        elif self.sport == TENNIS_KEY:
            current_minute = NA_VALUE
            pattern = re.compile(ur'(\w+)\sset', re.UNICODE)
            matching = pattern.search(part)
            if matching != None:
                if matching.group(1) == 'Primer':
                    current_part = 1
                elif matching.group(1) == 'Segundo':
                    current_part = 2
                elif matching.group(1) == 'Tercer':
                    current_part = 3
                elif matching.group(1) == 'Cuarto':
                    current_part = 4
                elif matching.group(1) == 'Quinto':
                    current_part = 5

        return current_minute, current_part

    def extract_competition(self, game):
        competition = game.xpath("./td[@class='team']/@title").extract()
        return competition[0] if competition != None and len(competition) > 0 else NA_VALUE

    def extract_sport(self, container):
        sport_description = container.xpath("./tr/th[@class='kosInfo']/span[@class='kosName']/text()").extract()[0]
        pattern = re.compile(ur'(.*?)\s+\(\d+\)')
        matcher = pattern.search(sport_description)
        if matcher is not None:
            for sport_key, sport_translation in self.allowed_sports.iteritems():
                if sport_translation == matcher.group(1).title():
                    return sport_key
        return None

    def alter_player(self, player):
        pattern = re.compile(ur'(.*?)\s+(\w\.)')
        matcher = pattern.search(player)
        if not matcher is None:
            return "%s %s" % (matcher.group(2), matcher.group(1))
        return player

    def transform_players(self, players):
        for idx in range(len(players)):
            players[idx] = self.alter_player(players[idx])

    def parse_game(self, game):
        competition = self.extract_competition(game)
        teams = self.extract_teams(game)
        scores, detailed_scores = self.extract_scores(game)
        current_minute, current_part = self.extract_current_time(game)
        team_home = self.team_normalizer.standardize(teams[0])
        team_away = self.team_normalizer.standardize(teams[1])
        players = [team_home, team_away]
        if (self.sport == TENNIS_KEY):
            self.transform_players(players)
        odds_info = self.extract_odds(game)
        suspended, holders = self.is_suspended(game)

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
        containers = response.xpath("//div[@id='LiveBettingLiveEvents']/table/tbody")
        for container in containers:
            scraped_sport = self.extract_sport(container)
            if scraped_sport == self.sport:
                for game in container.xpath("./tr[contains(@class,'event')]"):
                    yield self.parse_game(game)
            else:
                self.logger.warning("Sport scraped <%s> is different from sport selected <%s>" % (scraped_sport, self.sport))
