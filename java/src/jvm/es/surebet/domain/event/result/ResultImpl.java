package es.surebet.domain.event.result;

import es.surebet.message.OddsMessage;
import es.surebet.domain.holder.Holder;

public class ResultImpl implements Result {

	private Holder holder;
	private Double odd;
	private OddsMessage message;
	
	public ResultImpl(Holder holder, 
                             Double odd,
                             OddsMessage message) {
		super();
		this.holder = holder;
		this.odd = odd;
		this.message = message;
	}

	public Holder getHolder() {
		return holder;
	}

	public Double getOdd() {
		return odd;
	}

	public OddsMessage getOddsMessage() {
		return message;
	}

	@Override
	public String toString() {
		return "ResultImpl [holder=" 
					+ holder.name() 
					+ ", odd=" + odd
					+ ", message=" + message.toString() + "]";
	}
}
