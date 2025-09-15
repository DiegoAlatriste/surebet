import unicodedata
import re


class TeamNormalizer():

    def standardize(self, team, encode_require=True):
        """
        bet365
        ------
        <Team> - Femenino
        <Team> - B
        <Team> sub-19
        <Team> sub-20

        William Hill
        ------------
        <Team> FEMENINO
        <Team> WOMEN
        <Team> YOUTH
        <Team> JUVENIL
        <Team> MUJERES
        <Team> SUB \d{2}
        """
        team_decoded = team
        if encode_require:
            team_decoded = unicode(team_decoded)
            team_decoded = team_decoded.encode('utf-8')

        team_decoded = team_decoded.decode(encoding="utf-8")
        team_decoded = unicodedata.normalize('NFKD', team_decoded).encode('ascii','ignore')
        team_decoded = team_decoded.strip()
        team_decoded = team_decoded.upper()
        team_decoded = team_decoded.replace(" - FEMENINO", "").replace(" - B", "")
        team_decoded = team_decoded.replace(" FEMENINO", "").replace(" MUJERES", "").replace(" WOMEN", "").replace(" LADIES", "")
        team_decoded = team_decoded.replace(" JUVENIL", "").replace(" YOUTH", "")
        team_decoded = re.sub("\s\(?SUB-\d{2}\)?", "", team_decoded)
        team_decoded = re.sub("\s\(?U\d{2}\)?", "", team_decoded)
        team_decoded = re.sub("\s\(?SUB\d{2}\)?", "", team_decoded)
        team_decoded = re.sub("\s\(?SUB\s\d{2}\)?", "", team_decoded)

        return team_decoded
