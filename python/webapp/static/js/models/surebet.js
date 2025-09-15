// Class to represent a sure bet. A sure bet is a set of Bet objects
function SureBet(jsonObject, bookmakers, yieldThresholds, maximumTotalStake, betExpirationTime, maximumBetAge, checkScoresRequired, filterDoublesGames) {
	var self = this;
	self.timestamp = (new Date()).getTime();
	self.yield = jsonObject["yield"];
	self.yieldThresholds = yieldThresholds;
	self.maximumTotalStake = maximumTotalStake;
	self.betExpirationTime = betExpirationTime;
	self.maximumBetAge = maximumBetAge;
	self.checkScoresRequired = checkScoresRequired;
	self.filterDoublesGames = filterDoublesGames;
	self.bets = jsonObject["bets"].map(function(jsonBet) { return new Bet(jsonBet, self, jsonObject["bets"].indexOf(jsonBet)); });
	self.bookmakers = bookmakers;
	calculateStakes(self.bets, self.maximumTotalStake);
	self.totalStake = ko.pureComputed(function() {
		var total = 0;
		ko.utils.arrayForEach(self.bets, function(bet) {
			total += bet.stake;
		});
		return total;
	});
	self.rating = ko.pureComputed(function() {
		var atLoss = false;
		ko.utils.arrayForEach(self.bets, function(bet) {
			if (bet.profit() <= self.totalStake())
				atLoss = true;
		});
		if (atLoss)
			return "C";
		else if (self.containsBookmaker("Sportium"))
			return "B";
		else
			return "A";
	});

	self.hasExpired = function() {
		var currentTimestamp = (new Date()).getTime();
		return (currentTimestamp - self.timestamp > self.betExpirationTime*1000);
	}

	self.isValid = function() {
		return (self.areBookmakersEnabled() && 
		        self.areMultipleAllowed() &&
		        self.areValidHolders() &&
		        self.isYieldInRange() && 
		        (!checkScoresRequired || (checkScoresRequired && self.areValidScores())) && 
		        self.areValidTimestamps() &&
		        self.isValidRating() && 
		        self.passFilterTennisDoublesGames());
	}

	self.passFilterTennisDoublesGames = function() {
		var sport = self.bets[0].sport;
		if (sport == TENNIS_KEY) {
			var numberOfSets = self.bets[0].scores.summary.reduce(function(a, b, idx, array){ return a + b;});
			var isDoubles = (self.bets[0].players[0].indexOf("/") > -1);
			if (numberOfSets == 2) {
				if (isDoubles && self.filterDoublesGames) {
					showLogMessage("Tennis doubles game at 3rd set: " + self.toString());
					return false;
				}
			}
		}
		return true;
	}

	self.areBookmakersEnabled = function() {
		valid = true;
		ko.utils.arrayForEach(self.bets, function(bet) {
			bookmaker =  ko.utils.arrayFirst(self.bookmakers, function(item) {
				return item.name.indexOf(bet.bookmaker) != -1;
			});
			if (!bookmaker.enabled()) {
				valid = false;
				showLogMessage("Bookmaker disabled: " + bet.bookmaker);
			}
		});
		return valid;
	}

	self.isYieldInRange = function() {
		var isInRange = true;
		if (self.yieldThresholds[0] >= self.yieldThresholds[1])
			isInRange = (self.yield >= self.yieldThresholds[0]);
		else
			isInRange = (self.yield >= self.yieldThresholds[0] && self.yield <= self.yieldThresholds[1]);
		if (!isInRange)
			showLogMessage("Yield outside bounds. " + self.toString());
		return isInRange;
	}

	self.areValidScores = function() {
		scores = self.bets.map(function (bet) {return bet.scores['summary'].toString();} );
		uniques = scores.filter(function (value, index, self) { return self.indexOf(value) === index; });
		if (uniques.length > 1)
			showLogMessage("Scores are different: " + uniques + " for game: " + self.bets[0].players);
		return (uniques.length == 1);
	}

	self.areValidTimestamps = function() {
		valid = true;
		datePattern = /(\d{4})\/(\d{2})\/(\d{2})\s(\d{2}):(\d{2}):(\d{2})/;
		currentTimestamp = (new Date()).getTime();
		ko.utils.arrayForEach(self.bets, function(bet) {
			betTimestamp = new Date(bet.timestamp.replace(datePattern, '$1-$2-$3 $4:$5:$6'));
			gapInSeconds = (currentTimestamp - betTimestamp) / 1000;
			if (gapInSeconds > self.maximumBetAge) {
				showLogMessage("Sure bet out-of-date for " + gapInSeconds.toFixed(1) + " seconds for game: " + bet.players + ", " + bet.bookmaker);
				valid = false;
			}
		});
		return valid;
	}

	self.areValidHolders = function() {
		valid = true;
		ko.utils.arrayForEach(self.bets, function(bet) {
			bookmaker =  ko.utils.arrayFirst(self.bookmakers, function(item) {
				return item.name.indexOf(bet.bookmaker) != -1;
			});
			holder = (bet.holder == DRAW_DESCRIPTION) ? getDrawDescription(bet.players) : bet.holder;
			excludedHolders = bookmaker.excludedHolders();
			if (excludedHolders.indexOf(holder) > -1) {
				showLogMessage("Holder selected in the sure bet is excluded: " + holder + ". Yield: " + self.yield.toFixed(2) + "%");
				valid = false;
			}
		});
		return valid;
	}

	self.areMultipleAllowed = function () {
		numberOfBetPerBookmaker = {};
		valid = true;
		ko.utils.arrayForEach(self.bets, function(bet) {
			bookmaker =  ko.utils.arrayFirst(self.bookmakers, function(item) {
				return item.name.indexOf(bet.bookmaker) != -1;
			});
			if (!numberOfBetPerBookmaker[bookmaker.name])
				numberOfBetPerBookmaker[bookmaker.name] = 0;
			numberOfBetPerBookmaker[bookmaker.name] += 1;
			if (numberOfBetPerBookmaker[bookmaker.name] > 1 && !bookmaker.multipleAllowed) {
				showLogMessage("Multiple bets are not allowed for the bookmaker: " + bookmaker.name);
				valid = false;
			}
		});
		return valid;
	}

	self.areValidMinutes = function() {
		// TODO To be implemented
		return true;
	}

	self.containsBookmaker = function(bookmaker) {
		for (index in self.bets)
			if (self.bets[index].bookmaker == bookmaker)
				return true;
		return false;
	}

	self.toString = function() {
		var oddsInfo = "";
		ko.utils.arrayForEach(self.bets, function(bet) {
			oddsInfo += " " + bet.bookmaker + "=" + bet.odds;
		});
		return "Yield: " + self.yield.toFixed(2) + "%. Odds: " + oddsInfo + ". Players: " + self.bets[0].players
	}

	self.isValidRating = function() {
		isValid = (self.rating() != "C");
		if (!isValid) {
			showLogMessage("Invalid bet rating: " + self.rating() + ". " + self.toString());
		}
		return isValid;
	}
}
