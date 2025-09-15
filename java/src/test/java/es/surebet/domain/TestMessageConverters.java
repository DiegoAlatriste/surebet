package es.surebet.domain;

import java.text.ParseException;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import junit.framework.Assert;

import org.junit.Test;

import es.surebet.domain.event.result.AbstractEventResult;
import es.surebet.domain.event.result.EventCombinedBookmakersResults;
import es.surebet.domain.event.result.Result;
import es.surebet.domain.holder.Holder;
import es.surebet.domain.surebet.SurebetResolver;
import es.surebet.domain.surebet.SurebetStrategy;
import es.surebet.message.MessageConverter;
import es.surebet.message.OddsMessage;
import es.surebet.message.SureBetMessage;

public class TestMessageConverters {
	@Test
	public void testConvert(){
		SurebetStrategy surebet = new SurebetStrategy() {			
			public boolean isSurebet(AbstractEventResult results) {
				double total = 0;
				for (Result result : results.getResults()) {
					total = total + (1/result.getOdd());
				}
				return total  < 1;
			}
		};

		Map<String, String> odds = new HashMap<String,String>();
		odds.put("bet365", "{\"event_current_minute\": 32, \"event_current_part\": \"NA\", \"timestamp\": \"2015/04/18 14:32:04\", \"odds\": {\"Draw\": 5.75, \"1.VFB LUBECK\": 2.75, \"1.BSV SCHWARZ-WEISS REHDEN\": 2.75}, \"competition\": \"Alemania - Regionalliga - Norte\", \"players\": [\"1.VFB LUBECK\", \"1.BSV SCHWARZ-WEISS REHDEN\"], \"live\": true, \"suspended\": false, \"event_start_time\": \"2015/04/18 00:00\", \"bookmaker\": \"bet365\", \"scores\": [0, 0], \"sport\": \"Football\"}");
		odds.put("bwin", "{\"event_current_minute\": 32, \"event_current_part\": \"NA\", \"timestamp\": \"2015/04/18 14:32:04\", \"odds\": {\"Draw\": 2.75, \"2.VFB LUBECK\": 2.75, \"2.BSV SCHWARZ-WEISS REHDEN\": 2.75}, \"competition\": \"Alemania - Regionalliga - Norte\", \"players\": [\"2.VFB LUBECK\", \"2.BSV SCHWARZ-WEISS REHDEN\"], \"live\": true, \"suspended\": false, \"event_start_time\": \"2015/04/18 00:00\", \"bookmaker\": \"bwin\", \"scores\": [0, 0], \"sport\": \"Football\"}");
		odds.put("Suertia", "{\"event_current_minute\": 32, \"event_current_part\": \"NA\", \"timestamp\": \"2015/04/18 14:32:04\", \"odds\": {\"Draw\": 2.75, \"3.VFB LUBECK\": 2.75, \"3.BSV SCHWARZ-WEISS REHDEN\": 2.75}, \"competition\": \"Alemania - Regionalliga - Norte\", \"players\": [\"3.VFB LUBECK\", \"3.BSV SCHWARZ-WEISS REHDEN\"], \"live\": true, \"suspended\": false, \"event_start_time\": \"2015/04/18 00:00\", \"bookmaker\": \"Suertia\", \"scores\": [0, 0], \"sport\": \"Football\"}");
		odds.put("Sportium", "{\"event_current_minute\": 32, \"event_current_part\": \"NA\", \"timestamp\": \"2015/04/18 14:32:04\", \"odds\": {\"Draw\": 2.75, \"4.VFB LUBECK\": 2.75, \"4.BSV SCHWARZ-WEISS REHDEN\": 2.75}, \"competition\": \"Alemania - Regionalliga - Norte\", \"players\": [\"4.VFB LUBECK\", \"4.BSV SCHWARZ-WEISS REHDEN\"], \"live\": true, \"suspended\": false, \"event_start_time\": \"2015/04/18 00:00\", \"bookmaker\": \"Sportium\", \"scores\": [0, 0], \"sport\": \"Football\"}");

		boolean error = false;
		try
		{
			MessageConverter converter = new MessageConverter(odds);
			Map<Holder, List<Result>> resultsByHolder = converter.convert();
			Assert.assertEquals(3, resultsByHolder.size());
			for (List<Result> result : resultsByHolder.values())
				Assert.assertEquals(4, result.size());				

			List<EventCombinedBookmakersResults> computed = new SurebetResolver().compute(resultsByHolder, surebet);
			Assert.assertEquals(16, computed.size());

			for(EventCombinedBookmakersResults results: computed)
			{
				SureBetMessage message = new SureBetMessage(results);
				Assert.assertNotNull(message.getHomeInfo());
				Assert.assertNotNull(message.getAwayInfo());
				Assert.assertNotNull(message.getDrawInfo());
			}
		}
		catch (ParseException e)
		{
			error = true;
		}
		Assert.assertFalse(error);
	}

	@Test
	public void testLiveFutureMessage(){
		boolean error = false;
		try
		{
			String jsonMessage = "{\"event_current_minute\": 32, \"event_current_part\": \"NA\", \"timestamp\": \"2015/04/18 14:32:04\", \"odds\": {\"Draw\": 5.75, \"1.VFB LUBECK\": 2.75, \"1.BSV SCHWARZ-WEISS REHDEN\": 2.75}, \"competition\": \"Alemania - Regionalliga - Norte\", \"players\": [\"1.VFB LUBECK\", \"1.BSV SCHWARZ-WEISS REHDEN\"], \"live\": true, \"suspended\": false, \"event_start_time\": \"2015/04/18 00:00\", \"bookmaker\": \"bet365\", \"scores\": [0, 0], \"sport\": \"Football\"}";
			MessageConverter converter = new MessageConverter(jsonMessage);
			OddsMessage oddsMessage = converter.pop();
			Assert.assertNotNull(oddsMessage);
			Assert.assertTrue(oddsMessage.isLive());
		}
		catch (ParseException e)
		{
			error = true;
		}
		Assert.assertFalse(error);
	}

	@Test
	public void testNAInOdds() {
		boolean error = false;
		try
		{
			String jsonMessage = "{\"event_current_minute\": 60, \"timestamp\": \"2015/05/18 14:30:49\", \"odds\": {\"FC SOCHI-04\": \"NA\", \"FK KRASNODAR 2\": 1.0, \"Draw\": \"NA\"}, \"competition\": \"Rusia - Segunda Divisi\u00f3n Sur,Ganador del partido\", \"players\": [\"FC SOCHI-04\", \"FK KRASNODAR 2\"], \"live\": true, \"suspended\": false, \"event_start_time\": \"2015/05/18 00:00\", \"bookmaker\": \"William Hill\", \"scores\":[0, 3], \"sport\": \"Football\"}";
			MessageConverter converter = new MessageConverter(jsonMessage);
			OddsMessage oddsMessage = converter.pop();
			Assert.assertNotNull(oddsMessage);
			Assert.assertTrue(oddsMessage.isLive());
			Assert.assertEquals(1, oddsMessage.getOdds().size());;
		}
		catch (Exception e)
		{
			error = true;
		}
		Assert.assertFalse(error);
	}
}
