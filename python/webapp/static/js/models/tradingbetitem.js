// Class to represent a single bet traded in a given bookmaker
function TradingBetItem(bet, tradingBet) {
	var self = this;
	ko.utils.extend(self, bet);
	self.parent = tradingBet;
	self.status = ko.observable("OK");
	self.statusDescription = ko.observable();
	self.oddsAtPreparing = ko.observable();
	self.oddsAtBetting = ko.observable();

	self.isReady = ko.pureComputed(function() {
		return self.status() == "OK";
	}, self);

	self.isWaiting = ko.pureComputed(function() {
		return self.status() == "Waiting";
	}, self);

	self.isFailed = ko.pureComputed(function() {
		return self.status() == "KO";
	}, self);

	self.icon = ko.pureComputed(function() {
		if (self.isReady())
			return "/static/images/ok.png";
		else if (self.isWaiting())
			return "/static/images/waiting.gif";
		else
			return "/static/images/ko.png";
	}, self);

	self.getOddsStyle = function(odds) {
		return (self.stake * odds >= self.parent.totalStake()) ? "label label-success" : "label label-danger";
	}

	self.formattedOddsInfo = ko.pureComputed(function() {
		html = self.odds.toFixed(2) + "&euro;";
		if (self.oddsAtPreparing() != null)
			html +=  "<br />" + self.oddsAtPreparing().toFixed(2) + "&euro;";
		if (self.oddsAtBetting() != null)
			html +=  "<br />" + self.oddsAtBetting().toFixed(2) + "&euro;";
		return html;
	}, self);

	self.formattedProfit = ko.pureComputed(function() {
		html = "<h4><div class=\"wrapper\"><span class=\"" + self.getOddsStyle(self.odds) + "\">" + (self.stake * self.odds).toFixed(2) + "&euro;</span></div>";
		if (self.oddsAtPreparing() != null)
			html +=  "<div class=\"wrapper\"><span class=\"" + self.getOddsStyle(self.oddsAtPreparing()) + "\">" + 
			         (self.stake * self.oddsAtPreparing()).toFixed(2) + "&euro;</span></div>";
		if (self.oddsAtBetting() != null)
			html +=  "<div class=\"wrapper\"><span class=\"" + self.getOddsStyle(self.oddsAtBetting()) + "\">" + 
			         (self.stake * self.oddsAtBetting()).toFixed(2) + "&euro;</span></div>";
		html += "</h4>"
		return html;
	}, self);

	self.markAsReady = function() {
		self.status("OK");
		self.statusDescription("Ready for requesting a new action");
	}

	self.markAsWaiting = function() {
		self.status("Waiting");
		self.statusDescription("Waiting a response");
	}

	self.markAsFailed = function(errorMessage) {
		self.status("KO");
		self.statusDescription(errorMessage);
		self.checkUpperBound(errorMessage);
	}

	self.checkUpperBound = function(errorMessage) {
		var re = /Bet\sstake\s<(\d+\.\d+)>\sis\sabove\sthe\supper\sbound\sallowed\s<(\d+\.\d+)>/; 
		var match = re.exec(errorMessage);
 		if (match !== null) {
 			var requestedStake = parseFloat(match[1]);
 			var upperBound = parseFloat(match[2]) - 0.05; // subtract 0.05 for safety 
			var holderDescription = (self.holder == DRAW_DESCRIPTION) ? getDrawDescription(self.players) : self.holder;
			bookmaker =  ko.utils.arrayFirst(self.parent.bookmakers, function(item) {
				return item.name.indexOf(self.bookmaker) != -1;
			});
			constraint = ko.utils.arrayFirst(bookmaker.boundedHolders(), function(item) {
				return item.holder.indexOf(holderDescription) != -1;
			});
			if (constraint) {
				console.log("Updating upper bound for " + holderDescription + ". Current constraint: " + constraint.holder + ", " + constraint.upperBound + ". New upper bound: " + upperBound);
				bookmaker.boundedHolders.remove(constraint) 
				//ko.utils.arrayRemoveItem(bookmaker.boundedHolders(), constraint);
			}
			bookmaker.boundedHolders.push({holder: holderDescription, upperBound: upperBound});
		}
	}

	self.buildMessageBody = function() {
		amount = parseFloat(self.stake).toFixed(2) / 1;
		return {"holder": self.holderToSend, "amount": amount, "odds": self.odds, "event": self.event};
	}

	self.updateOdds = function (action, betInfo) {
		if (action == "prepare")
			self.oddsAtPreparing(betInfo["odds"]);
		else if (action == "bet")
			self.oddsAtBetting(betInfo["odds"]);
	}
}