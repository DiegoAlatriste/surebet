// Utility functions and Constants
var DEFAULT_MAXIMUM_STAKE_AMOUNT_EUROS = 15; // Maximum sum in euros of all stakes
var DEFAULT_LOWER_YIELD_THRESHOLD = 3; // Lower bound for yield threshold
var DEFAULT_UPPER_YIELD_THRESHOLD = 0; // Upper bound for yield threshold
var DEFAULT_BET_EXPIRATION_TIME_SECONDS = 7; // Time to live a sure bet before expiring
var DEFAULT_TIME_TO_CHECK_EXPIRATION_SECONDS = 2; // How often sure bet expiration check is executed
var DEFAULT_MAXIMUM_BET_AGE_ALLOWED_SECONDS = 5; // How long a sure bet lasts before being marked as expired
var DEFAULT_NUMBER_OF_SURE_BETS_TO_SHOW = 5; // Number of sure bets showed simultaneously
var DEFAULT_THROTTLING_CONTROL_MILLISECONDS = 2; // Number of milliseconds between sure bet messages to be processed
var DEFAULT_ALARM_SOUND_TIME_BETWEEN_BETS_SECONDS = 10;
var DEFAULT_CHECK_SCORES_REQUIRED = true;
var DEFAULT_FILTER_DOUBLES_GAMES = true;
var DEFAULT_AUTOMATIC_PILOT = true;
var KEEP_ALIVE_TIME_MINUTES = 12;
var KEEP_ALIVE_RANDOM_GAP_SECONDS = 30;
var TENNIS_KEY = "Tennis";
var FOOTBALL_KEY = "Football";
var INTEGER_CONSTRAINT = "int";
var MAXIMUM_STAKE_ALLOWED_CONSTRAINT = "max";
var DRAW_DESCRIPTION = "Draw";
var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
var DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
var TITLE_HEADER = "Sure Bet Trader";

var formatNumber = function(n) {
    return (n).toString().length == 1 ? "0" + n : n;
}

var getCurrentTime = function() {
	return (new Date()).toLocaleTimeString();
	//return new Date().toTimeString().replace(/(\d{2}:\d{2}).*/, "$1");
}

var getDrawDescription = function(players) {
	return players[0] + " = " + players[1];
}

var approximateStake = function(integerRequired, value) {
	return (integerRequired) ? Math.round(value) : Math.round(100*(5/100)*Math.round(100*value/5))/100;		
}

var showLogMessage = function(message) {
	logMessage = getCurrentTime() + " > " + message;
	$('#logger').prop('title', logMessage);
	if (logMessage.length > 102)
		logMessage = logMessage.substring(0, 102) + "...";
	$("#logger").text(logMessage);
	console.log(message);
}

var applyConstraint = function(bet, totalStakeUpperBound, cumulativeStake, cumulativePercentage) {
	stake = 0;
	if (bet.isIntegerConstrained()) {
		if (bet.constraint().isIntegerRequired()) {
			stake = Math.floor(bet.stake * totalStakeUpperBound);
			if (stake < bet.constraint().value)
				stake = bet.constraint().value;
			else
				totalStakeUpperBound -= (bet.stake * totalStakeUpperBound - stake);
			cumulativeStake += stake;
			cumulativePercentage += bet.stake;
		}
	}
	return {stake: stake, totalStakeUpperBound: totalStakeUpperBound, cumulativeStake: cumulativeStake, cumulativePercentage: cumulativePercentage};
}

var calculateStake = function(bet, totalStakeUpperBound, cumulativeStake, cumulativePercentage) {
	var stake = 0;
	if (bet.isIntegerConstrained()) {
		result = applyConstraint(bet, totalStakeUpperBound, cumulativeStake, cumulativePercentage);
		stake = result.stake;
		totalStakeUpperBound = result.totalStakeUpperBound;
		cumulativeStake = result.cumulativeStake;
		cumulativePercentage = result.cumulativePercentage;
	}
	else {
		stake = (cumulativePercentage > 0) ? bet.stake * (cumulativeStake) / cumulativePercentage : bet.stake * totalStakeUpperBound;
		if (stake > (totalStakeUpperBound-cumulativeStake))
			stake = totalStakeUpperBound-cumulativeStake;
		cumulativeStake += stake;
		cumulativePercentage += bet.stake;
	}
	bet.stake = approximateStake(false, stake);
	return {totalStakeUpperBound: totalStakeUpperBound, cumulativeStake: cumulativeStake, cumulativePercentage: cumulativePercentage};
}

var calculateStakes = function(bets, totalStakeUpperBound) {
	var cumulativeStake = 0
	var cumulativePercentage = 0

	totalStakeUpperBound = adjustTotalStakeUpperBound(bets, totalStakeUpperBound);

	var constrainedBets = bets.filter(function (bet) {return bet.isIntegerConstrained();});
	for (var idx = 0; idx < constrainedBets.length; idx++) {
		result = calculateStake(constrainedBets[idx], totalStakeUpperBound, cumulativeStake, cumulativePercentage);
		totalStakeUpperBound = result.totalStakeUpperBound;
		cumulativeStake = result.cumulativeStake;
		cumulativePercentage = result.cumulativePercentage;
	}

	var unconstrainedBets = bets.filter(function (bet) {return !(bet.isIntegerConstrained());});
	for (var idx = 0; idx < unconstrainedBets.length; idx++) {
		result = calculateStake(unconstrainedBets[idx], totalStakeUpperBound, cumulativeStake, cumulativePercentage);
		totalStakeUpperBound = result.totalStakeUpperBound;
		cumulativeStake = result.cumulativeStake;
		cumulativePercentage = result.cumulativePercentage;
	}

	return bets;
}
var adjustTotalStakeUpperBound = function(bets, totalStakeUpperBound) {
    var newUpperBound = totalStakeUpperBound;
    var boundConstrainedBets = bets.filter(function (bet) {return bet.isStakeBoundConstrained();});
	for (var idx = 0; idx < boundConstrainedBets.length; idx++) {
        if (boundConstrainedBets[idx].constraint().value < boundConstrainedBets[idx].stake * totalStakeUpperBound) {
            var upperBound = boundConstrainedBets[idx].constraint().value / boundConstrainedBets[idx].stake
            if (newUpperBound > upperBound)
                newUpperBound = upperBound
		}
	}
	return newUpperBound;
}

var mapDictionaryToArray = function(dictionary) {
	var result = [];
	for (var key in dictionary)
		if (dictionary.hasOwnProperty(key))
			result.push({ key: key, value: dictionary[key] }); 

	return result;
}

var getReportAxisValue = function(record, field, axisValues) {
	var key = (field.indexOf("time.") > -1) ? field.substring(5) : field;
	var value = (axisValues.length == 1) ? record['_id'] : record['_id'][key];
	if (field.indexOf("time.month") > -1)
		value = MONTHS[value-1];
	if (field.indexOf("time.dayOfWeek") > -1)
		value = DAYS[value-1];
	return value;
}