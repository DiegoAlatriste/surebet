// Class to represent a bookmaker
function Bookmaker(name, multipleAllowed, logo, style, deposits, bonuses) {
	var self = this;
	self.name = name;
	self.style = style;
	self.multipleAllowed = multipleAllowed;
	self.logo = "/static/images/" + logo;
	self.deposits = deposits;
	self.totalDeposit = deposits.reduce(function(a, b, idx, array){ return a + b; });
	self.bonuses = bonuses;
	self.totalBonus = bonuses.reduce(function(a, b, idx, array){ return a + b; });
	self.balanceHistory = ko.observableArray([]);
	self.enabled = ko.observable(true);
	self.lastBalanceRequest = ko.observable("NA");
	self.lastTxRequest = ko.observable("NA");
	self.lastRefreshRequest = ko.observable("NA");
	self.lastCheckRequest = ko.observable("NA");
	self.excludedHolders = ko.observableArray([]);
	self.boundedHolders = ko.observableArray([]);
	self.transactions = ko.observableArray([]);
	self.totalStake = ko.observable(0);
	self.totalProfit = ko.observable(0);
	self.numberOfBets = ko.observable(0);

	self.formattedBalance = ko.pureComputed(function() {
		html = "NA";
		numberOfRecords = self.balanceHistory().length; 
		if (numberOfRecords > 0)
		{
			html = "<span class=\"" + self.getBalanceClass() + "\">" + self.balanceHistory()[0].toFixed(2) + " &euro;</span>";
			recordsToShow = (numberOfRecords <= 2) ? numberOfRecords : 2;
			for (var idx = 1; idx < recordsToShow; idx++)
				html += "&nbsp;&nbsp;" + self.balanceHistory()[idx].toFixed(2) + " &euro;";
		}
		return html;
	}, self);

	self.getHeaderClass = ko.pureComputed(function() {
		return "panel panel-" + self.style;
	}, self);

	self.getButtonClass = ko.pureComputed(function() {
		return "btn btn-" + self.style;
	}, self);

	self.getBalanceClass = ko.pureComputed(function() {
		return "label label-" + self.style;
	}, self);

	self.profitRate = ko.pureComputed(function() {
		return 100*self.totalProfit()/self.totalStake();
	}, self);

	self.recordActionRequest = function(action) {
		if (action == "get-balance")
			self.lastBalanceRequest(getCurrentTime());
		else if (action == "get-transaction-list")
			self.lastTxRequest(getCurrentTime());
		else if (action == "refresh")
			self.lastRefreshRequest(getCurrentTime());
		else if (action == "check")
			self.lastCheckRequest(getCurrentTime());
	}

	self.enable = function() {
		self.enabled(!self.enabled());
	}

	self.removeTransactions = function() {
		console.log("Transaction history reset for " + self.name);
		self.transactions.removeAll();
	}

	self.addTransaction = function(jsonObject) {
		console.log("Adding new transaction with object " + jsonObject);
		self.transactions.push(new Transaction(jsonObject));
	}

	self.updateBalance = function(balance) {
		if (!isNaN(balance)) {
			newBalance = parseFloat(balance);
			if (self.balanceHistory().length == 0 || (self.balanceHistory().length > 0 && self.balanceHistory()[0] != newBalance))
				self.balanceHistory.unshift(newBalance);
			else
				console.log("Balance update ignored: " + newBalance);
		}
		else
			console.log("The balance received is not a number: " + balance);
	}
}