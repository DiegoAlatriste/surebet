import re
import time
from bookmakeragent.items import OddsItem
from bookmakeragent.settings import *
from bookmakeragent.spiders import SeleniumLiveSpider


class WilliamHillSpider(SeleniumLiveSpider):

    def __init__(self, *args, **kwargs):
        SeleniumLiveSpider.__init__(self, *args, **kwargs)
        self.WILLIAM_HILL_URL = 'http://sports.williamhill.es/bet_esp/es/betting/t'
        self.encode_required = True
        self.sports_3_results = [FOOTBALL_KEY, HANDBALL_KEY]
        self.bets_allowed = ['Ganador del partido','Ganador del partido En Directo']

    def extract_datetime(self):
        # The match is today. In this case there seems not to be any easy way to extract the match time
        return time.strftime(EVENT_DATE_FORMAT) + " 00:00"

    def extract_teams(self, match_content):
        '''
        Format: team_home - team_away
        '''
        match = match_content.xpath('./a/span/text()').extract()
        output = [NA_VALUE, NA_VALUE]
        if (len(match) == 1):
            #pattern = re.compile(ur'([^\s]*\s*[^\s]+)+\s+-\s+([^\s]+\s*[^\s]*)', re.UNICODE)
            match_info = match[0].replace(u'\xa0', u' ')
            match_info = match_info.replace(u'\u208b', u'-')
            pattern = re.compile(ur'(.*?)\s+\-\s+(.*)', re.UNICODE)
            teams_matched = re.match(pattern, match_info)
            if teams_matched != None:
                output = [teams_matched.group(1), teams_matched.group(2)]
        return output

    def extract_odds(self, content):
        if self.is_suspended(content):
            return NA_VALUE
        tmp = content.xpath('./div/div/text()').extract()
        if (len(tmp)) == 1:
            return float(tmp[0])
        else:
            return NA_VALUE

    def is_suspended(self, content):
        class_name = content.xpath('./div/@class').extract()
        return (len(class_name) > 0 and "eventpriceholdersusp-left" in class_name[0])

    def extract_competition(self, content):
        matching = content.xpath("./h3/a/text()").extract()
        if matching != None and len(matching) > 0:
            return matching[0]
        return NA_VALUE

    def extract_competition_id(self, competition_url):
        pattern = re.compile(ur'\/t\/(\d+)\/')
        matcher = re.search(pattern, competition_url)
        if matcher != None:
            return matcher.group(1)
        return NA_VALUE

    def extract_scores(self, content):
        output = [NA_VALUE,NA_VALUE]
        tmp = content.xpath('./a/text()').extract()
        if len(tmp) != 1:
            return output
        tmp = tmp[0].strip()
        if tmp != None:
            pattern = re.compile(ur'(\d+)\-(\d+)', re.UNICODE)
            score_matched = re.match(pattern, tmp)
            if score_matched != None:
                output = [int(score_matched.group(1)), int(score_matched.group(2))]
        return output

    def extract_match_time(self, content):
        time_selector = content.xpath('./a/text()').extract()
        output = NA_VALUE
        if len(time_selector) > 0 :
            tmp = time_selector[0].strip()
            if tmp != None:
                pattern = re.compile(ur'(\d+)\:(\d+)', re.UNICODE)
                matched = re.match(pattern, tmp)
                if matched != None:
                    output = int(matched.group(1))
        return output

    def extract_match_part(self, content):
        time_selector = content.xpath('./a/text()').extract()
        output = NA_VALUE
        if len(time_selector) > 0 :
            tmp = time_selector[0].strip()
            if tmp != None:
                pattern = re.compile(ur'(\d+)', re.UNICODE)
                matched = re.match(pattern, tmp)
                if matched != None:
                    output = int(matched.group(1))
        return output

    def extract_detailed_scores(self, content):
        selector = content.xpath('./a/text()').extract()
        output = [['-'], ['-']]
        if len(selector) > 0:
            if selector[0].strip() == 'Directo':
                class_selector = content.xpath('./a/@class').extract()
                if len(class_selector) > 0:
                    if class_selector[0].strip() == 'liveat':
                        output = [['!!'], ['!!']]
                    else:
                        output = [['!'], ['!']]

        return output

    def process_match(self, match, sport_key):
        teams = [NA_VALUE, NA_VALUE]
        odds = [NA_VALUE, NA_VALUE, NA_VALUE] if (sport_key in self.sports_3_results) else [NA_VALUE, NA_VALUE]
        match_time = NA_VALUE
        match_part = NA_VALUE
        index = 0
        scores = []
        suspended = False
        detailed_scores = NA_VALUE
        for column in match:
            index = index + 1
            if (index == 1 and sport_key in self.sports_3_results):
                match_time = self.extract_match_time(column)
            if (index == 1 and sport_key not in self.sports_3_results):
                match_part = self.extract_match_part(column)
                detailed_scores = self.extract_detailed_scores(column)
            elif index == 2:
                home_score, away_score = self.extract_scores(column)
                scores = [home_score, away_score]
            elif (index == 3 and sport_key in self.sports_3_results) or (index == 5 and sport_key not in self.sports_3_results):
                match_teams = self.extract_teams(column)
                teams = [match_teams[0], match_teams[1]]
            elif (index == 5 and sport_key in self.sports_3_results) or (index == 4 and sport_key not in self.sports_3_results):
                suspended = self.is_suspended(column)
                odds[0] = self.extract_odds(column)
            elif index == 6:
                odds[1] = self.extract_odds(column)
            elif (index == 7 and sport_key in self.sports_3_results):
                odds[2] = self.extract_odds(column)

        return match_time, match_part, scores, detailed_scores, teams, odds, suspended

    def is_valid_display(self, html_element):
        style = html_element._root.attrib['style'] if 'style' in html_element._root.attrib else NA_VALUE
        pattern = re.compile(ur'display:\s*none', re.UNICODE)
        style_matched = re.match(pattern, style)
        return (style_matched == None)

    def extract_sport(self, sport):
        for sport_key, sport_translation in self.allowed_sports.iteritems():
            if sport_translation == sport:
                return sport_key
        return sport

    def parse(self, response):
        for row in response.xpath("//div[@id='sports_holder']/div"):
            sports = row.xpath("./div[@class='subtitlediv']/h2[@class='subtitlenew']/text()").extract()
            for sport in sports:
                sport_key = self.extract_sport(sport)
                if sport_key == self.sport:
                    for competition in row.xpath("./div/div/div/div[@class='marketHolderExpanded']"):
                        if not self.is_valid_display(competition):
                            continue
                        competition_name = self.extract_competition(competition)
                        for bet_container in competition.xpath("./table"):
                            bet_type = bet_container.xpath("./thead/tr/th/span/text()").extract()
                            if len(bet_type) == 1 and bet_type[0] in self.bets_allowed:
                                for match in bet_container.xpath("./tbody/tr"):
                                    style_class = match._root.attrib['class'] if 'class' in match._root.attrib else NA_VALUE
                                    style = match._root.attrib['style'] if 'style' in match._root.attrib else NA_VALUE
                                    # tr_class_rowOdd td a_class_liveat
                                    if len(match.xpath("./td")) == 0 or (not self.is_valid_display(match)) or (style_class not in ['rowLive', 'rowOdd'] and style != ''):
                                        # print("\tRow ignored: empty_row=%s - valid_display=%s - style_class=%s - style=%s" % (len(match.xpath("./td")) == 0, self.is_valid_display(match), style_class, style))
                                        continue
                                    match_time, match_part, scores, detailed_scores, teams, bet_odds, suspended = self.process_match(match.xpath("./td"), self.sport)
                                    team_home = self.team_normalizer.standardize(teams[0])
                                    team_away = self.team_normalizer.standardize(teams[1])
                                    players = [team_home, team_away]

                                    odds = OddsItem()
                                    odds[FIELD_NAME_TIMESTAMP] = time.strftime(TIMESTAMP_FORMAT)
                                    odds[FIELD_NAME_SPORT] = self.sport
                                    odds[FIELD_NAME_BOOKMAKER] = self.name
                                    odds[FIELD_NAME_COMPETITION] = "%s,%s" % (competition_name, bet_type[0])
                                    #odds[FIELD_NAME_MATCH_START_TIME] = self.extract_datetime() # TODO Impossible to extract
                                    odds[FIELD_NAME_MATCH_START_TIME] = self.extract_datetime()
                                    if match_time != NA_VALUE:
                                        odds[FIELD_NAME_MATCH_CURRENT_MINUTE] = match_time
                                    if match_part != NA_VALUE:
                                        odds[FIELD_NAME_MATCH_CURRENT_PART] = match_part
                                    if detailed_scores != NA_VALUE:
                                        odds[FIELD_NAME_DETAILED_SCORES] = detailed_scores
                                    odds[FIELD_NAME_IS_LIVE] = True
                                    odds[FIELD_NAME_IS_SUSPENDED] = suspended
                                    odds[FIELD_NAME_PLAYERS] = players
                                    odds[FIELD_NAME_RAW_PLAYER_NAMES] = teams
                                    odds[FIELD_NAME_SCORES] = scores
                                    odds[FIELD_NAME_ODDS] = self.build_odds(players, bet_odds, self.sport)

                                    yield odds
                else:
                    self.logger.warning("Sport scraped <%s> is different from sport selected <%s>" % (sport_key, self.sport))