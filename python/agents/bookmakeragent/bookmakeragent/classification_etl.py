import pprint
import time
import glob
import re
import csv
import math
from redis import StrictRedis


def levenshtein(s1, s2):
    """
    Levenshtein algorithm implementation for calculating the edit distance between two strings
    :param s1: First string
    :param s2: Second string
    :return: Edit distance between both strings
    """
    if len(s1) < len(s2):
        return levenshtein(s2, s1)

    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]


def longest_common_substring(s1, s2):
    """
    Algorithm implementation for the longest common substring between two strings
    :param s1: First string
    :param s2: Second string
    :return: Longest common substring
    """
    m = [[0] * (1 + len(s2)) for i in xrange(1 + len(s1))]
    longest, x_longest = 0, 0
    for x in xrange(1, 1 + len(s1)):
        for y in xrange(1, 1 + len(s2)):
            if s1[x - 1] == s2[y - 1]:
                m[x][y] = m[x - 1][y - 1] + 1
                if m[x][y] > longest:
                    longest = m[x][y]
                    x_longest = x
            else:
                m[x][y] = 0
    return s1[x_longest - longest: x_longest]


def extract_features(game_description, best_match, sport):
    """
    Extract three or four features from game_description and best_match parameters
    :param game_description: Game description that was normalized
    :param best_match: Best candidate game normalization output
    :return: if game is a double game tennis match, if best_match is a double game tennis match,
    longest common substring length between game_description and best_match,
    edit distance between game_description and best_match, and
    probability of good classification using the logistic regression model
    """
    i_double = 1 if "/" in game_description else 0
    o_double = 1 if "/" in best_match else 0
    longest_substring = len(longest_common_substring(game_description, best_match))
    distance = 0 if game_description == best_match else levenshtein(game_description, best_match)
    logit = -1.86274
    if sport == "Football":
        logit += -1.14474
    if i_double == 1:
        logit += 3.62470
    if o_double == 1:
        logit += 2.63226
    logit += -0.27241 * distance
    logit += 0.74006 * longest_substring
    probability = 1 / (1 + math.exp(-logit))
    return i_double, o_double, longest_substring, distance, probability


def read_log_files(pattern_filepath):
    """
    Read log files line by line searching for pattern matches: Invalid normalization: \{(.*?)\}
    :param pattern_filepath: pattern file path for  log files
    :return: Unique ignored normalizations list of dictionaries
    (bookmaker, sport, input [game description], i_double [tennis double game, it must contain '/'], i_length,
    output [best match game description], o_double [tennis double game, it must contain '/'], o_length,
    distance [edit distance between input and output fields], longest_substring [longest common substring between i&o],
    valid [0=invalid normalization, 1=valid normalization according to the classification algorithm],
    probability [estimated with the logistic regression model]
    """
    log_matches = find_log_matches(pattern_filepath)
    matches_dict = convert_log_matches_to_dict(log_matches)
    return matches_dict


def find_log_matches(pattern_filepath):
    """
    Parse log file to find lines containing matches for the following pattern:
    Invalid normalization: \{(.*?)\}
    Log file line example:
    2015-10-14T14:44:14.704+0200 e.s.s.o.TeamsNormalizerBolt [INFO] Invalid normalization:
    {"William Hill","Tennis","MATAN SHAY GANZI/OREL OVIL#-#NIKOLAY KOLOBAEV/YURIY KOVALENKO","GANZI/OVIL#-#KOLOBAEV/KOVALENKO",30,0.01344,false}
    :param pattern_filepath: Log file path pattern
    :return: List of string matching the regex pattern
    """
    invalid_normalizations = []
    log_files = glob.glob(pattern_filepath)
    ignored_classification_pattern = re.compile(ur'Invalid normalization: \{(.*?)\}')
    for log_file in log_files:
        with open(log_file) as f:
            count_matches = 0
            count_lines = 0
            count_unique = 0
            for line in f:
                matcher = ignored_classification_pattern.search(line)
                count_lines += 1
                if not matcher is None:
                    count_matches += 1
                    if matcher.group(1) not in invalid_normalizations:
                        invalid_normalizations.append(matcher.group(1))
                        count_unique += 1
            print("File <%s> containing %d lines have %d total matches and %d unique ones." % (log_file, count_lines, count_matches, count_unique))
    return invalid_normalizations


def convert_log_matches_to_dict(log_matches):
    """
    Parse log file matches into a list of dictionaries
    :param log_matches: List of string containing matching invalid normalizations
    :return: List of dictionaries containing
    (bookmaker, sport, input [game description], i_double [tennis double game, it must contain '/'], i_length,
    output [best match game description], o_double [tennis double game, it must contain '/'], o_length,
    distance [edit distance between input and output fields], longest_substring [longest common substring between i&o],
    valid [0=invalid normalization, 1=valid normalization according to the classification algorithm],
    probability [estimated with the logistic regression model]
    """
    ignored_results = []
    ignored_content_pattern = re.compile(ur'"(.*?)","(.*?)","(.*?)","(.*?)",(\d\.\d+),(\w+)')
    for invalid_normalization in log_matches:
        matcher = ignored_content_pattern.search(invalid_normalization)
        if not matcher is None:
            bookmaker = matcher.group(1)
            sport = matcher.group(2)
            game = matcher.group(3)
            best_match = matcher.group(4)
            # valid = 0 if matcher.group(6) == 'false' else 1
            i_double, o_double, longest_substring, d, p = extract_features(game, best_match, sport)
            result = {"bookmaker": bookmaker, "sport": sport, "i_double": i_double, "i_length": len(game),
                      "o_double": o_double, "o_length": len(best_match), "distance": d,
                      "longest_substring": longest_substring, "input": game, "output": best_match, "valid": 0,
                      "probability": p}
            ignored_results.append(result)
    return ignored_results


def read_normalization_cache():
    """
    Read from Redis the normalization cache and return the content as a dict.
    Cache key example:   "normal:bet365:Tennis:PETER BOTHWELL:VACLAV SAFRANEK"
    Cache value example: "PETER BOTHWELL#-#VACLAV SAFRANEK"
    :return: List of dictionaries containing the normalization cache
    (bookmaker, sport, input [game description], i_double [tennis double game, it must contain '/'], i_length,
    output [best match game description], o_double [tennis double game, it must contain '/'], o_length,
    distance [edit distance between input and output fields. Not stored in the cache, so it is required to recalculate],
    longest_substring [longest common substring between i&o]
    valid [0=invalid normalization, 1=valid normalization according to the classification algorithm],
    probability [estimated with the logistic regression model]
    """
    accepted_results = []
    redis = StrictRedis(host='127.0.0.1', port=6379, db=0)
    keys = redis.keys("normal*")
    for key in keys:
        entries = key.split(":")
        bookmaker = entries[1]
        sport = entries[2]
        game =  "%s#-#%s" % (entries[3], entries[4])
        value = redis.get(key)
        i_double, o_double, longest_substring, d, p = extract_features(game, value, sport)
        result = {"bookmaker": bookmaker, "sport": sport, "i_double": i_double, "i_length": len(game),
                  "o_double": o_double, "o_length": len(value), "distance": d,
                  "longest_substring": longest_substring, "input": game, "output": value, "valid": 1,
                  "probability": p}
        accepted_results.append(result)

    print("Read %d keys from Redis" % len(keys))
    return accepted_results


def write_csv(ignored, accepted, file_path):
    """
    Save the result_dict as a CSV file
    :param ignored: List of dictionaries extracted from Storm log files
    :param accepted: List of dictionaries extracted from Redis
    :param file_path: File path for the output
    :return: void. Side effect: a CSV file is stored in the file_path
    """
    with open(file_path, 'w') as csvfile:
        fieldnames = ['bookmaker', 'sport', 'i_double', 'i_length', 'o_double', 'o_length', 'distance', 'longest_substring', 'input', 'output', 'valid', 'probability']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=";", quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        for row in ignored:
            writer.writerow(row)

        redis = StrictRedis(host='127.0.0.1', port=6379, db=0)
        reference_bookmakers = redis.hgetall("config:sports:bookmakers")
        for row in accepted:
            if not row['bookmaker'] == reference_bookmakers[row['sport']]:
                writer.writerow(row)


if __name__ == "__main__":
    ignored_classified = read_log_files("/opt/storm/apache-storm-0.9.5/logs/worker*.log*")
    accepted_classified = read_normalization_cache()
    timestamp = time.strftime('%Y-%m-%d_%H_%M_%S')
    write_csv(ignored_classified, accepted_classified, "%s/%s_%s" % ("/vagrant/python/agents/logs", timestamp, "classification2_results.csv"))
