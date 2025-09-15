package es.surebet.domain.event.result;

import java.util.List;


public class EventCombinedBookmakersResults extends AbstractEventResult{
	
	public EventCombinedBookmakersResults(EventCombinedBookmakersResults previous) {		
		super();
		if (previous != null) {			
			List<Result> results2 = previous.getResults();
			for (Result result : results2) {
				addResult(result);
			}
		}
	}

	public EventCombinedBookmakersResults(Result result) {		
		super();
		append(result);
	}

	public EventCombinedBookmakersResults() {		
		super();
	}

	public void append(Result result) {
		addResult(result);
	}
	

	@Override
	public String toString() {
		return "EventCombinedBookmakersResults [getResults()=" + getResults()+ "]";
	}

	
}
