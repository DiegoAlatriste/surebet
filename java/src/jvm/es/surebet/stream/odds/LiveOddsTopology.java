package es.surebet.stream.odds;

import es.surebet.stream.RedisPubSubSpout;
import backtype.storm.Config;
import backtype.storm.LocalCluster;
import backtype.storm.StormSubmitter;
import backtype.storm.topology.TopologyBuilder;
import backtype.storm.tuple.Fields;

/**
 * storm jar target/es-surebet-stream-0.0.1-SNAPSHOT-jar-with-dependencies.jar es.surebet.stream.odds.LiveOddsTopology
 * @author Rafa
 *
 */
public class LiveOddsTopology
{
	public static void main(String[] args) throws Exception
    {
		String topologyName = "live-odds";
		// Redis config
        String host = "localhost";
        int port = 6379;
        String channel = "live-odds";

        TopologyBuilder builder = new TopologyBuilder();
        // Reading messages from PubSub channel in Redis - parallelism of 1
        builder.setSpout("live-odds-spout", new RedisPubSubSpout(host, port, channel), 2);

        // attach the report bolt using shuffle grouping - parallelism of 5
        builder.setBolt("teams-normalizer-bolt", new TeamsNormalizerBolt(), 6)
               .shuffleGrouping("live-odds-spout");

        builder.setBolt("surebet-calculator-bolt", new SureBetCalculatorBolt(), 8)
               .fieldsGrouping("teams-normalizer-bolt", new Fields("sport","normalized-game-description"));

        builder.setBolt("surebet-notifier-bolt", new SureBetNotifierBolt(), 2)
               .shuffleGrouping("surebet-calculator-bolt");

        // create the default config object
        Config conf = new Config();

        // set the config in debugging mode
        conf.setDebug(false);

        if (args != null && args.length > 0)
        {
            // run it in a live cluster
            // set the number of workers for running all spout and bolt tasks
            conf.setNumWorkers(2);

            // create the topology and submit with config
            StormSubmitter.submitTopology(args[0], conf, builder.createTopology());
        }
        else
        {
            // run it in a simulated local cluster
            // set the number of threads to run - similar to setting number of workers in live cluster
            conf.setMaxTaskParallelism(3);

            // create the local cluster instance
            LocalCluster cluster = new LocalCluster();

            // submit the topology to the local cluster
            cluster.submitTopology(topologyName, conf, builder.createTopology());

            // let the topology run for 1000*600 seconds. note topologies never terminate!
            // Utils.sleep(1000*1800);

            // now kill the topology
            // cluster.killTopology(topologyName);

            // we are done, so shutdown the local cluster
            // cluster.shutdown();
        }
    }
}
