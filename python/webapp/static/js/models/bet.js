// Class to represent a single potential bet in a given bookmaker
function Bet(jsonObject, sureBet, index) {
	var self = this;
	self.index = index;
	self.bookmaker = jsonObject["bookmaker"];
	self.sport = jsonObject["raw"]["sport"];
	self.stake = jsonObject["amount"]/100;
	self.odds = jsonObject["odds"];
	self.holderIndex = jsonObject["raw"]["players"].indexOf(jsonObject["holder"]["name"]);
	self.holder = (self.holderIndex > -1) ? jsonObject["raw"]["raw_names"][self.holderIndex] : DRAW_DESCRIPTION;
	self.holderToSend = (self.holderIndex > -1) ? jsonObject["holder"]["name"] : DRAW_DESCRIPTION;
	self.players = jsonObject["raw"]["raw_names"];
	self.timestamp = jsonObject["raw"]["timestamp"];
	self.scores = {'summary': jsonObject["raw"]["scores"], 'details': jsonObject["raw"]["detailed_scores"]};
	self.event = jsonObject["raw"];
	self.parent = sureBet;

	self.holderAndPlayers = ko.pureComputed(function() {
		return self.holder + "<br />" + self.players;
	}, self);

	self.constraint = ko.pureComputed(function() {
		var constraint =  null;
		var holderDescription = (self.holder == DRAW_DESCRIPTION) ? getDrawDescription(self.players) : self.holder;
		var bookmaker =  ko.utils.arrayFirst(self.parent.bookmakers, function(item) {
			return item.name.indexOf(self.bookmaker) != -1;
		});
		if (bookmaker.name.indexOf("bet365") != -1)
			constraint = new Constraint(INTEGER_CONSTRAINT, 1);
		else
			for (var idx = 0; idx < bookmaker.boundedHolders().length; idx++)
				if (bookmaker.boundedHolders()[idx].holder == holderDescription)
					constraint = new Constraint(MAXIMUM_STAKE_ALLOWED_CONSTRAINT, bookmaker.boundedHolders()[idx].upperBound);
		return constraint;
	}, self);

	self.isConstrained = ko.pureComputed(function() {
		return (self.constraint() != null);
	}, self);

	self.isIntegerConstrained = ko.pureComputed(function() {
		return (self.isConstrained() && self.constraint().type == INTEGER_CONSTRAINT);
	}, self);

	self.isStakeBoundConstrained = ko.pureComputed(function() {
		return (self.isConstrained() && self.constraint().type == MAXIMUM_STAKE_ALLOWED_CONSTRAINT);
	}, self);

	self.profit = ko.pureComputed(function() {
		return (self.stake*self.odds).toFixed(2);
	}, self);
}