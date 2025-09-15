package es.surebet.domain.surebet;

import es.surebet.domain.event.result.AbstractEventResult;

public interface SurebetStrategy {
	
	boolean isSurebet(AbstractEventResult results);

}
