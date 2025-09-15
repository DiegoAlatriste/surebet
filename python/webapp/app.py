import json
import traceback
import datetime
import ast
import collections
from redis import StrictRedis
from pymongo import MongoClient, DESCENDING
from bson.objectid import ObjectId
from bson.json_util import dumps, loads, default
from flask import Flask, render_template, Response, request, jsonify, abort


app = Flask(__name__)
#app.debug = True
redis = StrictRedis(host='127.0.0.1', port=6379, db=0)
SUREBET_CHANNEL = "SureBets"
TRADER_CHANNEL = "Trader"

def surebet_stream():
	pubsub = redis.pubsub()
	pubsub.subscribe(SUREBET_CHANNEL)
	for message in pubsub.listen():
		if message["type"] == 'message':
			app.logger.info(message)
			yield 'data: %s\n\n' % message['data']

def trader_stream():
	pubsub = redis.pubsub()
	pubsub.subscribe(TRADER_CHANNEL)
	for message in pubsub.listen():
		if message["type"] == 'message':
			message_content = json.loads(message['data'])
			if "destination" in message_content:
				if message_content["destination"] == "Manager":
					app.logger.info(message_content)
					yield 'data: %s\n\n' % message["data"]

@app.route('/')
def show_homepage():
	return render_template("index.html")

@app.route('/stream')
def stream():
	return Response(surebet_stream(), mimetype="text/event-stream")

@app.route('/trader')
def trade():
	return Response(trader_stream(), mimetype="text/event-stream")

@app.route('/sender', methods=['POST'])
def sendMessage():
	response = "OK"
	app.logger.info("Sending action to web agents")
	try:
		messages = request.json
		if "destination" in messages:
			redis.publish(TRADER_CHANNEL, str(json.JSONEncoder().encode(messages)))
			app.logger.info("Message sent to the following listeners: <%s>" % messages["destination"])
		else:
			for destination in messages:
				message = messages[destination]
				redis.publish(TRADER_CHANNEL, str(json.JSONEncoder().encode(message)))
				app.logger.info("Message sent to destination <%s>: <%s>" % (destination, message))
	except:
		app.logger.info("Send message failed")
		app.logger.info(">>> traceback <<<")
		traceback.print_exc()
		app.logger.info(">>> end of traceback <<<")
		abort(500)
	return jsonify({"response": response})

@app.route('/api/')
def show_apidoc():
	return render_template("api.html")

@app.route('/api/bets/', methods=['GET', 'POST'])
def manage_bets():
	if request.method == 'GET':
		search_params = request.args
		bets = search_bets(search_params)
		return create_response(bets)
	else:
		# TODO Think if it is necessary
		bet = create_bet()
		return create_response(bet)

@app.route('/api/bets/<bet_id>/', methods=['GET', 'PUT', 'DELETE'])
def manage_bet(bet_id):
	if request.method == 'GET':
		bet = retrieve_bet(bet_id)
		return create_response(bet)
	elif request.method == 'PUT':
		updated_bet = update_bet(bet_id, request.form)
		return create_response(updated_bet)
	else:
		items_removed = delete_bet(bet_id)
		return create_response(items_removed)

@app.route('/api/bets/<bet_id>/win/', methods=['PUT'])
def manage_win(bet_id):
	bets_updated = register_bet_win(bet_id)
	return create_response(bets_updated)

@app.route('/api/bets/<bet_id>/cancel/', methods=['PUT'])
def manage_cancel(bet_id):
	bets_updated = cancel_bet(bet_id)
	return create_response(bets_updated)

@app.route('/api/bookmakers/', methods=['GET'])
def manage_bookmakers():
	bookmakers = retrieve_bookmakers_summary()
	return create_response(bookmakers)

@app.route('/api/bookmakers/<boomaker_name>/', methods=['GET'])
def manage_bookmaker(boomaker_name):
	bookmaker = retrieve_bookmaker_summary(boomaker_name)
	return create_response(bookmaker)

@app.route('/api/bookmakers/<boomaker_name>/bets/', methods=['GET'])
def manage_bookmaker_bets(boomaker_name):
	bets = retrieve_bets_for_bookmaker(boomaker_name)
	return create_response(bets)

@app.route('/api/report/', methods=['GET'])
def manage_report():
	aggregates = generate_report(request.args)
	return create_response(aggregates)

@app.route('/api/normalization-keys/', methods=['GET'])
def manage_normalization_keys():
	key_collection = get_normalization_keys()
	return create_response(key_collection)

@app.route('/api/normalization-keys/clean/', methods=['PUT'])
def manage_normalization_clean():
	clean_normalization_cache()
	return create_response({})

@app.route('/api/normalization-keys/<path:key>/', methods=['GET', 'PUT'])
def manage_normalization_key(key):
	if request.method == 'GET':
		key_value = redis.get(key)
		return create_response({'key': key, 'value': key_value})
	elif request.method == 'PUT':
		return create_response(update_normalization_key(key, request.form))

def create_response(object):
	return Response(dumps({'response': object}, default=default), mimetype='application/json')

def clean_normalization_cache():
	odds = redis.keys(pattern="odds*")
	games = redis.keys(pattern="games*")
	entities = redis.keys(pattern="normal*")
	keys = [] + odds + games + entities
	for key in keys:
		redis.delete(key)

def get_normalization_keys():
	keys = redis.keys(pattern="normal*")
	response = {}
	for key in keys:
		_, bookmaker, sport, team_home, team_away = tuple(key.split(':'))
		if sport not in response:
			response[sport] = {}
		key_value = redis.get(key)
		if key_value not in response[sport]:
			response[sport][key_value] = []
		response[sport][key_value].append({'bookmaker': bookmaker, 'game': "%s#-#%s" % (team_home, team_away), 'key': key})

	for sport in response:
		response[sport] = collections.OrderedDict(sorted(response[sport].items()))
	ordered_response = collections.OrderedDict(sorted(response.items()))

	return from_dict_to_JSON(ordered_response)

def from_dict_to_JSON(cache):
	json_object = []
	for sport in cache:
		item = {'sport': sport, 'entities': []}
		for entity in cache[sport]:
			sub_item = {'entity': entity, 'games': []}
			item['entities'].append(sub_item)
			for game in cache[sport][entity]:
				sub_item['games'].append(game)
		json_object.append(item)
	return json_object

def update_normalization_key(key, params):
	old_value = redis.get(key)
	new_value = params['new_value'] if 'new_value' in params else old_value
	result = redis.set(key, new_value)
	# redis.expireAt(key, expiration);
	# Remove entry in hset: odds:<sport>:live:<entity>
	# normal:Interwetten:Football:KASIMPASA:TRABZONSPOR
	_, bookmaker, sport, team_home, team_away = tuple(key.split(':'))
	odds_cache_key = "odds:%s:live:%s" % (sport, old_value)
	redis.hdel(odds_cache_key, bookmaker)
	return {'key': key, 'value': new_value}

def generate_report(params):
	fields = params['fields'].split(',') if 'fields' in params else []
	axis = params['axis'].split(',') if 'axis' in params else []
	sorting = params['sort'].split(',') if 'sort' in params else []
	pipeline_list = []
	project = generate_project_pipeline(fields, axis)
	if project:
		pipeline_list.append(project)
	group_by = generate_groupby_pipeline(fields, axis)
	if group_by:
		pipeline_list.append(group_by)
	order_by = generate_sort_pipeline(fields, axis, sorting)
	if order_by:
		pipeline_list.append(order_by)
	pipeline_str = "[%s]" % ",".join(pipeline_list)

	app.logger.info("Pipeline: %s" % pipeline_str)

	pipeline = ast.literal_eval(pipeline_str)
	bets_collection = get_bets_db()
	return [record for record in bets_collection.aggregate(pipeline)]

def generate_project_pipeline(fields, axis):
    items = []
    requires_project = False
    for column in axis:
        if 'time' in column:
            requires_project = True
            items.append("'%s': { '$%s': '$commitDateTime'}" % (column[5:], column[5:]))
        else:
            items.append("'%s': '$%s'" % (column, column))
    for field in fields:
        items.append("'%s': '$%s'" % (field, field))
    return None if not requires_project else "{'$project': {%s}}" % ", ".join(items)

def generate_groupby_pipeline(fields, axis):
    id_field = "'$%s'" % (get_feature_name(axis[0])) if len(axis) == 1 else "{%s}" % ", ".join(["'{0}': '${0}'".format(get_feature_name(item)) for item in axis])
    variables = ", ".join(["'%s': {'$sum': %s}" % (field, 1 if field == 'bets' else "'$%s'" % field) for field in fields])
    return "{'$group': {'_id': %s, %s}}" % (id_field, variables)

def generate_sort_pipeline(fields, axis, sorting):
	sort_by_list = ["'_id.%s': %d" % (get_feature_name(field), get_asc_desc(field)) if field in axis else "'%s': %d" % (get_feature_name(field), get_asc_desc(field)) for field in sorting]
	if len(sorting) == 0:
		return "{'$sort':{'_id': 1}}"
	elif len(axis) == 1 and len(sorting) == 1 and axis[0] in sorting[0]:
		return "{'$sort':{'_id': %d}}" % get_asc_desc(sorting[0])
	else:
		return "{'$sort':{%s}}" % (", ".join(sort_by_list))

def get_asc_desc(field):
	return -1 if field[0] == '-' else 1

def get_feature_name(field):
	feature = field[1:] if field[0] == '-' else field
	return feature if 'time.' not in feature else feature[5:]

def search_bets(search_params):
	search_filter = build_search_filter(search_params)
	response = {}
	bets_found = []
	for collection in get_bet_collections(search_params):
		for bet in collection.find(search_filter):
			bets_found.append(bet)
	bets_found.sort(key=lambda x: x['timestamp'], reverse=True)
	return bets_found

def build_search_filter(search_params):
	search_filter = {}
	if "from" in search_params or "to" in search_params:
		search_filter['timestamp'] = {}
	if "from" in search_params:
		search_filter['timestamp']['$gte'] = "%s 00:00:00" % search_params["from"]
	if "to" in search_params:
		search_filter['timestamp']['$lte'] = "%s 23:59:59" % search_params["to"]
	if "bookmaker" in search_params:
		search_filter['bookmaker'] = search_params['bookmaker']
	if "sport" in search_params:
		search_filter['sport'] = search_params['sport']
	if "finished" in search_params:
		search_filter['finished'] = (search_params["finished"] == "true")
	return search_filter

def create_bet():
	output = 'creating a new bet'
	return output

def retrieve_bet(bet_id):
	bets_collection = get_bets_db()
	bet = bets_collection.find_one({'_id': ObjectId(bet_id)})
	return bet

def update_bet(bet_id, data):
	bet = retrieve_bet(bet_id)
	bet['finished'] = (data['finished'] == "true")
	bet['odds'] = float(data['odds'])
	bet['stake'] = float(data['stake'])
	bet['profit'] = float(data['profit'])
	save_bet(bet)
	return bet

def delete_bet(bet_id):
	bet = retrieve_bet(bet_id)
	result = 0
	if bet:
		bets_collection = get_bets_db()
		rows_deleted = bets_collection.delete_one({"_id": ObjectId(bet_id)})
		result = rows_deleted.deleted_count
	return {'bets_removed' : result}

def register_bet_win(bet_id):
	bet = retrieve_bet(bet_id)
	bet['profit'] = round(bet['stake'] * bet['odds'] - bet['stake'], 2)
	save_bet(bet)
	bet_group = bet['betGroupId']
	set_finished(bet_group)
	return retreive_bet_group(bet_group)

def cancel_bet(bet_id):
	bet = retrieve_bet(bet_id)
	bet['finished'] = True
	bet['profit'] = 0
	save_bet(bet)
	return bet

def save_bet(bet):
	collection = get_bets_db()
	collection.save(bet)

def set_finished(bet_group):
	collection = get_bets_db()
	collection.update_many({'betGroupId': bet_group}, {'$set': {'finished': True}})

def retreive_bet_group(bet_group):
	bets_collection = get_bets_db()
	bets_found = []
	for bet in bets_collection.find({'betGroupId': bet_group}):
		bets_found.append(bet)
	return bets_found

def retrieve_bets_for_bookmaker(boomaker_name):
	bets_collection = get_bets_db()
	bets_found = []
	for bet in bets_collection.find({'bookmaker': boomaker_name}):
		bets_found.append(bet)
	return bets_found

def retrieve_bookmakers_summary():
	bets_collection = get_bets_db()
	pipeline = [{'$group': {'_id': "$bookmaker", 'total':{'$sum': '$stake'}, 'profit':{'$sum': '$profit'}, 'count': { '$sum': 1 }}}]
	bookmakers = []
	for bookmaker in bets_collection.aggregate(pipeline):
		bookmakers.append(bookmaker)
	return bookmakers

def retrieve_bookmaker_summary(boomaker_name):
	bookmakers = retrieve_bookmakers_summary()
	for bookmaker in bookmakers:
		if bookmaker['_id'] == boomaker_name:
			return bookmaker
	return {}

def get_bets_db():
	collection_name = "bets.%d" % datetime.datetime.now().year
	return get_collection(collection_name)

def get_collection(collection_name):
	client = MongoClient('mongodb://192.168.56.40:27017', connect=False)
	return client.projects[collection_name]

def get_bet_collections(search_params):
	lower_bound = datetime.datetime.now().year
	upper_bound = datetime.datetime.now().year + 1
	if "from" in search_params:
		lower_bound = int(search_params["from"][0:4])
	if "to" in search_params:
		upper_bound = int(search_params["to"][0:4]) + 1
	app.logger.info("From: %s -> To: %s" % (lower_bound, upper_bound))
	return [get_collection("bets.%d" % year) for year in range(lower_bound, upper_bound)]

if __name__ == '__main__':
	app.run(threaded=True, host='0.0.0.0')
