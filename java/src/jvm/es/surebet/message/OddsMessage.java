package es.surebet.message;

import java.util.Calendar;
import java.util.List;
import java.util.Map;
import java.util.Set;

import es.surebet.normalization.BestMatch;

public interface OddsMessage {
	public final static String NORMALIZATION_PERSISTANCE_KEY_PREFIX = "normal";
	public final static String ODDS_PERSISTANCE_KEY_PREFIX = "odds";
	public final static String GAME_PERSISTANCE_KEY_PREFIX = "games";
	public String getRawMessage();
	public Map<String, Double> getOdds();
	public List<String> getPlayers();
	public boolean isLive();
	public boolean isSuspended();
	public Calendar getStartDateTime();
	public String getCompetition();
	public String getBookmaker();
	public String getSport();
	public Calendar getTimestamp();
	public String getGameDescription();
	public String getGameDay();
	public String toString();
	public String getPersistanceKey();
	public String getCandidatesPersistanceKey();
	public String getOddsPersistanceKey(String normalizedGameDescription);
	public long getPersitanceExpiration();
	public BestMatch normalizeGame(Set<String> candidateGames);
	public int getHoldersRequired();
}
