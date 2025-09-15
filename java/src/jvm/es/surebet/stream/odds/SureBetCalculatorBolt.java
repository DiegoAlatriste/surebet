package es.surebet.stream.odds;

import backtype.storm.task.OutputCollector;
import backtype.storm.task.TopologyContext;
import backtype.storm.topology.OutputFieldsDeclarer;
import backtype.storm.topology.base.BaseRichBolt;
import backtype.storm.tuple.Fields;
import backtype.storm.tuple.Tuple;
import backtype.storm.tuple.Values;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import es.surebet.domain.event.result.AbstractEventResult;
import es.surebet.domain.event.result.EventCombinedBookmakersResults;
import es.surebet.domain.event.result.Result;
import es.surebet.domain.holder.Holder;
import es.surebet.domain.surebet.SurebetResolver;
import es.surebet.domain.surebet.SurebetStrategy;
import es.surebet.message.MessageConverter;
import es.surebet.message.OddsMessage;
import es.surebet.message.SureBetMessage;

import java.text.ParseException;
import java.util.List;
import java.util.Map;

import redis.clients.jedis.Jedis;

/**
 * A bolt that run the sure bet algorithm.<br/>
 * Redis keys used in this bolt:
 * <ul>
 * <li><b>odds:&lt;sport&gt;:&lt;live|future&gt;:&lt;normalized-game-description&gt;</b>
 * is a Hash with a key for each bookmaker and with value the last JSON message</li> 
 * </ul>
 */
public class SureBetCalculatorBolt extends BaseRichBolt
{
	private static final Logger LOG = LoggerFactory.getLogger(SureBetCalculatorBolt.class);
	OutputCollector collector;
	transient SurebetStrategy surebet;
	// place holder to keep the connection to redis
	transient Jedis redis;
	transient int messageLiveThreshold;
	transient int messageFutureThreshold;

	@Override
	public void prepare(Map                     map,
	                    TopologyContext         topologyContext,
	                    OutputCollector         outputCollector)
	{
		// save the output collector for emitting tuples
		collector = outputCollector;

		// instantiate a Redis connection
		LOG.info("Preparing subscription to Redis");
		String ip = "localhost";
		int port = 6379;
		redis = new Jedis(ip, port);
		surebet = new SurebetStrategy() {			
			public boolean isSurebet(AbstractEventResult results) {
				double total = 0;
				for (Result result : results.getResults()) {
					total = total + (1/result.getOdd());
				}
				return total  < 1;
			}
		};
	}

	private void insertUpdateHashKey(String redisKey, OddsMessage oddsInfo)
	{
		boolean isNewKeyRequired = (!redis.exists(redisKey));

		// Always insert/update key for bookmaker
		redis.hset(redisKey, oddsInfo.getBookmaker(), oddsInfo.getRawMessage());

		if (isNewKeyRequired)
		{
			// If key doesn't exist, we must set its expiration date
			long expiration = oddsInfo.getPersitanceExpiration();
			redis.expireAt(redisKey, expiration);
			LOG.info("Creating the hash-key <" + redisKey + "> expiring at " + expiration);
		}
		else
			LOG.debug("The hash-key <" + redisKey + "> updated for entry <" + oddsInfo.getBookmaker() + ">");
	}

	private Map<String, String> updateAndGetOdds(OddsMessage oddsInfo, 
	                                             String normalizedGameDescription)
	{
		Map<String, String> odds = null;

		// Get value from Redis for key="<sport>:<live|future>:<normalized-game>"
		String redisKey = oddsInfo.getOddsPersistanceKey(normalizedGameDescription);

		// Insert or update hashkey with the new message
		insertUpdateHashKey(redisKey, oddsInfo);

		// Get the map with the odds for this game
		odds = redis.hgetAll(redisKey);
		String keys = "";
		for (String key : odds.keySet())
			keys += key + ":";
		LOG.debug("The hash-key <" + redisKey + "> contains <" + keys.substring(0,keys.length()-1) + ">");

		return odds;
	}

	/**
	 * Some check needs to be done. 
	 * In this case: 
	 * normal:bet365:Tennis:GARCIA/SREBOTNIK:ARRUABARRENA/BEGU	GARCIA/SREBOTNIK#-#ARRUABARRENA/BEGU
	 * normal:Marca Apuestas:Tennis:GARCIA C / SREBOTNIK K:ARRUABARRENA L / BEGU I-C	GARCIA/SREBOTNIK#-#ARRUABARRENA/BEGU
	 * when the HASH in redis contains something like:
	 *  vagrant@ubuntu1404-i386:/vagrant$ redis-cli HGETALL odds:Tennis:live:GARCIA/SREBOTNIK#-#ARRUABARRENA/BEGU
	 *  1) "Marca Apuestas"
	 *  2) {"event_current_part": 2, 
	 *      "timestamp": "2015/05/29 12:48:30", 
	 *      "odds": {"ARRUABARRENA L / BEGU I-C": 12.25, "GARCIA C / SREBOTNIK K": "NA"}, 
	 *      "competition": "ROLAND GARROS, PAR\\u00edS, FRANCIA, DOBLES - WTA (IR)", 
	 *      "players": ["GARCIA C / SREBOTNIK K", "ARRUABARRENA L / BEGU I-C"], 
	 *      "live": true, 
	 *      "event_start_time": "2015/05/29 00:00", 
	 *      "bookmaker": "Marca Apuestas", 
	 *      "suspended": false, 
	 *      "scores": [1, 0], 
	 *      "raw_names": ["Garcia C / Srebotnik K", "Arruabarrena L / Begu I-c"], 
	 *      "sport": "Tennis"}
	 * the algorithm produces a sure bet with a single bet:
	 * 2015/05/29 12:47:39	1125	Tennis	Away	ARRUABARRENA L / BEGU I-C(GARCIA C / SREBOTNIK K,ARRUABARRENA L / BEGU I-C) (ROLAND GARROS, PARÌS, FRANCIA, DOBLES - WTA (IR))	Marca Apuestas	10 Ä	12.25	1,0	NA
	 * The explanation might be a single entry in the Hash key in Redis with a NA in one of its options.
	 * This should be easy to check: resultsByHolder must contain at least one OddsInfo for
	 * Holder 
	 */
	private List<EventCombinedBookmakersResults> runSureBetAlgorithm(Map<String, String> odds)
			throws ParseException
	{
		MessageConverter messageConverter = new MessageConverter(odds);
		Map<Holder, List<Result>> resultsByHolder = messageConverter.convert();
		return new SurebetResolver().compute(resultsByHolder, surebet);
	}

	@Override
	public void execute(Tuple tuple)
	{
		// Access the tuple fields
		String sport = tuple.getStringByField("sport");
		String normalizedGameDescription = tuple.getStringByField("normalized-game-description");
		String jsonMessage = tuple.getStringByField("message");

		try
		{
			// Create OddsMessage object from json
			MessageConverter messageConverter = new MessageConverter(jsonMessage);
			OddsMessage oddsInfo = messageConverter.pop();

			// Keep updated Hash entries in Redis
			Map<String, String> odds = updateAndGetOdds(oddsInfo, normalizedGameDescription);

			// Run the sure bet algorithm over the latest odds stored in Redis
			List<EventCombinedBookmakersResults> sureBets = runSureBetAlgorithm(odds);
			LOG.debug("# sure bets found: " + sureBets.size());

			// Emit a tuple for each sure bet found
			for(EventCombinedBookmakersResults results: sureBets)
			{
				SureBetMessage message = new SureBetMessage(results);
				collector.emit(new Values(message.toString()));
			}					
		}
		catch (ParseException e)
		{
			LOG.error("Error getting LiveOddsInfo from message " + jsonMessage, e);
		}
		catch (Exception e)
		{
			LOG.error("Exception running algorithm from message " + jsonMessage, e);
		}
	}

	@Override
	public void cleanup()
	{
		LOG.info("Closing Redis connection");
		redis.close();
	}

	public void declareOutputFields(OutputFieldsDeclarer declarer)
	{
		// Emit the json version of the surebet
		declarer.declare(new Fields("surebet"));
	}
}
