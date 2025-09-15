// Class to represent a TradingBetItem executed and stored in the accounting system
function ExecutedBet(jsonObject) {
	var self = this;
	self.id = jsonObject["_id"]["$oid"];
	self.betGroupId = jsonObject["betGroupId"];
	self.odds = ko.observable(jsonObject["odds"]);
	self.stake = jsonObject["stake"];
	self.yield = jsonObject["potentialYield"];
	self.profit = jsonObject["profit"];
	self.timestamp = jsonObject["timestamp"];
	self.sport = jsonObject["sport"];
	self.players = jsonObject["players"];
	self.finished = jsonObject["finished"];
	self.bookmaker = jsonObject["bookmaker"];
	self.holder = jsonObject["holder"];
	self.event = jsonObject["event"];

	self.formattedPlayers = ko.pureComputed(function() {
		if (self.players.length == 2)
			return self.holder + "<br/>" + self.players[0] + " <strong>vs</strong> " + self.players[1];
		else
			return self.holder + "<br/>" + self.players;
	}, self);

	self.details = ko.pureComputed(function() {
		return mapDictionaryToArray(self.event);
	}, self);

	self.formatDetailEntry = function(entry) {
		if (entry) {
			if (entry.key == "odds") {
				html = "";
				for (holder in entry.value)
					html += "<p>" + holder + " @ " + entry.value[holder] + "&euro;</p>";
				return html;
			}
			else if (entry.key == "scores")
				return entry.value[0] + " - " + entry.value[1];
			else if (entry.key == "detailed_scores") {
				return "<table border='0'><tbody><tr>" + entry.value[0].map(function(num) {  return "<td>&nbsp;" + num + "</td>"; }).join('') + 
				       "</tr><tr>" + entry.value[1].map(function(num) {  return "<td>&nbsp;" + num + "</td>"; }).join('') + "</tr></tbody></table>";
			}
			else if (entry.key == "raw_names")
				return entry.value[0] + " <b>vs</b> " + entry.value[1];
			else
				return entry.value;
		}
	}
}