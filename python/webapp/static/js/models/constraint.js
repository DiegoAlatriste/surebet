var Constraint = function(type, value) {
	this.type = type;
	this.value = value;
};

Constraint.prototype.isIntegerRequired = function() {
	return (this.type == INTEGER_CONSTRAINT);
}