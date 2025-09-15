package es.surebet.message;

import java.util.ArrayList;
import java.util.List;

import org.json.simple.JSONArray;
import org.json.simple.JSONObject;
import org.json.simple.JSONValue;

import es.surebet.domain.event.result.EventCombinedBookmakersResults;
import es.surebet.domain.event.result.Result;
import es.surebet.domain.holder.Holder;
import es.surebet.domain.holder.NaiveHolderImpl;

public class SureBetMessage {

	List<SureBetMessagePart> messageParts;
	String gameDescription;
	Double yield;

	public SureBetMessage(String jsonMessage)
	{
		messageParts = new ArrayList<SureBetMessagePart>();

		JSONObject jsonObject = (JSONObject) JSONValue.parse(jsonMessage);
		yield = (Double) jsonObject.get("yield");

		JSONArray bets = (JSONArray) jsonObject.get("bets");
		String home = "";
		String away = "";
		for (Object bet : bets)
		{
			JSONObject jsonPart = (JSONObject) bet;
			JSONObject holder = (JSONObject) jsonPart.get("holder");
			if (Holder.HOME.equalsIgnoreCase(holder.get("type").toString()))
				home = holder.get("name").toString();
			else if (Holder.AWAY.equalsIgnoreCase(holder.get("type").toString()))
				away = holder.get("name").toString();
			SureBetMessagePart part = new SureBetMessagePart(jsonPart.get("bookmaker").toString(),
			                                                 new NaiveHolderImpl(holder.get("name").toString(), holder.get("type").toString()),
			                                                 new Double(jsonPart.get("odds").toString()),
			                                                 new Double(jsonPart.get("amount").toString()),
			                                                 jsonPart.get("raw").toString());
			messageParts.add(part);
		}
		gameDescription = home + " vs " + away;
	}

	public SureBetMessage(EventCombinedBookmakersResults combination)
	{
		messageParts = new ArrayList<SureBetMessagePart>();
		List<Result> results = combination.getResults();

		OddsMessage oddsMessage = results.get(0).getOddsMessage();
		gameDescription = oddsMessage.getPlayers().get(0) + " vs " + oddsMessage.getPlayers().get(0);

		Double totalProbability = new Double(0);
		for (Result result : results)
			totalProbability += 1/result.getOdd();
		yield = new Double(100 * (1-totalProbability)/totalProbability);

		for (Result result : results)
			messageParts.add(new SureBetMessagePart(result, totalProbability));
	}

	public String getGameDescription() {
		return gameDescription;
	}

	public Double getYield() {
		return yield;
	}

	public SureBetMessagePart getHomeInfo() {
		for (SureBetMessagePart part: messageParts)
			if (Holder.HOME.equalsIgnoreCase(part.getHolderType()))
				return part;
		return null;
	}
	public SureBetMessagePart getAwayInfo() {
		for (SureBetMessagePart part: messageParts)
			if (Holder.AWAY.equalsIgnoreCase(part.getHolderType()))
				return part;
		return null;
	}
	public SureBetMessagePart getDrawInfo() {
		for (SureBetMessagePart part: messageParts)
			if (Holder.DRAW.equalsIgnoreCase(part.getHolderType()))
				return part;
		return null;
	}

	public String toString()
	{
		JSONObject jsonObject = new JSONObject();
		jsonObject.put("yield", yield);

		JSONArray array = new JSONArray();
		for (SureBetMessagePart part: messageParts)
			array.add(part);

		jsonObject.put("bets", array);
		return jsonObject.toString();
	}

	public class SureBetMessagePart
	{
		private String bookmaker;
		private Holder holder;
		private Double odds;
		private Double amount;
		private String rawMessage;

		public SureBetMessagePart(String bookmaker, 
		                          Holder holder, 
		                          Double odds, 
		                          Double amount,
		                          String raw)
		{
			this.bookmaker = bookmaker;
			this.holder = holder;
			this.odds = odds;
			this.amount = amount;
			this.rawMessage = raw;
		}

		public SureBetMessagePart(Result result, Double totalProbability)
		{
			OddsMessage oddsMessage = result.getOddsMessage();
			String holderDescription = result.getHolder().name();
			String holderName = null;
			if (holderDescription.equalsIgnoreCase(Holder.HOME))
				holderName = oddsMessage.getPlayers().get(0);
			else if (holderDescription.equalsIgnoreCase(Holder.AWAY))
				holderName = oddsMessage.getPlayers().get(1);
			else
				holderName = Holder.DRAW;
			this.bookmaker = oddsMessage.getBookmaker();
			this.holder = new NaiveHolderImpl(holderName, holderDescription);
			this.odds = result.getOdd();
			this.amount = new Double(100 * (1/result.getOdd())/totalProbability);
			this.rawMessage = oddsMessage.getRawMessage();
		}

		public String getBookmaker() {
			return bookmaker;
		}

		public Double getOdds() {
			return odds;
		}

		public Double getAmount() {
			return amount;
		}

		public String getHolderName() {
			return holder.name();
		}

		public String getHolderType() {
			return holder.getDescription();
		}

		public String getRawMessage(){
			return rawMessage;
		}

		public String toString()
		{
			JSONObject jsonHolder = new JSONObject();
			jsonHolder.put("name", holder.name());
			jsonHolder.put("type", holder.getDescription());

			JSONObject jsonObject = new JSONObject();
			jsonObject.put("bookmaker", bookmaker);
			jsonObject.put("holder", jsonHolder);
			jsonObject.put("odds", odds);
			jsonObject.put("amount", amount);
			if (rawMessage != null)
			{
				JSONObject rawObject = (JSONObject) JSONValue.parse(rawMessage);
				jsonObject.put("raw", rawObject);
			}

			return jsonObject.toString();
		}
	}
}
