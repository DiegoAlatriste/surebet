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

import es.surebet.message.MessageConverter;
import es.surebet.message.OddsMessage;
import es.surebet.normalization.BestMatch;

import java.text.ParseException;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;

import redis.clients.jedis.Jedis;

/**
 * A bolt that normalizes the teams in a game.<br/>
 * Redis keys used in this bolt:
 * <ul> 
 * <li><b>game:&lt;sport&gt;:&lt;day as yyyy/MM/dd&gt;</b> is a Set
 * that contains every sport game to be played that day.</li>
 * <li><b>normal:&lt;bookmaker&gt;:&lt;sport&gt;:&lt;player1 name in bookmaker&gt;:&lt;player2 name in bookmaker&gt;:...</b>
 * Store the normalization for the game in this bookmaker
 * </li>
 * <li><b>config:sports:bookmakers</b>
 * It is a hasmap storing the reference bookmaker (value) for a sport (key)
 * </li>
 * <li><b>odds:&lt;sport&gt;:&lt;live|future&gt;:&lt;normalized-game-description&gt;</b>
 * is a Hash with a key for each bookmaker and with value the last JSON message</li>
 * </ul>
 * Example command to see the content of the first key in Redis client:
 * <pre>SMEMBERS scheduled-game:Football:2015-04-21</pre>
 * Sample response:
 * <ol>
 * <li>"Racing Avellaneda#-#Banfield"</li>
 * <li>"Lokeren#-#Waasland Beveren"</li>
 * <li>"Estoril#-#Oporto"</li>
 * <li>"Genk#-#Standard Lieja"</li>
 * <li>"Valencia#-#Athletic Bilbao"</li>
 * <li>"Nordsjelland#-#Copenhague"</li>
 * <li>"Gremio#-#Internacional"</li>
 * <li>"Real Sociedad#-#Atletico Madrid"</li>
 * <li>"Inter Milan#-#Verona"</li>
 * <li>"PSG#-#Olympique Marsella"</li>
 * </ol>
 * Example command to see the content of the second key in Redis client:
 * <pre>GET "bwin:Football:Roma:Torino"</pre>
 * Sample response:
 * <pre>AS Roma#-#Torino</pre>
 */
public class TeamsNormalizerBolt extends BaseRichBolt
{
	private static final Logger LOG = LoggerFactory.getLogger(TeamsNormalizerBolt.class);
	private static final String REFERENCE_BOOKMAKERS_KEY = "config:sports:bookmakers";
	Map<String, String> referenceBookmakers;
	OutputCollector collector;
	// place holder to keep the connection to redis
	transient Jedis redis;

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

		referenceBookmakers = new HashMap<String, String>();
		referenceBookmakers.putAll(redis.hgetAll(REFERENCE_BOOKMAKERS_KEY));
	}

	private void checkAndSaveGame(OddsMessage message)
	{
		String sport = message.getSport();
		String bookmaker = message.getBookmaker();
		if (referenceBookmakers.get(sport).equalsIgnoreCase(bookmaker))
		{
			// Get value from Redis for key="games:<sport>:<day as yyyy/MM/dd>"
			String redisKey = message.getCandidatesPersistanceKey();
			String gameValue = message.getGameDescription();

			if (redis.exists(redisKey))
			{
				// Check if game is present in the set of games for that very day
				if (!redis.sismember(redisKey, gameValue))
				{
					LOG.debug("New game entry <" + gameValue + "> added to <" + redisKey + ">");
					redis.sadd(redisKey, gameValue);
				}
			}
			else
			{
				// If key doesn't exist, we must create it
				long expiration = message.getPersitanceExpiration();
				LOG.info("Creating the key <" + redisKey + "> expiring at " + expiration);
				redis.sadd(redisKey, gameValue);
				redis.expireAt(redisKey, expiration);
			}				
		}
	}

	public String getNormalizationFromCache(OddsMessage message)
	{
		// Get normalization key from Redis for key="<bookmaker>:<sport>:<player1>:<player2>:..."
		String redisKey = message.getPersistanceKey();
		String normalization = null;
		if (redis.exists(redisKey))
		{
			normalization = redis.get(redisKey);
			LOG.debug("Normalization for game <" + message.getGameDescription() + 
			         "> in cache <" + normalization + ">");
		}
		return normalization;
	}

	public BestMatch normalize(OddsMessage message)
	{
		// Get game candidates from Redis
		String candidatesRedisKey = message.getCandidatesPersistanceKey();
		Set<String> candidates = redis.smembers(candidatesRedisKey);

		// Calculate the best match among candidates
		BestMatch bestMatch = null;
		if (candidates != null && candidates.size() > 0) { 
			bestMatch = message.normalizeGame(candidates);
			if (bestMatch.isValid())
			{
				// Saving the normalized description in Redis
				String redisKey = message.getPersistanceKey();
				long expiration = message.getPersitanceExpiration();
				redis.set(redisKey, bestMatch.getBestCandidate());
				redis.expireAt(redisKey, expiration);
			}
			else
				LOG.info("Invalid normalization: {\"" + message.getBookmaker() + 
				         "\",\"" + message.getSport() + "\"," + bestMatch.toString() + "}");
		}

		return bestMatch;
	}

	public void removeOddsFromCache(OddsMessage oddsInfo, String normalizedGameDescription)
	{
		// Get value from Redis for key="<sport>:<live|future>:<normalized-game>"
		String redisKey = oddsInfo.getOddsPersistanceKey(normalizedGameDescription);

		// Remove entry value from hashkey for the bookmaker
		// Specified fields that do not exist within this hash are ignored. 
		// If key does not exist, it is treated as an empty hash and this command returns 0.
		Long modified = redis.hdel(redisKey, oddsInfo.getBookmaker());
		if (modified.longValue() > 0)
			LOG.debug("The entry <" + oddsInfo.getBookmaker() + "> has been removed from hash-key <" + redisKey + ">");
	}

	@Override
	public void execute(Tuple tuple)
	{
		// Access the raw message
		String jsonMessage = tuple.getStringByField("message");

		try
		{
			// Create OddsMessage object from json 
			MessageConverter messageConverter = new MessageConverter(jsonMessage);
			OddsMessage oddsInfo = messageConverter.pop();
			String sport = oddsInfo.getSport();

			// If bookmaker is the Reference, save the games description as normalized one
			checkAndSaveGame(oddsInfo);

			// Get normalized game description from cache or run the algorithm
			String normalizedGameDescription = getNormalizationFromCache(oddsInfo);
			if (normalizedGameDescription == null)
			{
				BestMatch bestMatch = normalize(oddsInfo);
				if (bestMatch != null) {
					if (bestMatch.isValid())
						normalizedGameDescription = bestMatch.getBestCandidate();
					else
						LOG.debug("No normalizable game for <" + oddsInfo.getBookmaker() + ">: <" + oddsInfo.getGameDescription() + ">");
				}
				else
					LOG.info("No available candidates for <" + oddsInfo.getBookmaker() + ">: <" + oddsInfo.getGameDescription() + ">");
			}

			// Emit tuple just in case normalization is reliable and not suspended
			if (normalizedGameDescription != null)
			{
				if (oddsInfo.isSuspended())
					removeOddsFromCache(oddsInfo, normalizedGameDescription);
				else
					collector.emit(new Values(sport, normalizedGameDescription, oddsInfo.toString()));
			}
		}
		catch (ParseException e)
		{
			LOG.error("Error getting LiveOddsInfo from message " + jsonMessage, e);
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
		// Emit the original message adding the sport & normalized description
		declarer.declare(new Fields("sport",
		                            "normalized-game-description",
		                            "message"));
	}
}
