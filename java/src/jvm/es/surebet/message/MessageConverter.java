package es.surebet.message;

import java.text.ParseException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import es.surebet.domain.event.result.Result;
import es.surebet.domain.event.result.ResultImpl;
import es.surebet.domain.holder.Holder;
import es.surebet.domain.holder.NaiveHolderImpl;

public class MessageConverter
{
	private List<OddsMessage> messages;

	public MessageConverter(Map<String, String> messages) 
			throws ParseException
	{
		this.messages = new ArrayList<OddsMessage>();
		for (String bookmaker : messages.keySet())
		{
			OddsMessage message = new OddsInfoMessage(messages.get(bookmaker));
			if (message.isLive())
				message = new LiveOddsInfoMessage(messages.get(bookmaker));
			this.messages.add(message);
		}
	}

	public MessageConverter(String jsonMessage) 
			throws ParseException
	{
		this.messages = new ArrayList<OddsMessage>();
		OddsMessage message = new OddsInfoMessage(jsonMessage);
		if (message.isLive())
			message = new LiveOddsInfoMessage(jsonMessage);
		this.messages.add(message);
	}

	public OddsMessage pop()
	{
		return this.messages.remove(0);
	}

	public Map<Holder, List<Result>> convert()
	{
		Map<Holder, List<Result>> resultsByHolder = new HashMap<Holder, List<Result>>();
		List<Result> homeHolder = new ArrayList<Result>();
		List<Result> visitingHolder = new ArrayList<Result>();
		List<Result> drawHolder = new ArrayList<Result>();

		for (OddsMessage oddsInfo : this.messages)
		{
			List<String> players = oddsInfo.getPlayers();
			if (oddsInfo.getOdds().containsKey(players.get(0)))
				homeHolder.add(new ResultImpl(new NaiveHolderImpl(Holder.HOME, "Odds for Home"), 
				                              oddsInfo.getOdds().get(players.get(0)),
				                              oddsInfo));
			if (oddsInfo.getOdds().containsKey(players.get(1)))
				visitingHolder.add(new ResultImpl(new NaiveHolderImpl(Holder.AWAY, "Odds for Away"),
				                                  oddsInfo.getOdds().get(players.get(1)),
				                                  oddsInfo));
			if (oddsInfo.getOdds().containsKey("Draw"))
				drawHolder.add(new ResultImpl(new NaiveHolderImpl(Holder.DRAW, "Odds for Draw"),
				                              oddsInfo.getOdds().get("Draw"),
				                              oddsInfo));
		}

		if (homeHolder.size() > 0)
			resultsByHolder.put(new NaiveHolderImpl(Holder.HOME, "Odds for Home"), homeHolder);
		if (visitingHolder.size() > 0)
			resultsByHolder.put(new NaiveHolderImpl(Holder.AWAY, "Odds for Away"), visitingHolder);
		if (drawHolder.size() > 0)
			resultsByHolder.put(new NaiveHolderImpl(Holder.DRAW, "Odds for Draw"), drawHolder);

		return resultsByHolder;
	}
}
