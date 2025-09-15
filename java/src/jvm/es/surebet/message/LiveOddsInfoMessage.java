package es.surebet.message;

import java.text.ParseException;
import java.util.ArrayList;
import java.util.List;

import org.json.simple.JSONArray;
import org.json.simple.JSONObject;
import org.json.simple.JSONValue;

public class LiveOddsInfoMessage extends OddsInfoMessage
{
	private long currentMinute;
	private List<Integer> scores;

	public LiveOddsInfoMessage(String jsonMessage) throws ParseException
	{
		super(jsonMessage);
		JSONObject jsonObject = (JSONObject) JSONValue.parse(jsonMessage);
		JSONArray scores = (JSONArray) jsonObject.get("scores");

		if (jsonObject.get("event_current_minute") == null || 
		    "NA".equalsIgnoreCase(jsonObject.get("event_current_minute").toString()))
			this.currentMinute = -1;
		else {
			try { this.currentMinute = (long) jsonObject.get("event_current_minute"); }
			catch (Exception e) { }
		}

		this.scores = new ArrayList<Integer>();
		for (Object score : scores)
		{
			this.scores.add(new Integer(score.toString()));
		}
	}

	public long getCurrentMinute() {
		return currentMinute;
	}

	public List<Integer> getScores() {
		return scores;
	}
}
