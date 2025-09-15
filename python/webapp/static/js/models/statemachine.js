// Class to represent the feasible flow among the states of a sure bet
function StateMachine() {
	var self = this;

  	self.deleteAction = new Action("Delete", "delete.png", "btn btn-sm btn-default", "glyphicon glyphicon-trash", "delete");
  	self.excludeHoldersAction = new Action("Exclude", "delete.png", "btn btn-sm btn-default", "glyphicon glyphicon-eye-close", "exclude");
	self.prepareAction = new Action("Prepare", "prepare.png", "btn btn-sm btn-info", "glyphicon glyphicon-play", "prepare");
	self.cancelAction = new Action("Cancel", "prepare.png", "btn btn-sm btn-warning", "glyphicon glyphicon-remove", "cancel");
	self.betAction = new Action("Bet", "bet.png", "btn btn-sm btn-success", "glyphicon glyphicon-ok", "bet");
	self.waitAction = new Action("Waiting", "waiting.gif", null, null);

	self.nextStatus = function(action, oks, kos, requests) {
		if (action == "prepare")
			return (oks == requests) ? "Prepared" : (kos < requests) ? "Failed" : "KO";
		else if (action == "cancel")
			return (oks == requests) ? "Cancelled" : "Failed";
		else if (action == "bet")
			return (oks == requests) ? "Bet" : "KO";
		else
			return "KO";
	}

	self.allowedActions = function(status) {
		actions = [];
		if (status == "Started")
		{
			actions.push(self.prepareAction);
			actions.push(self.excludeHoldersAction);
			actions.push(self.deleteAction);
		}
		else if (status == "Waiting")
		{
			actions.push(self.waitAction);
		}
		else if (status == "Prepared")
		{
			actions.push(self.betAction);
			actions.push(self.cancelAction);
		}
		else if (status == "Failed")
		{
			actions.push(self.cancelAction);
		}
		else if (status == "Cancelled")
		{
			actions.push(self.prepareAction);
			actions.push(self.deleteAction);
		}
		else if (status == "KO" || status == "Bet")
		{
			actions.push(self.deleteAction);
		}
		else
			console.log("Status unknown: " + status);

		return actions;
	}
}