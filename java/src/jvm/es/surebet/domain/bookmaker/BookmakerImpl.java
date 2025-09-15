package es.surebet.domain.bookmaker;

public class BookmakerImpl implements Bookmaker
{
	private String name;

	public BookmakerImpl(String name)
	{
		this.name = name;
	}

	@Override
	public String getName()
	{
		return name;
	}
}
