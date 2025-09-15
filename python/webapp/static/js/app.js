function ViewModel()
{
	var self = this;
	self.sureBets = ko.observableArray([]);
	self.executedBets = ko.observableArray([]);
	self.tradingBet = ko.observable();
	self.shownExecutedBet = ko.observable();
	self.hasTradingBet = ko.observable(false);
	self.statistics = new Statistics();
	self.bookmakers = [new Bookmaker("William Hill", true, "williamhill.jpg", "primary", [100], [100]), 
	                   new Bookmaker("bet365", true, "bet365.png", "success", [100, 103.7], [5, 5, 5]),
	                   new Bookmaker("Interwetten", false, "interwetten.gif", "warning", [100], [-4.9])];
	self.currentTime = ko.observable();
	self.tradingTime = ko.observable(0);
	self.lowerYieldThreshold = ko.observable(DEFAULT_LOWER_YIELD_THRESHOLD).extend({ required: true, min: 0, max: 99, number: true });
	self.upperYieldThreshold = ko.observable(DEFAULT_UPPER_YIELD_THRESHOLD).extend({ required: true, min: 0, max: 1000, number: true });
	self.maximumTotalStake = ko.observable(DEFAULT_MAXIMUM_STAKE_AMOUNT_EUROS).extend({ required: true, min: 1, max: 100, number: true });
	self.betExpirationTime = ko.observable(DEFAULT_BET_EXPIRATION_TIME_SECONDS).extend({ required: true, min: 1, max: 60, number: true });
	self.timeToCheckExpiredBets = ko.observable(DEFAULT_TIME_TO_CHECK_EXPIRATION_SECONDS).extend({ required: true, min: 1, max: 60, number: true });
	self.maximumBetAge = ko.observable(DEFAULT_MAXIMUM_BET_AGE_ALLOWED_SECONDS).extend({ required: true, min: 1, max: 60, number: true });
	self.sureBetsToShow = ko.observable(DEFAULT_NUMBER_OF_SURE_BETS_TO_SHOW).extend({ required: true, min: 1, max: 10, number: true });
	self.throttlingControlGap = ko.observable(DEFAULT_THROTTLING_CONTROL_MILLISECONDS).extend({ required: true, min: 1, max: 10, number: true });
	self.timeBetweenBetsToAlarm = ko.observable(DEFAULT_ALARM_SOUND_TIME_BETWEEN_BETS_SECONDS).extend({ required: true, min: 1, max: 60, number: true });
	self.checkScoresRequired = ko.observable(DEFAULT_CHECK_SCORES_REQUIRED);
	self.filterDoublesGames = ko.observable(DEFAULT_FILTER_DOUBLES_GAMES);
	self.automaticPilot = ko.observable(DEFAULT_AUTOMATIC_PILOT);
	self.errors = ko.validation.group([self.lowerYieldThreshold, 
	                                   self.upperYieldThreshold,
	                                   self.maximumTotalStake,
	                                   self.betExpirationTime,
	                                   self.timeToCheckExpiredBets,
	                                   self.maximumBetAge,
	                                   self.sureBetsToShow,
	                                   self.throttlingControlGap,
	                                   self.timeBetweenBetsToAlarm]);
	self.lastSureBetTimestamp = (new Date()).getTime();
	self.allowedSports = [TENNIS_KEY, FOOTBALL_KEY];
	self.report = ko.observable();
	self.normalizationCache = ko.observableArray([]);
	self.countDown = ko.observable(false);

	self.pageTitle = ko.pureComputed(function() {
		return TITLE_HEADER + " (" + self.sureBets().length + " bets)";
	}, self);

	self.cacheKeyOrderedList = ko.pureComputed(function() {
		orderedList = [];
		ko.utils.arrayForEach(self.normalizationCache(), function(sportCache) {
			ko.utils.arrayForEach(sportCache.entities, function(entityCache) {
				ko.utils.arrayForEach(entityCache.games, function(gameEntry) {
					orderedList.push(gameEntry.key);
				});
			});
		});
		orderedList.sort();
		return orderedList;
	}, self);

	self.totalBalance = ko.pureComputed(function() {
		total = 0;
		ko.utils.arrayForEach(self.bookmakers, function(bookmaker) {
			if (bookmaker.balanceHistory().length > 0)
				total += bookmaker.balanceHistory()[0];
		});
		return total;
	}, self);

	self.totalStake = ko.pureComputed(function() {
		total = 0;
		ko.utils.arrayForEach(self.bookmakers, function(bookmaker) {
			total += bookmaker.totalStake();
		});
		return total;
	}, self);

	self.totalProfit = ko.pureComputed(function() {
		total = 0;
		ko.utils.arrayForEach(self.bookmakers, function(bookmaker) {
			total += bookmaker.totalProfit();
		});
		return total;
	}, self);

	self.totalProfitRate = ko.pureComputed(function() {
		return 100*self.totalProfit()/self.totalStake();
	}, self);

	self.totalNumberOfBets = ko.pureComputed(function() {
		total = 0;
		ko.utils.arrayForEach(self.bookmakers, function(bookmaker) {
			total += bookmaker.numberOfBets();
		});
		return total;
	}, self);

	self.totalStakeExecutedBets = ko.pureComputed(function() {
		total = 0;
		ko.utils.arrayForEach(self.executedBets(), function(executedBet) {
			total += executedBet.stake;
		});
		return total;
	}, self);

	self.totalProfitExecutedBets = ko.pureComputed(function() {
		total = 0;
		ko.utils.arrayForEach(self.executedBets(), function(executedBet) {
			total += executedBet.profit;
		});
		return total;
	}, self);

	self.totalProfitPercentageExecutedBets = ko.pureComputed(function() {
		return self.totalProfitExecutedBets()*100/self.totalStakeExecutedBets();
	}, self);

	self.tableStyle = ko.pureComputed(function() {
		if (self.sureBets().length > 0 && self.sureBets()[0].bets.length == 3)
			return "table table-bordered table-striped3";
		return "table table-bordered table-striped";
	}, self);

	self.init = function() {
		setInterval(self.checkExpiration, self.timeToCheckExpiredBets()*1000);
		setInterval(self.checkAutomaticPilot, KEEP_ALIVE_TIME_MINUTES*60*1000);
		self.sendAggregatesRequest();
		self.sendCacheRequest();
		//self.addMockBoundedBookmaker("William Hill", {holder: "John Smith", upperBound: 4.75-0.05});
		//self.addMockBoundedBookmaker("William Hill", {holder: "BN Railways = Kalighat MS", upperBound: 4.33-0.05});
		//self.addMock();
	}

	// Operations
	self.addSureBet = function(jsonObject) {
		thresholds = [self.lowerYieldThreshold(), self.upperYieldThreshold()];
		sureBet = new SureBet(jsonObject, self.bookmakers, thresholds, 
		                      self.maximumTotalStake(), self.betExpirationTime(), 
		                      self.maximumBetAge(), self.checkScoresRequired(), self.filterDoublesGames());
		if (self.sureBets().length > self.sureBetsToShow())
			self.sureBets.splice(self.sureBetsToShow(), self.sureBets().length-self.sureBetsToShow());
		if (sureBet.isValid()) {
			self.sureBets.unshift(sureBet);
			self.statistics.addYield(sureBet.yield);
			self.playAlarm();
		}
	}

	self.playAlarm = function() {
		var currentTime = (new Date()).getTime();
		var delta = currentTime-self.lastSureBetTimestamp;
		if (delta > self.timeBetweenBetsToAlarm()*1000)
			$('#audio-alarm').trigger('play');
		self.lastSureBetTimestamp = currentTime;
	}

	self.checkExpiration = function() {
		for (var index = self.sureBets().length-1; index >= 0; index--) {
			sureBet = self.sureBets()[index];
			if (sureBet.hasExpired())
				self.sureBets.remove(sureBet);
		}
	}

	self.checkAutomaticPilot = function() {
		if (self.automaticPilot()) {
			self.countDown(true);
			var delay = Math.floor((Math.random() * KEEP_ALIVE_RANDOM_GAP_SECONDS) + 1);
			showLogMessage("Keep alive will be launch automatically in seconds: " + delay);
			setTimeout(self.keepAlive, delay * 1000);
		}
		else
			console.log("Automatic pilot has ignored the keep alive command.");
	}

	self.keepAlive = function() {
		self.countDown(false);
		if (!self.hasTradingBet()) {
			console.log("Requesting keep alive for William Hill, bet365 and Interwetten");
			self.resetTimer();
			self.sendRequestAction("check", {}, "William Hill");
			self.sendRequestAction("refresh", {}, "bet365");
			self.sendRequestAction("check", {}, "bet365");
			self.sendRequestAction("refresh", {}, "Interwetten");
			self.sendRequestAction("check", {}, "Interwetten");
			ko.utils.arrayForEach(self.bookmakers, function(bookmaker) {
				if (bookmaker.name == "William Hill")
					bookmaker.recordActionRequest("check");
				else if (bookmaker.name == "bet365") {
					bookmaker.recordActionRequest("check");
					bookmaker.recordActionRequest("refresh");
				}
				else if (bookmaker.name == "Interwetten") {
					bookmaker.recordActionRequest("check");
					bookmaker.recordActionRequest("refresh");
				}
			});
		}
		else
			console.log("Keep alive aborted: a sure bet is being traded.");
	}

	self.doCommonAction = function(action, options) {
		console.log("Action requested for all the bookmakers: " + action);
		self.sendRequestAction(action, options, "*");
		ko.utils.arrayForEach(self.bookmakers, function(bookmaker) {
			bookmaker.recordActionRequest(action);
		});
	}

	self.doBookmakerAction = function(action, options) {
		bookmaker = this;
		console.log("Action requested: " + action + " - Bookmaker: " + bookmaker.name);
		self.sendRequestAction(action, options, bookmaker.name);
		bookmaker.recordActionRequest(action);
	}

	self.sendRequestAction = function (action, options, destination) {
		message = {"action": action, "destination": destination};
		if (options && Object.keys(options).length > 0)
			message["options"] = options;
		self.sendMessage(message);
	}

	self.sendMessage = function (message) {
		var request = $.ajax({
			type: "POST",
			url: "/sender",
			data: JSON.stringify(message),
			contentType: "application/json; charset=utf-8",
			dataType: "json"
		});
	}

	self.dispatchResponse = function (message) {
		if ($.inArray(message["action"], ["prepare", "bet", "cancel"]) > -1)
			self.handleTradingResponse(message);
		else if (message["action"] == "get-balance")
			self.handleBalanceResponse(message);
		else if (message["action"] == "get-transaction-list")
			self.handleTransactionListResponse(message);
		else
			console.log("Unknown message from trader. Message content: <" + JSON.stringify(message) + ">");
	}

	self.handleTradingResponse = function (message) {
		success = self.tradingBet().processResponseAction(message);
		if (success != null) {
			self.statistics.registerAttempt(message["action"], success);
		}
	}

	self.handleBalanceResponse = function (message) {
		if (self.isSuccessfulResponse(message)) {
			bookmaker =  ko.utils.arrayFirst(self.bookmakers, function(item) {
				return item.name.indexOf(message['bookmaker']) != -1;
			});
			bookmaker.updateBalance(message['balance']);
		}
	}

	self.handleTransactionListResponse = function (message) {
		if (self.isSuccessfulResponse(message)) {
			bookmaker =  ko.utils.arrayFirst(self.bookmakers, function(item) {
				return item.name.indexOf(message['bookmaker']) != -1;
			});
			bookmaker.removeTransactions();
			for (var index = 0; index < message["transactions"].length; index++) {
				jsonObject = message["transactions"][index];
				bookmaker.addTransaction(jsonObject);
			}
		}
	}

	self.isSuccessfulResponse = function (message) {
		success = (message['response'] == 'OK')
		if (!success)
			console.log("Action <" + message["action"] + "> failed for bookmaker <" + message['bookmaker'] + ">");
		return success;
	}

	self.trade = function (sureBet) {
		if (!self.hasTradingBet()) {
			self.tradingBet(new TradingBet(sureBet, self.bookmakers));
			self.hasTradingBet(true);
		}
		else
			console.log("Just a sure bet can be traded at the same time");
	}

	self.requestTradingAction = function(action) {
		if (action.method == "delete") {
			self.tradingBet(null);
			self.hasTradingBet(false);
		}
		else if (action.method == "exclude") {
			self.tradingBet().excludeHolders();
			self.tradingBet(null);
			self.hasTradingBet(false);
		}
		else if ($.inArray(action.method, ["prepare", "bet", "cancel"]) > -1) {
			message = self.tradingBet().requestAction(action.method);
			self.sendMessage(message);
		}
		else
			console.log("Unsupported action for trading bet: " + action.method);
	}

	self.resetTimer = function () {
		self.tradingTime(0);
	}

	this.showElement = function (element) {
		if (element.nodeType === 1)
			$(element).hide().fadeIn("fast");
	};
 
	this.hideElement = function (element) {
		if (element.nodeType === 1)
			$(element).fadeOut("fast", function() { $(element).remove(); });
	};

	self.saveConfig = function() {
		console.log("Yield Lower Bound changed:               " + self.lowerYieldThreshold());
		console.log("Yield Upper Bound changed:               " + self.upperYieldThreshold());
		if (self.upperYieldThreshold() <= self.lowerYieldThreshold())
			console.log("Unbounded Upper Yield");
		console.log("Maximum Total Stake changed:             " + self.maximumTotalStake());
		console.log("Bet Expiration Time changed:             " + self.betExpirationTime());
		console.log("Time To Check Expired Bets changed:      " + self.timeToCheckExpiredBets());
		console.log("Maximum Bet Age changed:                 " + self.maximumBetAge());
		console.log("Number of Sure Bets to Show changed:     " + self.sureBetsToShow());
		console.log("Throttling Control Gap changed:          " + self.throttlingControlGap());
		console.log("Time Between Bets to Sound Alarm changed:" + self.timeBetweenBetsToAlarm());
		console.log("Check Different Scores Required:         " + self.checkScoresRequired());
	}

	self.buildSearchFilter = function() {
		filter = '';
		fromDate = $('#search-fromDate').val();
		toDate = $('#search-toDate').val();
		bookmaker = $('#search-bookmaker').val();
		sport = $('#search-sport').val();
		isFinished = $('#search-finished').is(':checked');
		isPending = $('#search-pending').is(':checked');
		if (fromDate != '')
			filter = (filter == '') ? '?from=' + fromDate : filter + '&from=' + fromDate;
		if (toDate != '')
			filter = (filter == '') ? '?to=' + toDate: filter + '&to=' + toDate;
		if (bookmaker != 'All')
			filter = (filter == '') ? '?bookmaker=' + bookmaker: filter + '&bookmaker=' + bookmaker;
		if (sport != 'All')
			filter = (filter == '') ? '?sport=' + sport: filter + '&sport=' + sport;
		if ((isFinished && !isPending) || (!isFinished && isPending))
			filter = (filter == '') ? '?finished=' + isFinished: filter + '&finished=' + isFinished;
		console.log("Search filter: " + filter);
		return filter;
	}

	self.sendSearchRequest = function() {
		self.executedBets.removeAll();
		$.ajax({
			dataType:'json',
			type: 'GET',
			url: '/api/bets' + self.buildSearchFilter()
		}).success(self.handleSearchResponse).error(self.handleAjaxErrors);
	}

	self.handleSearchResponse = function(data) {
		console.log("Ajax response received for searchExecutedBets");
		numberOfItems = (data && data['response']) ? data['response'].length : 0;
		for (var index = 0; index < numberOfItems; index++)
			self.executedBets.push(new ExecutedBet(data['response'][index]));
	}

	self.handleAjaxErrors = function(data) {
		console.log("Error occurs in Ajax request");
	}

	self.registerWinnings = function (executedBet) {
		console.log("Registering winnings for: " + executedBet.id);
		$.ajax({
			dataType:'json',
			type: 'PUT',
			contentType: 'application/x-www-form-urlencoded',
			url: '/api/bets/' + executedBet.id + '/win/'
		}).success(self.updateExecutedBetResponse).error(self.handleAjaxErrors);
	}

	self.editExecutedBet = function (executedBet) {
		console.log("Editing executed bet: " + ko.toJSON(executedBet));
		$.ajax({
			dataType:'json',
			data: ko.toJS(executedBet),
			type: 'PUT',
			contentType: 'application/x-www-form-urlencoded',
			url: '/api/bets/' + executedBet.id + '/'
		}).success(self.editExecutedBetResponse).error(self.handleAjaxErrors);
	}

	self.editExecutedBetResponse = function (data) {
		console.log("Editing executed bet response received: " + ko.toJSON(data));
		$('#bet-modal').modal('toggle');
		self.sendSearchRequest();
	}

	self.cancelExecutedBet = function (executedBet) {
		console.log("Canceling bet for: " + executedBet.id);
		$.ajax({
			dataType:'json',
			type: 'PUT',
			contentType: 'application/x-www-form-urlencoded',
			url: '/api/bets/' + executedBet.id + '/cancel/'
		}).success(self.updateExecutedBetResponse).error(self.handleAjaxErrors);
	}

	self.updateExecutedBetResponse = function(data) {
		console.log("Ajax response received for updateExecutedBet");
		numberOfItems = (data && data['response']) ? data['response'].length : 0;
		for (var index = 0; index < numberOfItems; index++)
			console.log(data['response'][index]);
		self.sendSearchRequest();
	}

	self.deleteExecutedBet = function (executedBet) {
		console.log("Deleting executed bet: " + executedBet.id);
		$.ajax({
			dataType:'json',
			type: 'DELETE',
			contentType: 'application/x-www-form-urlencoded',
			url: '/api/bets/' + executedBet.id + '/'
		}).success(self.deleteExecutedBetResponse).error(self.handleAjaxErrors);
	}

	self.deleteExecutedBetResponse = function(data) {
		console.log("Ajax response received for deleteExecutedBet");
		self.sendSearchRequest();
	}

	self.showExecutedBet = function(executedBet) {
		console.log("Showing details for bet: " + executedBet.id);
		self.shownExecutedBet(executedBet);
		$('#bet-modal').modal('show');
	}

	self.sendAggregatesRequest = function() {
		$.ajax({
			dataType:'json',
			type: 'GET',
			url: '/api/bookmakers/'
		}).success(self.handleAggregatesResponse).error(self.handleAjaxErrors);
	}

	self.handleAggregatesResponse = function(data) {
		console.log("Ajax response received for sendAggregatesRequest");
		numberOfItems = (data && data['response']) ? data['response'].length : 0;
		for (var index = 0; index < numberOfItems; index++) {
			bookmaker =  ko.utils.arrayFirst(self.bookmakers, function(item) {
				return item.name.indexOf(data['response'][index]['_id']) != -1;
			});
			console.log("Updating aggregates for bookmaker: " + bookmaker.name);
			bookmaker.totalStake(parseFloat(data['response'][index]['total'].toFixed(2)));
			bookmaker.totalProfit(parseFloat(data['response'][index]['profit'].toFixed(2)));
			bookmaker.numberOfBets(data['response'][index]['count']);
		}
	}

	self.sendCacheRequest = function() {
		self.normalizationCache.removeAll();
		$.ajax({
			dataType:'json',
			type: 'GET',
			url: '/api/normalization-keys/'
		}).success(self.handleCacheResponse).error(self.handleAjaxErrors);
	}

	self.handleCacheResponse = function(data) {
		console.log("Ajax response received for sendCacheRequest");
		numberOfItems = (data && data['response']) ? data['response'].length : 0;
		console.log("Number of items in cache: " + numberOfItems);
		for (var idx = 0; idx < numberOfItems; idx++)
			self.normalizationCache.push(new SportCache(data['response'][idx]));
	}

	self.updateCacheEntry = function() {
		newValue = $('#cache-new-value').val();
		key = $('#cache-key').val();
		request = {'new_value': newValue};
		$.ajax({
			type: 'PUT',
			url: '/api/normalization-keys/' + key + '/',
			data: request
		}).success(self.handleUpdateCacheEntryResponse).error(self.handleAjaxErrors);
	}

	self.handleUpdateCacheEntryResponse = function(data) {
		console.log("Ajax response received for updateCacheEntry");
	}

	self.cleanNormalizationCache = function() {
		$.ajax({
			type: 'PUT',
			url: '/api/normalization-keys/clean/'
		}).success(self.handleCleanCacheResponse).error(self.handleAjaxErrors);
	}

	self.handleCleanCacheResponse = function(data) {
		self.normalizationCache.removeAll();
		console.log("Ajax response received for cleanNormalizationCache");
	}

	self.sendReportRequest = function() {
		self.report(null);
		$.ajax({
			dataType: 'json',
			type: 'GET',
			url: '/api/report/' + self.buildReportQueryString()
		}).success(self.handleReportResponse).error(self.handleAjaxErrors);
	}

	self.buildReportQueryString = function() {
		queryString = '';
		fields = $('#report-fields').val();
		axis = $('#report-axis').val();
		sorting = $('#report-sort').val();
		if (fields != '')
			queryString = (queryString == '') ? '?fields=' + fields : queryString + '&fields=' + fields;
		if (axis != '')
			queryString = (queryString == '') ? '?axis=' + axis: queryString + '&axis=' + axis;
		if (sorting != '')
			queryString = (queryString == '') ? '?sort=' + sorting: queryString + '&sort=' + sorting;
		console.log("Report request query string: " + queryString);
		return queryString;
	}

	self.handleReportResponse = function(data) {
		console.log("Ajax response received for sendReportRequest");
		numberOfItems = (data && data['response']) ? data['response'].length : 0;
		self.report(data);
	}

	self.removeExcludedHolder = function(bookmaker, holder) {
		if (bookmaker.excludedHolders.indexOf(holder) > -1) {
			bookmaker.excludedHolders.remove(holder);
			console.log("Holder <" + holder + "> removed from excluded list for bookmaker <" + bookmaker.name + ">");
		}
		else
			console.log("Holder <" + holder + "> not found in bookmaker <" + bookmaker.name + ">");
	}

	self.removeBoundedHolder = function(bookmaker, constraint) {
		if (bookmaker.boundedHolders.indexOf(constraint) > -1) {
			bookmaker.boundedHolders.remove(constraint);
			console.log("Holder <" + constraint.holder + "> removed from bounded list for bookmaker <" + bookmaker.name + ">");
		}
		else
			console.log("Holder <" + constraint.holder + "> not found in bookmaker <" + bookmaker.name + ">");
	}

	// For testing purposes
	self.addMock = function() {
		today = new Date();
		day = today.getDate();
		month = today.getMonth() + 1;
		year = today.getFullYear();
		if (day < 10)
			day = '0' + day;
		if (month < 10)
			month = '0'+ month;
		currentDate = year + '/' + month + '/' + day + ' ' + today.toLocaleTimeString();
		jsonText = '{"yield":19.431279620853093,"bets":[{"raw":{"timestamp": "' + currentDate + '", "scores":[0,1],"raw_names":["Isak Arvidsson","Giovanni Lapentti"],"bookmaker":"bet365","players":["ISAK ARVIDSSON","GIOVANNI LAPENTTI"],"event_start_time":"2015\/07\/19 00:00","event_current_part":0,"sport":"Tennis","odds":{"GIOVANNI LAPENTTI":1.44,"ISAK ARVIDSSON":2.62},"suspended":false,"live":true,"competition":"NA"},"amount":82.63838862559242,"holder":{"name":"GIOVANNI LAPENTTI","type":"Away"},"bookmaker":"bet365","odds":1.44},{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["Isak Arvidsson","Giovanni Lapentti"],"bookmaker":"William Hill","players":["ISAK ARVIDSSON","GIOVANNI LAPENTTI"],"event_start_time":"2015\/07\/19 00:00","event_current_part":2,"sport":"Tennis","odds":{"GIOVANNI LAPENTTI":1.08,"ISAK ARVIDSSON":7.0},"suspended":false,"live":true,"competition":"SkiStar Swedish Open - ATP Bastad (Fase previa),Ganador del partido"},"amount":17.361611374407583,"holder":{"name":"ISAK ARVIDSSON","type":"Home"},"bookmaker":"William Hill","odds":7.0}]}';
		jsonText = '{"yield":19.431279620853093,"bets":[{"raw":{"timestamp": "' + currentDate + '", "scores":[0,1],"raw_names":["Everton","Watford"],"bookmaker":"Sportium","players":["Everton","Watford"],"event_start_time":"2015\/07\/19 00:00","event_current_part":1,"sport":"Football","odds":{"Everton":1.44,"Watford":2.62,"Draw":2.62},"suspended":false,"live":true,"competition":"Premier League"},"amount":16.0,"holder":{"name":"Everton","type":"Home"},"bookmaker":"Sportium","odds":6.5},{"raw":{"timestamp": "' + currentDate + '", "scores":[0,1],"raw_names":["Everton","Watford"],"bookmaker":"William Hill","players":["Everton","Watford"],"event_start_time":"2015\/07\/19 00:00","event_current_part":1,"sport":"Football","odds":{"Everton":1.08,"Watford":7.0,"Draw":2.62},"suspended":false,"live":true,"competition":"Premier League"},"amount":34.0,"holder":{"name":"Draw","type":"Draw"},"bookmaker":"William Hill","odds":3.1},{"raw":{"timestamp": "' + currentDate + '", "scores":[0,1],"raw_names":["Everton","Watford"],"bookmaker":"William Hill","players":["Everton","Watford"],"event_start_time":"2015\/07\/19 00:00","event_current_part":1,"sport":"Football","odds":{"Everton":1.08,"Watford":7.0,"Draw":2.62},"suspended":false,"live":true,"competition":"Premier League"},"amount":50.0,"holder":{"name":"Watford","type":"Away"},"bookmaker":"William Hill","odds":2.1}]}';
		jsonText = '{"yield":20.40332147093712,"bets":[{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BN Railways","Kalighat MS"],"bookmaker":"WilliamHill","event_current_minute":31,"players":["BN RAILWAYS","KALIGHAT MS"],"event_start_time":"2015\/08\/17 00:00","sport":"Football","odds":{"KALIGHAT MS":1.57,"Draw":3.5,"BN RAILWAYS":5.5},"suspended":false,"live":true,"competition":"India - Calcutta Premier Division,Ganador del partido"},"amount":34.40094899169632,"holder":{"name":"Draw","type":"Draw"},"bookmaker":"William Hill","odds":3.5},{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BN Railway","Kalighat"],"bookmaker":"Sportium","event_current_minute":30,"players":["BN RAILWAY","KALIGHAT"],"event_start_time":"2015\/08\/17 00:00","event_current_part":1,"sport":"Football","odds":{"BN RAILWAY":2.5,"KALIGHAT":2.9,"Draw":2.75},"suspended":false,"live":true,"competition":"NA"},"amount":41.518386714116254,"holder":{"name":"KALIGHAT","type":"Away"},"bookmaker":"Sportium","odds":2.9},{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BNR FC","Kalighat MS"],"bookmaker":"bet365","event_current_minute":31,"players":["BNR FC","KALIGHATMS"],"event_start_time":"2015\/08\/17 00:00","sport":"Football","odds":{"KALIGHAT MS":1.57,"BNR FC":5.0,"Draw":3.75},"suspended":false,"live":true,"competition":"India - Liga de Calcuta"},"amount":24.080664294187425,"holder":{"name":"BNR FC","type":"Home"},"bookmaker":"bet365","odds":5.0}]}'
		jsonText = '{"yield":20.40332147093712,"bets":[{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BN Railways","Kalighat MS"],"bookmaker":"WilliamHill","event_current_minute":31,"players":["BN RAILWAYS","KALIGHAT MS"],"event_start_time":"2015\/08\/17 00:00","sport":"Football","odds":{"KALIGHAT MS":1.57,"Draw":3.5,"BN RAILWAYS":5.5},"suspended":false,"live":true,"competition":"India - Calcutta Premier Division,Ganador del partido"},"amount":50.00000000000000,"holder":{"name":"Draw","type":"Draw"},"bookmaker":"William Hill","odds":3.5},{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BN Railway","Kalighat"],"bookmaker":"Sportium","event_current_minute":30,"players":["BN RAILWAY","KALIGHAT"],"event_start_time":"2015\/08\/17 00:00","event_current_part":1,"sport":"Football","odds":{"BN RAILWAY":2.5,"KALIGHAT":2.9,"Draw":2.75},"suspended":false,"live":true,"competition":"NA"},"amount":25.000000000000000,"holder":{"name":"KALIGHAT","type":"Away"},"bookmaker":"Sportium","odds":5.9},{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BNR FC","Kalighat MS"],"bookmaker":"bet365","event_current_minute":31,"players":["BNR FC","KALIGHATMS"],"event_start_time":"2015\/08\/17 00:00","sport":"Football","odds":{"KALIGHAT MS":1.57,"BNR FC":5.0,"Draw":3.75},"suspended":false,"live":true,"competition":"India - Liga de Calcuta"},"amount":25.000000000000000,"holder":{"name":"BNR FC","type":"Home"},"bookmaker":"bet365","odds":5.0}]}'
		jsonText = '{"yield":20.40332147093712,"bets":[{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BN Railways","Kalighat MS"],"bookmaker":"WilliamHill","event_current_minute":31,"players":["BN RAILWAYS","KALIGHAT MS"],"event_start_time":"2015\/08\/17 00:00","sport":"Football","odds":{"KALIGHAT MS":1.57,"Draw":3.5,"BN RAILWAYS":5.5},"suspended":false,"live":true,"competition":"India - Calcutta Premier Division,Ganador del partido"},"amount":33.33333333333333,"holder":{"name":"Draw","type":"Draw"},"bookmaker":"William Hill","odds":4.5},{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BN Railway","Kalighat"],"bookmaker":"Sportium","event_current_minute":30,"players":["BN RAILWAY","KALIGHAT"],"event_start_time":"2015\/08\/17 00:00","event_current_part":1,"sport":"Football","odds":{"BN RAILWAY":2.5,"KALIGHAT":2.9,"Draw":2.75},"suspended":false,"live":true,"competition":"NA"},"amount":33.333333333333333,"holder":{"name":"KALIGHAT","type":"Away"},"bookmaker":"Sportium","odds":5.9},{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BNR FC","Kalighat MS"],"bookmaker":"bet365","event_current_minute":31,"players":["BNR FC","KALIGHATMS"],"event_start_time":"2015\/08\/17 00:00","sport":"Football","odds":{"KALIGHAT MS":1.57,"BNR FC":5.0,"Draw":3.75},"suspended":false,"live":true,"competition":"India - Liga de Calcuta"},"amount":33.333333333333333,"holder":{"name":"BNR FC","type":"Home"},"bookmaker":"bet365","odds":5.0}]}'
		jsonText = '{"yield":20.40332147093712,"bets":[{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BN Railways","Kalighat MS"],"bookmaker":"WilliamHill","event_current_minute":31,"players":["BN RAILWAYS","KALIGHAT MS"],"event_start_time":"2015\/08\/17 00:00","sport":"Football","odds":{"KALIGHAT MS":1.57,"Draw":3.5,"BN RAILWAYS":5.5},"suspended":false,"live":true,"competition":"India - Calcutta Premier Division,Ganador del partido"},"amount":34.40094899169632,"holder":{"name":"Draw","type":"Draw"},"bookmaker":"William Hill","odds":3.5},{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BN Railway","Kalighat"],"bookmaker":"Sportium","event_current_minute":30,"players":["BN RAILWAY","KALIGHAT"],"event_start_time":"2015\/08\/17 00:00","event_current_part":1,"sport":"Football","odds":{"BN RAILWAY":2.5,"KALIGHAT":2.9,"Draw":2.75},"suspended":false,"live":true,"competition":"NA"},"amount":41.518386714116254,"holder":{"name":"KALIGHAT","type":"Away"},"bookmaker":"Sportium","odds":2.9},{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BNR FC","Kalighat MS"],"bookmaker":"bet365","event_current_minute":31,"players":["BNR FC","KALIGHATMS"],"event_start_time":"2015\/08\/17 00:00","sport":"Football","odds":{"KALIGHAT MS":1.57,"BNR FC":5.0,"Draw":3.75},"suspended":false,"live":true,"competition":"India - Liga de Calcuta"},"amount":24.080664294187425,"holder":{"name":"BNR FC","type":"Home"},"bookmaker":"Interwetten","odds":5.0}]}'
		jsonText = '{"yield":20.40332147093712,"bets":[{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BN Railways","Kalighat MS"],"bookmaker":"WilliamHill","event_current_minute":31,"players":["BN RAILWAYS","KALIGHAT MS"],"event_start_time":"2015\/08\/17 00:00","sport":"Football","odds":{"KALIGHAT MS":1.57,"Draw":3.5,"BN RAILWAYS":5.5},"suspended":false,"live":true,"competition":"India - Calcutta Premier Division,Ganador del partido"},"amount":50.00000000000000,"holder":{"name":"Draw","type":"Draw"},"bookmaker":"William Hill","odds":3.5},{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BN Railway","Kalighat"],"bookmaker":"Sportium","event_current_minute":30,"players":["BN RAILWAY","KALIGHAT"],"event_start_time":"2015\/08\/17 00:00","event_current_part":1,"sport":"Football","odds":{"BN RAILWAY":2.5,"KALIGHAT":2.9,"Draw":2.75},"suspended":false,"live":true,"competition":"NA"},"amount":25.000000000000000,"holder":{"name":"KALIGHAT","type":"Away"},"bookmaker":"Sportium","odds":5.9},{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BNR FC","Kalighat MS"],"bookmaker":"bet365","event_current_minute":31,"players":["BNR FC","KALIGHATMS"],"event_start_time":"2015\/08\/17 00:00","sport":"Football","odds":{"KALIGHAT MS":1.57,"BNR FC":5.0,"Draw":3.75},"suspended":false,"live":true,"competition":"India - Liga de Calcuta"},"amount":25.000000000000000,"holder":{"name":"BNR FC","type":"Home"},"bookmaker":"Interwetten","odds":5.0}]}'
		jsonText = '{"yield":20.40332147093712,"bets":[{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BN Railways","Kalighat MS"],"bookmaker":"WilliamHill","event_current_minute":31,"players":["BN RAILWAYS","KALIGHAT MS"],"event_start_time":"2015\/08\/17 00:00","sport":"Football","odds":{"KALIGHAT MS":1.57,"Draw":3.5,"BN RAILWAYS":5.5},"suspended":false,"live":true,"competition":"India - Calcutta Premier Division,Ganador del partido"},"amount":33.33333333333333,"holder":{"name":"Draw","type":"Draw"},"bookmaker":"William Hill","odds":4.5},{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BN Railway","Kalighat"],"bookmaker":"Sportium","event_current_minute":30,"players":["BN RAILWAY","KALIGHAT"],"event_start_time":"2015\/08\/17 00:00","event_current_part":1,"sport":"Football","odds":{"BN RAILWAY":2.5,"KALIGHAT":2.9,"Draw":2.75},"suspended":false,"live":true,"competition":"NA"},"amount":33.333333333333333,"holder":{"name":"KALIGHAT","type":"Away"},"bookmaker":"Sportium","odds":5.9},{"raw":{"timestamp":"' + currentDate + '","scores":[0,1],"raw_names":["BNR FC","Kalighat MS"],"bookmaker":"bet365","event_current_minute":31,"players":["BNR FC","KALIGHATMS"],"event_start_time":"2015\/08\/17 00:00","sport":"Football","odds":{"KALIGHAT MS":1.57,"BNR FC":5.0,"Draw":3.75},"suspended":false,"live":true,"competition":"India - Liga de Calcuta"},"amount":33.333333333333333,"holder":{"name":"BNR FC","type":"Home"},"bookmaker":"Interwetten","odds":5.0}]}'
		jsonText = '{"yield":280.86,"bets":[{"raw":{"timestamp": "' + currentDate + '", "scores":[0,0],"raw_names":["John Smith","John Doe"],"bookmaker":"William Hill","players":["JOHN SMITH","JOHN DOE"],"event_start_time":"2015\/12\/11 00:00","event_current_part":0,"sport":"Tennis","odds":{"JOHN SMITH":7,"JOHN DOE":1.3},"suspended":false,"live":true,"competition":"NA"},"amount":51.39,"holder":{"name":"JOHN SMITH","type":"Home"},"bookmaker":"William Hill","odds":7.0},{"raw":{"timestamp":"' + currentDate + '","scores":[0,0],"raw_names":["John Smith","John Doe"],"bookmaker":"bet365","players":["JOHN SMITH","JOHN DOE"],"event_start_time":"2015\/12\/11 00:00","event_current_part":1,"sport":"Tennis","odds":{"JOHN SMITH":1.08,"JOHN DOE":7.4},"suspended":false,"live":true,"competition":"SkiStar Swedish Open - ATP Bastad (Fase previa),Ganador del partido"},"amount":48.61,"holder":{"name":"JOHN DOE","type":"Away"},"bookmaker":"bet365","odds":7.4}]}';
		jsonObject = JSON.parse(jsonText);
		self.addSureBet(jsonObject);
	}

	self.addMockBoundedBookmaker = function(bookmaker, constraint) {
		boundedBookmaker =  ko.utils.arrayFirst(self.bookmakers, function(item) {
			return item.name.indexOf(bookmaker) != -1;
		});
		boundedBookmaker.boundedHolders.push({holder: constraint.holder, upperBound: constraint.upperBound});
	}
};

$(document).ready(function () {

	var viewModel = new ViewModel();

	// Loading templates
	var templates = ['trading', 'bookmakers', 'statistics', 'search', 'accounting', 'reports', 'configuration'];
	var remainingTemplates = templates.length;
	templates.forEach(function(template){
		"use strict";
		$.get('static/views/'+ template + '.html').then(function(data){
			$('#' + template + '-section').append(data);
			remainingTemplates--;
			if (!remainingTemplates)
				ko.applyBindings(viewModel);
		});
	});
	ko.applyBindings(viewModel, $('head')[0]); // to update the title

	// Setting date pickers
	$('a[href=#search-section]').each(function () {
		var $this = $(this);
		$this.on('shown.bs.tab', function () {
			$('#fromDatePicker').datepicker({ format: 'yyyy/mm/dd', autoclose: true, clearBtn: true, todayHighlight: true });
			$('#fromDatePicker').datepicker('update', new Date());
			$('#toDatePicker').datepicker({ format: 'yyyy/mm/dd', autoclose: true, clearBtn: true, todayHighlight: true });
		});
	});

	viewModel.init();

	// Subscription to the sure bet stream event
	var lastSureBetTimestamp = (new Date()).getTime()-5;
	var sureBetChannel = new EventSource('/stream');
	sureBetChannel.onmessage = function (event) {
		if (isNaN(event.data)) {
			//console.log("Sure Bet Event received: " + event.data);
			var start = (new Date()).getTime();
			var delta = start-lastSureBetTimestamp;
			if (delta > viewModel.throttlingControlGap()) {
				jsonObject = JSON.parse(event.data);
				viewModel.addSureBet(jsonObject);
				var end = (new Date()).getTime();
				lastSureBetTimestamp = end;
				//console.log('Processing time for a new sure bet (ms): ' + (end - start));
			}
			else
				console.log('\tThrottling control: Sure bet ignored. Time since last sure bet (ms): ' + delta);
		}
	};

	// Subscription to the trading stream event
	var traderChannel = new EventSource('/trader');
	traderChannel.onmessage = function (event) {
		if (isNaN(event.data)) {
			//console.log("Trader Event received: " + event.data);
			message = JSON.parse(event.data);
			viewModel.dispatchResponse(message);
		}
	}
});
