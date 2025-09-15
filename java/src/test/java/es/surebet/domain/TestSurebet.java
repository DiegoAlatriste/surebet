package es.surebet.domain;

import static org.junit.Assert.*;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.junit.Test;

import es.surebet.domain.event.result.AbstractEventResult;
import es.surebet.domain.event.result.EventCombinedBookmakersResults;
import es.surebet.domain.event.result.Result;
import es.surebet.domain.event.result.ResultImpl;
import es.surebet.domain.holder.Holder;
import es.surebet.domain.holder.NaiveHolderImpl;
import es.surebet.domain.surebet.SurebetResolver;
import es.surebet.domain.surebet.SurebetStrategy;
import es.surebet.message.LiveOddsInfoMessage;

public class TestSurebet {

	private static final String JSON_MESSAGE = "{\"bookmaker\": \"Marca Apuestas\"," +
            "\"competition\": \"ROLAND GARROS, PAR\\u00edS, FRANCIA, DOBLES - WTA (IR)\","+
            "\"event_current_part\": 3," +
            "\"event_start_time\": \"2015/05/29 00:00\"," +
            "\"live\": true," +
            "\"suspended\": false," +
            "\"odds\": {\"ARRUABARRENA L / BEGU I-C\": 12.25, \"GARCIA C / SREBOTNIK K\": \"NA\"}," +
            "\"players\": [\"GARCIA C / SREBOTNIK K\", \"ARRUABARRENA L / BEGU I-C\"]," +
            "\"scores\": [1, 0]," +
            "\"sport\": \"Tennis\"," +
            "\"raw_names\": [\"Garcia C / Srebotnik K\", \"Arruabarrena L / Begu I-c\"]," +
            "\"timestamp\": \"2015/05/29 12:48:30\"}";
	@Test
	public void testNotEnoughHolders() throws Exception {

		SurebetStrategy allwaysTrueStrategy = new SurebetStrategy() {			
			public boolean isSurebet(AbstractEventResult results) {
				return true;
			}
		};
		final List<Result> holder1 = new ArrayList<Result>(){{
			add(new ResultImpl(null,new Double(1.0), new LiveOddsInfoMessage(JSON_MESSAGE)));
		}};
				

		Map<Holder, List<Result>> resultsByHolder = new HashMap<Holder, List<Result>>(){{
			put(new NaiveHolderImpl("Holder", "Este holder gana"), holder1);
		}};
		
		List<EventCombinedBookmakersResults> computed = new SurebetResolver().compute(resultsByHolder, allwaysTrueStrategy);

		assertEquals("Debe coincidir el numero de permutaciones", 0, computed.size());
	}

	@Test
	public void testPermutations() {

		SurebetStrategy allwaysTrueStrategy = new SurebetStrategy() {			
			public boolean isSurebet(AbstractEventResult results) {
				return true;
			}
		};
		
		final List<Result> holder1 = new ArrayList<Result>(){{
			add(new ResultImpl(null,new Double(1.0),null));
			add(new ResultImpl(null,new Double(2.0),null));
			add(new ResultImpl(null,new Double(3.0),null));
		}};
				

		Map<Holder, List<Result>> resultsByHolder = new HashMap<Holder, List<Result>>(){{
			put(new NaiveHolderImpl("Holder", "Este holder gana"), holder1);
			put(new NaiveHolderImpl("Holder2", "Este holder gana"), holder1);
			put(new NaiveHolderImpl("Holder3", "Este holder gana"), holder1);
		}};
		
		List<EventCombinedBookmakersResults> computed = new SurebetResolver().compute(resultsByHolder, allwaysTrueStrategy);

		assertEquals("Debe coincidir el numero de permutaciones", 27 , computed.size());
	}

	@Test
	public void testSurebetDetection() {

		SurebetStrategy surebet = new SurebetStrategy() {			
			public boolean isSurebet(AbstractEventResult results) {
				double total = 0;
				for (Result result : results.getResults()) {
					total = total + (1/result.getOdd());
				}
				return total  < 1;
			}
		};
		
		final List<Result> booker1 = new ArrayList<Result>(){{
			add(new ResultImpl(null,new Double(2.95),null));
		}};
				
		final List<Result> booker2 = new ArrayList<Result>(){{
			add(new ResultImpl(null,new Double(3.4),null));
		}};
				
		final List<Result> booker3 = new ArrayList<Result>(){{
			add(new ResultImpl(null,new Double(2.90),null));
		}};
				

		Map<Holder, List<Result>> resultsByHolder = new HashMap<Holder, List<Result>>(){{
			put(new NaiveHolderImpl("Chelsea", "Chelsea wins"), booker1);
			put(new NaiveHolderImpl("Draw", "Chelsea vs PSG draws"), booker2);
			put(new NaiveHolderImpl("PSG", "PAG wins"), booker3);
		}};
		
		List<EventCombinedBookmakersResults> computed = new SurebetResolver().compute(resultsByHolder, surebet);

		assertEquals("Debe coincidir el numero de permutaciones", 1 , computed.size());
	}

	@Test
	public void testNoSurebetDetection() {

		SurebetStrategy surebet = new SurebetStrategy() {			
			public boolean isSurebet(AbstractEventResult results) {
				double total = 0;
				for (Result result : results.getResults()) {
					total = total + (1/result.getOdd());
				}
				return total  < 1;
			}
		};
		
		final List<Result> booker1 = new ArrayList<Result>(){{
			add(new ResultImpl(null,new Double(2),null));
		}};
				
		final List<Result> booker2 = new ArrayList<Result>(){{
			add(new ResultImpl(null,new Double(2),null));
		}};
				
		final List<Result> booker3 = new ArrayList<Result>(){{
			add(new ResultImpl(null,new Double(2),null));
		}};
				

		Map<Holder, List<Result>> resultsByHolder = new HashMap<Holder, List<Result>>(){{
			put(new NaiveHolderImpl("Chelsea", "Chelsea wins"), booker1);
			put(new NaiveHolderImpl("Draw", "Chelsea vs PSG draws"), booker2);
			put(new NaiveHolderImpl("PSG", "PAG wins"), booker3);
		}};
		
		List<EventCombinedBookmakersResults> computed = new SurebetResolver().compute(resultsByHolder, surebet);

		assertEquals("Debe coincidir el numero de permutaciones", 0 , computed.size());
	}

}
