// Class to represent all the relevant statistics about the application
function Statistics() {
	var self = this;
	self.yields = ko.observableArray([]);
	self.numberOfPrepareRequested = ko.observable(0);
	self.numberOfSuccessfulPrepare = ko.observable(0);
	self.numberOfBetRequested = ko.observable(0);
	self.numberOfSuccessfulBet = ko.observable(0);
	self.numberOfCancelRequested = ko.observable(0);
	self.numberOfSuccessfulCancel = ko.observable(0);

	self.numberOfSureBets = ko.pureComputed(function() {
		return self.yields().length;
	}, self);

	self.medianYield = ko.pureComputed(function() {
		if (self.yields().length == 0)
			return 0.0;
		self.yields().sort( function(a,b) {return a - b;} );
		half = Math.floor(self.yields().length/2);
		median = (self.yields().length % 2) ? self.yields()[half] : (self.yields()[half-1] + self.yields()[half]) / 2.0;
		return median;
	}, self);

	self.calculatePercentage = function(numerator, denominator) {
		return (denominator > 0) ? parseFloat(100*numerator/denominator) : 0;
	}

	self.prepareSuccessRatio = ko.pureComputed(function() {
		return self.calculatePercentage(self.numberOfSuccessfulPrepare(), self.numberOfPrepareRequested());
	}, self);

	self.betSuccessRatio = ko.pureComputed(function() {
		return self.calculatePercentage(self.numberOfSuccessfulBet(), self.numberOfBetRequested());
	}, self);

	self.cancelSuccessRatio = ko.pureComputed(function() {
		return self.calculatePercentage(self.numberOfSuccessfulCancel(), self.numberOfCancelRequested());
	}, self);

	self.addYield = function(yield) {
		self.yields.push(yield);
	}

	self.registerAttempt = function(action, success) {
		if (action == "prepare") {
			if (success)
				self.numberOfSuccessfulPrepare(self.numberOfSuccessfulPrepare() + 1);
			self.numberOfPrepareRequested(self.numberOfPrepareRequested() + 1);
		}
		else if (action == "cancel") {
			if (success)
				self.numberOfSuccessfulCancel(self.numberOfSuccessfulCancel() + 1);
			self.numberOfCancelRequested(self.numberOfCancelRequested() + 1);
		}
		else if (action == "bet") {
			if (success)
				self.numberOfSuccessfulBet(self.numberOfSuccessfulBet() + 1);
			self.numberOfBetRequested(self.numberOfBetRequested() + 1);
		}
		else
			console.log("Unknown action: " + action)
	}
}