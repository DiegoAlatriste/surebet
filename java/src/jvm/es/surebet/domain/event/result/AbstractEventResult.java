package es.surebet.domain.event.result;

import java.util.ArrayList;
import java.util.List;


public abstract class AbstractEventResult implements EventResult{

	private List<Result> results;

	public AbstractEventResult(List<Result> results) {
		super();
		this.results = new ArrayList<Result>();
		this.results = results;
	}

	public AbstractEventResult() {
		super();
		this.results = new ArrayList<Result>();
	}

	public List<Result> getResults() {
		return results;
	}

	public void addResult(Result result) {
		this.results.add(result);
	}

	
}
