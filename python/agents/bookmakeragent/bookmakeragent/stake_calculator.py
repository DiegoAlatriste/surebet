import unittest
from math import floor
from pprint import pprint

MAXIMUM_STAKE_ALLOWED = 10
INTEGER_CONSTRAINT = 'int'
MAXIMUM_STAKE_CONSTRAINT = 'max'


def round_to(n, precision):
    correction = 0.5 if n >= 0 else -0.5
    return int( n/precision+correction ) * precision

def round_to_05(n):
    return round_to(n, 0.05)

def apply_integer_constraint(bet, total_stake_upper_bound, cumulative_stake, cumulative_percentage):
    stake = 0
    if is_integer_constrained(bet):
        stake = floor(bet['amount'] * total_stake_upper_bound)
        if stake < bet['constraint']['value']:
            stake = bet['constraint']['value']
        else:
            total_stake_upper_bound -= (bet['amount'] * total_stake_upper_bound - stake)
        cumulative_stake += stake
        cumulative_percentage += bet['amount']
    else:
        raise StandardError("Not allowed bet constraint type: %s" % bet['constraint']['type'])
    return (stake, total_stake_upper_bound, cumulative_stake, cumulative_percentage)

def calculate_stake(bet, total_stake_upper_bound, cumulative_stake, cumulative_percentage):
    if is_integer_constrained(bet):
        stake, total_stake_upper_bound, cumulative_stake, cumulative_percentage = apply_integer_constraint(bet, total_stake_upper_bound, cumulative_stake, cumulative_percentage)
    else:
        stake = bet['amount'] * (cumulative_stake) / cumulative_percentage if cumulative_percentage > 0 else bet['amount'] * total_stake_upper_bound
        if stake > (total_stake_upper_bound-cumulative_stake):
            stake = total_stake_upper_bound-cumulative_stake
        cumulative_stake += stake
        cumulative_percentage += bet['amount']

    bet['stake'] = round(round_to_05(stake), 2) if stake > 0 else 0
    bet['profit'] = round(bet['stake'] * bet['odds'], 2)
    return (total_stake_upper_bound, cumulative_stake, cumulative_percentage)

def adjust_total_stake_upper_bound(surebet, total_stake_upper_bound):
    new_upper_bound = total_stake_upper_bound
    for bet in [item for item in surebet['bets'] if is_stake_bound_constrained(item)]:
        if bet['constraint']['value'] < bet['amount'] * total_stake_upper_bound:
            upper_bound = bet['constraint']['value'] / bet['amount']
            if new_upper_bound > upper_bound:
                new_upper_bound = upper_bound
    return new_upper_bound

def is_constrained(bet):
    return ('constraint' in bet)

def is_integer_constrained(bet):
    if is_constrained(bet):
        if bet['constraint']['type'] == INTEGER_CONSTRAINT:
            return True
    return False

def is_stake_bound_constrained(bet):
    if is_constrained(bet):
        if bet['constraint']['type'] == MAXIMUM_STAKE_CONSTRAINT:
            return True
    return False

def calculate_stakes(surebet, total_stake_upper_bound):
    preprocess(surebet)

    cumulative_stake = 0
    percentage = 0

    total_stake_upper_bound = adjust_total_stake_upper_bound(surebet, total_stake_upper_bound)

    for bet in [item for item in surebet['bets'] if is_integer_constrained(item)]:
        total_stake_upper_bound, cumulative_stake, percentage = calculate_stake(bet, total_stake_upper_bound, cumulative_stake, percentage)

    for bet in [item for item in surebet['bets'] if not is_integer_constrained(item)]:
        total_stake_upper_bound, cumulative_stake, percentage = calculate_stake(bet, total_stake_upper_bound, cumulative_stake, percentage)

    postprocess(surebet)

def postprocess(surebet):
    surebet['total'] = sum([bet['stake'] for bet in surebet['bets']])
    for bet in surebet['bets']:
        bet['%'] = round(100*(bet['profit']-surebet['total'])/surebet['total'], 2) if bet['profit'] > 0 else 0

def preprocess(surebet):
    cumulative_probability = 0
    for bet in surebet['bets']:
        cumulative_probability += 1/bet['odds']
    for bet in surebet['bets']:
        bet['amount'] = round((1/bet['odds']) / cumulative_probability, 4)


class TestStakeCalculator(unittest.TestCase):

    def test_tennis_case1(self):
        print("\nExecuting %s" % self.test_tennis_case1.__name__)
        use_case = {'yield': 5.88,
                    'bets': [
                        {'holder': 'WH', 'odds': 1.6},
                        {'holder': 'Interwetten', 'odds': 2.85}]}
        calculate_stakes(use_case, MAXIMUM_STAKE_ALLOWED)
        pprint(use_case)
        self.assertAlmostEqual(use_case['bets'][0]['amount'], 0.6404, places=4)
        self.assertAlmostEqual(use_case['bets'][0]['stake'], 6.4, places=2)
        self.assertAlmostEqual(use_case['bets'][0]['%'], 2.4, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['amount'], 0.3596, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['stake'], 3.6, places=2)
        self.assertAlmostEqual(use_case['bets'][1]['%'], 2.6, places=4)
        self.assertAlmostEqual(use_case['total'], 10.0, places=2)

    def test_tennis_case2(self):
        print("\nExecuting %s" % self.test_tennis_case2.__name__)
        use_case = {'yield': 5.88,
                    'bets': [
                        {'holder': 'WH', 'odds': 5.5},
                        {'holder': 'bet365', 'odds': 1.25, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}}]}
        calculate_stakes(use_case, MAXIMUM_STAKE_ALLOWED)
        pprint(use_case)
        self.assertAlmostEqual(use_case['bets'][0]['amount'], 0.1852, places=4)
        self.assertAlmostEqual(use_case['bets'][0]['stake'], 1.8, places=2)
        self.assertAlmostEqual(use_case['bets'][0]['%'], 1.02, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['amount'], 0.8148, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['stake'], 8.0, places=2)
        self.assertAlmostEqual(use_case['bets'][1]['%'], 2.04, places=4)
        self.assertAlmostEqual(use_case['total'], 9.8, places=2)

    def test_tennis_case3(self):
        print("\nExecuting %s" % self.test_tennis_case3.__name__)
        use_case = {'yield': 30.0,
                    'bets': [
                        {'holder': 'WH', 'odds': 1.36},
                        {'holder': 'bet365', 'odds': 34.0, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}}]}
        calculate_stakes(use_case, MAXIMUM_STAKE_ALLOWED)
        pprint(use_case)
        self.assertAlmostEqual(use_case['bets'][0]['amount'], 0.9615, places=4)
        self.assertAlmostEqual(use_case['bets'][0]['stake'], 9.0, places=2)
        self.assertAlmostEqual(use_case['bets'][0]['%'], 22.4, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['amount'], 0.0385, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['stake'], 1.0, places=2)
        self.assertAlmostEqual(use_case['bets'][1]['%'], 240.0, places=4)
        self.assertAlmostEqual(use_case['total'], 10.0, places=2)

    def test_tennis_case4(self):
        print("\nExecuting %s" % self.test_tennis_case4.__name__)
        use_case = {'yield': 3.00,
                    'bets': [
                        {'holder': 'Interwetten', 'odds': 3.0},
                        {'holder': 'bet365', 'odds': 1.57, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}}]}
        calculate_stakes(use_case, MAXIMUM_STAKE_ALLOWED)
        pprint(use_case)
        self.assertAlmostEqual(use_case['bets'][0]['amount'], 0.3435, places=4)
        self.assertAlmostEqual(use_case['bets'][0]['stake'], 3.15, places=2)
        self.assertAlmostEqual(use_case['bets'][0]['%'], 3.28, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['amount'], 0.6565, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['stake'], 6.0, places=2)
        self.assertAlmostEqual(use_case['bets'][1]['%'], 2.95, places=4)
        self.assertAlmostEqual(use_case['total'], 9.15, places=2)

    def test_tennis_case5(self):
        print("\nExecuting %s" % self.test_tennis_case5.__name__)
        use_case = {'yield': 5.86,
                    'bets': [
                        {'holder': 'WH', 'odds': 2.5},
                        {'holder': 'bet365', 'odds': 1.85, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}}]}
        calculate_stakes(use_case, MAXIMUM_STAKE_ALLOWED)
        pprint(use_case)
        self.assertAlmostEqual(use_case['bets'][0]['amount'], 0.4253, places=4)
        self.assertAlmostEqual(use_case['bets'][0]['stake'], 3.7, places=2)
        self.assertAlmostEqual(use_case['bets'][0]['%'], 6.32, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['amount'], 0.5747, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['stake'], 5.0, places=2)
        self.assertAlmostEqual(use_case['bets'][1]['%'], 6.32, places=4)
        self.assertAlmostEqual(use_case['total'], 8.7, places=2)

    def test_tennis_case6(self):
        print("\nExecuting %s" % self.test_tennis_case6.__name__)
        use_case = {'yield': 280.86,
                    'bets': [
                        {'holder': 'WH', 'odds': 7.0, 'constraint': {'type': MAXIMUM_STAKE_CONSTRAINT, 'value': 4.75}},
                        {'holder': 'bet365', 'odds': 7.4, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}}]}
        calculate_stakes(use_case, MAXIMUM_STAKE_ALLOWED)
        pprint(use_case)
        self.assertAlmostEqual(use_case['bets'][0]['amount'], 0.5139, places=4)
        self.assertAlmostEqual(use_case['bets'][0]['stake'], 4.25, places=2)
        self.assertAlmostEqual(use_case['bets'][0]['%'], 260.61, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['amount'], 0.4861, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['stake'], 4.0, places=2)
        self.assertAlmostEqual(use_case['bets'][1]['%'], 258.79, places=4)
        self.assertAlmostEqual(use_case['total'], 8.25, places=2)

    def test_football_case1(self):
        print("\nExecuting %s" % self.test_football_case1.__name__)
        use_case = {'yield': 3.00,
                    'bets': [
                        {'holder': '1', 'odds': 3.2, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}},
                        {'holder': 'X', 'odds': 2.5},
                        {'holder': '2', 'odds': 4.75, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}}]}
        calculate_stakes(use_case, MAXIMUM_STAKE_ALLOWED)
        pprint(use_case)
        self.assertAlmostEqual(use_case['bets'][0]['amount'], 0.3386, places=4)
        self.assertAlmostEqual(use_case['bets'][0]['stake'], 3.0, places=2)
        self.assertAlmostEqual(use_case['bets'][0]['%'], 9.09, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['amount'], 0.4334, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['stake'], 3.8, places=2)
        self.assertAlmostEqual(use_case['bets'][1]['%'], 7.95, places=4)
        self.assertAlmostEqual(use_case['bets'][2]['amount'], 0.2281, places=4)
        self.assertAlmostEqual(use_case['bets'][2]['stake'], 2.0, places=2)
        self.assertAlmostEqual(use_case['bets'][2]['%'], 7.95, places=4)
        self.assertAlmostEqual(use_case['total'], 8.8, places=2)

    def test_football_case2(self):
        print("\nExecuting %s" % self.test_football_case2.__name__)
        use_case = {'yield': 3.00,
                    'bets': [
                        {'holder': '1', 'odds': 3.2, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}},
                        {'holder': 'X', 'odds': 2.5},
                        {'holder': '2', 'odds': 4.75}]}
        calculate_stakes(use_case, MAXIMUM_STAKE_ALLOWED)
        pprint(use_case)
        self.assertAlmostEqual(use_case['bets'][0]['amount'], 0.3386, places=4)
        self.assertAlmostEqual(use_case['bets'][0]['stake'], 3.0, places=2)
        self.assertAlmostEqual(use_case['bets'][0]['%'], 8.47, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['amount'], 0.4334, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['stake'], 3.85, places=2)
        self.assertAlmostEqual(use_case['bets'][1]['%'], 8.81, places=4)
        self.assertAlmostEqual(use_case['bets'][2]['amount'], 0.2281, places=4)
        self.assertAlmostEqual(use_case['bets'][2]['stake'], 2.0, places=2)
        self.assertAlmostEqual(use_case['bets'][2]['%'], 7.34, places=4)
        self.assertAlmostEqual(use_case['total'], 8.85, places=2)

    def test_football_case3(self):
        print("\nExecuting %s" % self.test_football_case3.__name__)
        use_case = {'yield': 3.00,
                    'bets': [
                        {'holder': '1', 'odds': 4.33, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}},
                        {'holder': 'X', 'odds': 4.35},
                        {'holder': '2', 'odds': 29.0, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}}]}
        calculate_stakes(use_case, MAXIMUM_STAKE_ALLOWED)
        pprint(use_case)
        self.assertAlmostEqual(use_case['bets'][0]['amount'], 0.4663, places=4)
        self.assertAlmostEqual(use_case['bets'][0]['stake'], 4.0, places=2)
        self.assertAlmostEqual(use_case['bets'][0]['%'], 85.24, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['amount'], 0.4641, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['stake'], 4.35, places=2)
        self.assertAlmostEqual(use_case['bets'][1]['%'], 102.35, places=4)
        self.assertAlmostEqual(use_case['bets'][2]['amount'], 0.0696, places=4)
        self.assertAlmostEqual(use_case['bets'][2]['stake'], 1.0, places=2)
        self.assertAlmostEqual(use_case['bets'][2]['%'], 210.16, places=4)
        self.assertAlmostEqual(use_case['total'], 9.35, places=2)

    def test_football_case4(self):
        print("\nExecuting %s" % self.test_football_case4.__name__)
        use_case = {'yield': 1.17,
                    'bets': [
                        {'holder': 'WH', 'odds': 23.00},
                        {'holder': 'Bet365X', 'odds': 301.0, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}},
                        {'holder': 'Bet3652', 'odds': 1.062, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}}]}
        calculate_stakes(use_case, MAXIMUM_STAKE_ALLOWED)
        pprint(use_case)
        self.assertAlmostEqual(use_case['bets'][0]['amount'], 0.044, places=4)
        self.assertAlmostEqual(use_case['bets'][0]['stake'], 0.0, places=2)
        self.assertAlmostEqual(use_case['bets'][0]['%'], 0.0, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['amount'], 0.0034, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['stake'], 1.0, places=2)
        self.assertAlmostEqual(use_case['bets'][1]['%'], 2910.0, places=4)
        self.assertAlmostEqual(use_case['bets'][2]['amount'], 0.9527, places=4)
        self.assertAlmostEqual(use_case['bets'][2]['stake'], 9.0, places=2)
        self.assertAlmostEqual(use_case['bets'][2]['%'], -4.4, places=4)
        self.assertAlmostEqual(use_case['total'], 10.0, places=2)

    def test_football_case5(self):
        print("\nExecuting %s" % self.test_football_case5.__name__)
        use_case = {'yield': 0.93,
                    'bets': [
                        {'holder': 'WH', 'odds': 1.57},
                        {'holder': 'Bet365X', 'odds': 5.0, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}},
                        {'holder': 'Bet3652', 'odds': 6.5, 'constraint': {'type': INTEGER_CONSTRAINT, 'value': 1}}]}
        calculate_stakes(use_case, MAXIMUM_STAKE_ALLOWED)
        pprint(use_case)
        self.assertAlmostEqual(use_case['bets'][0]['amount'], 0.6429, places=4)
        self.assertAlmostEqual(use_case['bets'][0]['stake'], 5.4, places=2)
        self.assertAlmostEqual(use_case['bets'][0]['%'], 0.95, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['amount'], 0.2019, places=4)
        self.assertAlmostEqual(use_case['bets'][1]['stake'], 2.0, places=2)
        self.assertAlmostEqual(use_case['bets'][1]['%'], 19.05, places=4)
        self.assertAlmostEqual(use_case['bets'][2]['amount'], 0.1553, places=4)
        self.assertAlmostEqual(use_case['bets'][2]['stake'], 1.0, places=2)
        self.assertAlmostEqual(use_case['bets'][2]['%'], -22.62, places=4)
        self.assertAlmostEqual(use_case['total'], 8.4, places=2)


if __name__ == "__main__":
    unittest.main()