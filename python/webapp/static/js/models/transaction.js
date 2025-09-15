// Class to represent an item recovered from the transation history page of a bookmaker
function Transaction(jsonObject) {
	var self = this;
	self.status = jsonObject["status"];
	self.players = jsonObject["players"];
	self.holder = jsonObject["holder"];
	self.odds = jsonObject["odds"];
	self.stake = jsonObject["stake"];
	self.profit = jsonObject["profit"];
	self.date = jsonObject["date"];
}