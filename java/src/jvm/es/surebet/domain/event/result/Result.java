package es.surebet.domain.event.result;

import es.surebet.domain.holder.Holder;
import es.surebet.message.OddsMessage;

public interface Result {
	
	Holder getHolder();
	Double getOdd();
	OddsMessage getOddsMessage();
}
