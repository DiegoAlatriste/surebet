package es.surebet.stream.odds;

import backtype.storm.task.OutputCollector;
import backtype.storm.task.TopologyContext;
import backtype.storm.topology.OutputFieldsDeclarer;
import backtype.storm.topology.base.BaseRichBolt;
import backtype.storm.tuple.Tuple;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import es.surebet.message.SureBetMessage;
//import es.surebet.notification.EmailSender;


import java.util.List;
import java.util.Map;

//import javax.mail.MessagingException;


import redis.clients.jedis.Jedis;

/**
 * A bolt that send sure bets found to a Redis channel.<br/>
 */
public class SureBetNotifierBolt extends BaseRichBolt
{
	private static final Logger LOG = LoggerFactory.getLogger(SureBetNotifierBolt.class);
	private static final String SURE_BET_CHANNEL = "SureBets";
	// place holder to keep the connection to redis
	transient Jedis redis;

	@Override
	public void prepare(Map                     map,
	                    TopologyContext         topologyContext,
	                    OutputCollector         outputCollector)
	{
		// instantiate a Redis connection
		LOG.info("Preparing subscription to Redis");
		String ip = "localhost";
		int port = 6379;
		redis = new Jedis(ip, port);
	}

	@Override
	public void execute(Tuple tuple)
	{
		String jsonMessage = tuple.getStringByField("surebet");
		try
		{
			// Build an object from the JSON message
			SureBetMessage surebet = new SureBetMessage(jsonMessage);
			LOG.info("New surebet found <" + jsonMessage + ">");
			redis.publish(SURE_BET_CHANNEL, surebet.toString());
			LOG.debug("Sure bet sent to a Redis channel");
		}
		catch (Exception e)
		{
			LOG.error("Error sending sure bet notification " + jsonMessage, e);
		}
	}

	@Override
	public void cleanup()
	{
		try
		{
			LOG.info("Closing Redis connections");
			redis.close();
		}
		catch (Exception e)
		{
			LOG.error("Error cleaning up the bolt connections", e);
		}
	}

	public void declareOutputFields(OutputFieldsDeclarer declarer)
	{
		// nothing to add - since it is the final bolt
	}
}
