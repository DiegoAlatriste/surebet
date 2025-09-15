// Class to represent a sure bet traded in several bookmakers. It is a set of TradingBetItem objects
function TradingBet(sureBet, bookmakers) {
	var self = this;
	self.timestamp = sureBet.timestamp;
	self.yield = sureBet.yield;
	self.totalStake = sureBet.totalStake;
	self.bookmakers = bookmakers;
	self.status = ko.observable("Started");
	self.action = ko.observable();
	self.numberOfOK = ko.observable(0);
	self.numberOfKO = ko.observable(0);
	self.numberOfActionRequested = ko.observable(0);
	self.bets = ko.observableArray([]);
	self.stateMachine = new StateMachine();
	ko.utils.arrayForEach(sureBet.bets, function(bet) {
		self.bets.push(new TradingBetItem(bet, self));
	});

	self.averageProfit = ko.pureComputed(function() {
		var cumulativeProfit = 0;
		var numberOfBets = self.bets().length;
		ko.utils.arrayForEach(self.bets(), function(tradingBetItem) {
			cumulativeProfit += parseFloat(tradingBetItem.profit());
		});
		return (numberOfBets > 0) ? (cumulativeProfit/numberOfBets - self.totalStake()) : 0;
	}, self);

	self.actions = ko.pureComputed(function() {
		return self.stateMachine.allowedActions(self.status());
	}, self);

	self.isReady = ko.pureComputed(function() {
		return (self.numberOfActionRequested() == self.numberOfOK());
	}, self);

	self.isFailed = ko.pureComputed(function() {
		return (self.numberOfKO() > 0 && self.numberOfActionRequested() == self.numberOfKO() + self.numberOfOK());
	}, self);

	self.isCancelled = ko.pureComputed(function() {
		return self.status() == "Cancelled";
	}, self);

	self.initAction = function(action) {
		self.status("Waiting");
		self.action(action);
		self.numberOfOK(0);
		self.numberOfKO(0);
		self.numberOfActionRequested(0);
		if (self.isCancelled()) {
			ko.utils.arrayForEach(self.bets(), function(bet) {
				bet.markAsReady();
			});
		}
	}

	self.buildMessageHeader = function(action, bookmaker, betGroupId) {
		return {"action": action, "source": betGroupId, "destination": bookmaker, "yield": self.yield, "bets": []};
	}

	self.requestAction = function(action) {
		console.log("Requesting action: " + action);
		message = {};
		self.initAction(action);
		betGroupId = (new Date()).getTime().toString();
		ko.utils.arrayForEach(self.bets(), function(tradingBetItem) {
			if (tradingBetItem.isReady()) {
				bookmaker = tradingBetItem.bookmaker;
				if (message[bookmaker] == null)
					message[bookmaker] = self.buildMessageHeader(action, bookmaker, betGroupId);
				message[bookmaker]["bets"].push(tradingBetItem.buildMessageBody());
				self.numberOfActionRequested(self.numberOfActionRequested()+1);
				tradingBetItem.markAsWaiting();
			}
		});
		return message;
	}

	self.excludeHolders = function() {
		drawAvailable = (self.bets().length == 3);
		ko.utils.arrayForEach(self.bets(), function(tradingBetItem) {
			drawDescription = getDrawDescription(tradingBetItem.players);
			for (var playerIndex = 0; playerIndex < tradingBetItem.players.length; playerIndex++) {
				bookmaker =  ko.utils.arrayFirst(self.bookmakers, function(item) {
					return item.name.indexOf(tradingBetItem.bookmaker) != -1;
				});
				if (bookmaker.excludedHolders().indexOf(tradingBetItem.players[playerIndex]) == -1)
					bookmaker.excludedHolders.push(tradingBetItem.players[playerIndex]);
				if (drawAvailable && bookmaker.excludedHolders().indexOf(drawDescription) == -1)
					bookmaker.excludedHolders.push(drawDescription);
			}
		});
	}

	self.recordResponseCodes = function(message) {
		action = message["action"];
		for (var index = 0; index < message["bets"].length; index++) {
			holder = message["bets"][index]["holder"];
			response = message["bets"][index]["response"];
			ko.utils.arrayForEach(self.bets(), function(bet) {
				if (holder == bet.holderToSend) {
					if (response == "OK") {
						bet.markAsReady();
						bet.updateOdds(action, message["bets"][index]);
						self.numberOfOK(self.numberOfOK() + 1);
					}
					else {
						bet.markAsFailed(message["bets"][index]["error"]);
						self.numberOfKO(self.numberOfKO() + 1);
					}
				}
			});
		}
	}

	self.processResponseAction = function(message) {
		self.recordResponseCodes(message)
		if (self.isReady() || self.isFailed())
		{
			if (message["action"] == "bet")
				self.excludeHolders();
			self.status(self.stateMachine.nextStatus(action, self.numberOfOK(), self.numberOfKO(), self.numberOfActionRequested()));
			self.action(null);
			return self.isReady();
		}
		return null;
	}
}