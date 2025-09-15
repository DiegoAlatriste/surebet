// Class to represent the current state of a sport cache stored in redis
function SportCache(jsonObject) {
	var self = this;
	self.sport = jsonObject['sport'];
	self.entities = jsonObject['entities'].map(function(jsonEntity) { return new EntityCache(jsonEntity); });
}

// Class to represent the current state of a game cache stored in redis
function EntityCache(jsonObject) {
	var self = this;
	self.entity = jsonObject['entity'];
	self.games = jsonObject['games'].map(function(jsonGame) { return new GameCache(jsonGame); });
}

// Class to represent the game description stored in the cache stored in redis
function GameCache(jsonObject) {
	var self = this;
	self.game = jsonObject['game'];
	self.bookmaker = jsonObject['bookmaker'];
	self.key = jsonObject['key'];
}