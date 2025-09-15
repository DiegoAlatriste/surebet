// Class to represent a doable action over a bet
function Action(name, logo, className, buttonIcon, method) {
	var self = this;
	self.name = name;
	self.logo = "/static/images/" + logo;
	self.className = className;
	self.icon = buttonIcon;
	self.method = method;

	self.isDoable = ko.pureComputed(function() {
		return (self.method != null);
	}, self);
}