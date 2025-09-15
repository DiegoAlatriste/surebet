package es.surebet.domain.holder;

public interface Holder {

	public static String HOME = "Home";
	public static String AWAY = "Away";
	public static String DRAW = "Draw";

	String getDescription();
	String name();
}
