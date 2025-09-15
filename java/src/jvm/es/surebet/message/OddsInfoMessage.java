package es.surebet.message;

import java.text.ParseException;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.StringTokenizer;

import org.json.simple.JSONArray;
import org.json.simple.JSONObject;
import org.json.simple.JSONValue;
import org.slf4j.LoggerFactory;
import org.slf4j.Logger;

import es.surebet.normalization.BestMatch;
import es.surebet.normalization.ClassificationAlgorithm;

public class OddsInfoMessage implements OddsMessage
{
	static Logger LOG = LoggerFactory.getLogger(OddsInfoMessage.class);
	private Calendar timestamp;
	private String sport;
	private String bookmaker;
	private String competition;
	private Calendar startDateTime;
	private boolean live;
	private boolean suspended;
	private List<String> players;
	private Map<String, Double> odds;
	private String rawMessage;

	public OddsInfoMessage(String jsonMessage) throws ParseException
	{
		this.rawMessage = jsonMessage;
		JSONObject jsonObject = (JSONObject) JSONValue.parse(jsonMessage);
		this.live = "true".equalsIgnoreCase(jsonObject.get("live").toString());
		this.suspended = "true".equalsIgnoreCase(jsonObject.get("suspended").toString());

		String timestamp = jsonObject.get("timestamp").toString();
		this.timestamp = Calendar.getInstance();
		SimpleDateFormat dateFormat = new SimpleDateFormat("yyyy/MM/dd HH:mm:ss");
		this.timestamp.setTime(dateFormat.parse(timestamp));

		String gameDate = jsonObject.get("event_start_time").toString();
		this.startDateTime = Calendar.getInstance();
		dateFormat = new SimpleDateFormat("yyyy/MM/dd HH:mm");
		this.startDateTime.setTime(dateFormat.parse(gameDate));

		this.sport = jsonObject.get("sport").toString();
		if (jsonObject.get("competition") != null)
			this.competition = jsonObject.get("competition").toString();
		else
			this.competition = null;
		this.bookmaker = jsonObject.get("bookmaker").toString();

		this.players = new ArrayList<String>();
		JSONArray players = (JSONArray) jsonObject.get("players");
		for (Object player : players)
		{
			this.players.add(player.toString());
		}

		this.odds = new HashMap<String, Double>();
		if (!this.suspended)
		{
			HashMap<String, Object> tempMap = (HashMap) jsonObject.get("odds");
			// "odds" json entry can be {"team1": "NA", "team2": 1.0, "Draw": "NA"} 
			for (String key: tempMap.keySet())
				if (tempMap.get(key) instanceof Double)
					this.odds.put(key, (Double)tempMap.get(key));			
		}
	}

	@Override
	public String getGameDay()
	{
		SimpleDateFormat dateFormatter = new SimpleDateFormat("yyyy-MM-dd");
		return dateFormatter.format(this.getStartDateTime().getTime());
	}

	public String getPersistanceKey()
	{
		String players = "";
		for (String player : this.players)
		{
			players += player + ":";
		}
		return NORMALIZATION_PERSISTANCE_KEY_PREFIX + ":" + this.getBookmaker() + ":" + this.getSport() + ":" + players.substring(0, players.length()-1);
	}

	public String getCandidatesPersistanceKey()
	{
		return GAME_PERSISTANCE_KEY_PREFIX + ":" + this.getSport() + ":" + this.getGameDay();
	}

	public String getOddsPersistanceKey(String normalizedGameDescription)
	{
		String gameType = this.isLive() ? "live" : "future";
		return ODDS_PERSISTANCE_KEY_PREFIX + ":" + this.getSport() + ":" + gameType + ":" + normalizedGameDescription;
	}

	@Override
	public String getGameDescription()
	{
		String players = "";
		for (String player : this.players)
		{
			players += player + "#-#";
		}
		return players.substring(0, players.length()-3);
	}

	public BestMatch normalizeGame(Set<String> candidateGames)
	{
		String game = this.getGameDescription();
		double maximum = 0d;
		String bestCandidate = "";
		LOG.debug("Game to normalize <" + this.getGameDescription() + ">");
		ClassificationAlgorithm algorithm = new ClassificationAlgorithm();
		for (String candidate: candidateGames)
		{
			double probability = algorithm.calculateProbability(game, candidate, sport);
			LOG.debug("Candidate <" + candidate + "> has a probability of <" + probability + ">");
			if (probability > maximum)
			{
				maximum = probability;
				bestCandidate = candidate;
			}
		}
		LOG.debug("Best match <" + bestCandidate + "> has a probability of <" + maximum + ">");
		return new BestMatch(game, bestCandidate, maximum);
	}


	public List<String> getNormalizedPlayers(String normalizedGameDescription)
	{
		List<String> players = new ArrayList<String>();
		if (normalizedGameDescription != null)
		{
			StringTokenizer tokens = new StringTokenizer(normalizedGameDescription, "#-#");
			while (tokens.hasMoreTokens())
			{
				String player = tokens.nextToken();
				players.add(player);
			}
		}
		return players;
	}

	public long getPersitanceExpiration()
	{
		// Some bookmakers doesn't show the event start time
		return (System.currentTimeMillis() + 6*60*60*1000)/1000;
	}

	@Override
	public String toString()
	{
		return this.rawMessage;
	}

	@Override
	public Calendar getTimestamp() {
		return timestamp;
	}

	@Override
	public String getSport() {
		return sport;
	}

	@Override
	public String getBookmaker() {
		return bookmaker;
	}

	@Override
	public String getCompetition() {
		return competition;
	}

	@Override
	public Calendar getStartDateTime() {
		return startDateTime;
	}

	@Override
	public boolean isLive() {
		return live;
	}

	@Override
	public boolean isSuspended() {
		return suspended;
	}

	@Override
	public List<String> getPlayers() {
		return players;
	}

	@Override
	public Map<String, Double> getOdds() {
		return odds;
	}

	@Override
	public String getRawMessage() {
		return rawMessage;
	} 

	@Override
	public int getHoldersRequired() {
		return ("Football".equalsIgnoreCase(sport)) ? 3 : 2; 
	}
}
