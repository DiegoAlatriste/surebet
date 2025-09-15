package es.surebet.domain;

import java.text.ParseException;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;

import org.junit.Test;

import es.surebet.message.LiveOddsInfoMessage;
import es.surebet.normalization.BestMatch;
import junit.framework.Assert;
import junit.framework.TestCase;

public class TestOddsInfoMessage extends TestCase
{
	private static final String JSON_MESSAGE = "{\"bookmaker\": \"Sportium\"," +
            "\"competition\": \"<Competiciones Europa><Champions League>\","+
            "\"event_current_minute\": 45," +
            "\"event_current_part\": 1," +
            "\"event_start_time\": \"2015/04/15 20:45\"," +
            "\"live\": true," +
            "\"suspended\": false," +
            "\"odds\": {\"BARCELONA\": 1.25, \"Draw\": 5.0, \"PSG\": 13.0}," +
            "\"players\": [\"PSG\", \"BARCELONA\"]," +
            "\"scores\": [0, 1]," +
            "\"sport\": \"Football\"," +
            "\"timestamp\": \"2015/04/15 21:40:21\"}"; 

	private static final String DEFECTIVE_JSON_MESSAGE = "{\"bookmaker\": \"Sportium\"," +
            "\"competition\": \"<Competiciones Europa><Champions League>\","+
            "\"event_current_minute\": 45," +
            "\"event_current_part\": 1," +
            "\"event_start_time\": \"2015-04/15 20:45\"," +
            "\"live\": true," +
            "\"suspended\": false," +
            "\"odds\": {\"BARCELONA\": 1.25, \"Draw\": 5.0, \"PSG\": 13.0}," +
            "\"players\": [\"PSG\", \"BARCELONA\"]," +
            "\"scores\": [0, 1]," +
            "\"sport\": \"Football\"," +
            "\"timestamp\": \"2015/04/15 21:40:21\"}";

	private static final String JSON_SUSPENDED_MESSAGE = "{\"bookmaker\": \"Sportium\"," +
            "\"competition\": \"<Competiciones Europa><Champions League>\","+
            "\"event_current_minute\": 45," +
            "\"event_current_part\": 1," +
            "\"event_start_time\": \"2015/04/15 20:45\"," +
            "\"live\": true," +
            "\"suspended\": true," +
            "\"odds\": {\"BARCELONA\": \"NA\", \"Draw\": \"NA\", \"PSG\": \"NA\"}," +
            "\"players\": [\"PSG\", \"BARCELONA\"]," +
            "\"scores\": [0, 1]," +
            "\"sport\": \"Football\"," +
            "\"timestamp\": \"2015/04/15 21:40:21\"}";

	@Test
	public void testLiveOddsInfoCreation()
	{

		boolean error = false;
		try
		{
			LiveOddsInfoMessage oddsInfo = new LiveOddsInfoMessage(JSON_MESSAGE);
	 		Assert.assertEquals("Football", oddsInfo.getSport());
			Assert.assertEquals("Sportium", oddsInfo.getBookmaker());
	 		Assert.assertEquals("<Competiciones Europa><Champions League>", oddsInfo.getCompetition());
	 		Assert.assertEquals(45, oddsInfo.getCurrentMinute());
	 		Assert.assertEquals(2, oddsInfo.getPlayers().size());
	 		Assert.assertTrue(oddsInfo.isLive());
	 		Assert.assertFalse(oddsInfo.isSuspended());
	 		Assert.assertEquals(3, oddsInfo.getOdds().size());
	 		Assert.assertTrue(oddsInfo.getOdds().keySet().contains("PSG"));
	 		Assert.assertTrue(oddsInfo.getOdds().keySet().contains("BARCELONA"));
	 		Assert.assertTrue(oddsInfo.getOdds().keySet().contains("Draw"));
	 		Assert.assertEquals(1.25, oddsInfo.getOdds().get("BARCELONA").doubleValue(), 0.0);
	 		Assert.assertEquals(5.0, oddsInfo.getOdds().get("Draw").doubleValue(), 0.0);
	 		Assert.assertEquals(13.0, oddsInfo.getOdds().get("PSG").doubleValue(), 0.0);
		}
		catch (ParseException e)
		{
			error = true;
		}
		Assert.assertFalse(error);
 	}

	@Test
	public void testLiveOddsInfoCreationException()
	{
		boolean error = false;
		try
		{
			LiveOddsInfoMessage oddsInfo = new LiveOddsInfoMessage(DEFECTIVE_JSON_MESSAGE);
		}
		catch (ParseException e)
		{
			error = true;
		}
		Assert.assertTrue(error);
 	}

	@Test
	public void testLiveOddsInfoDay()
	{
		boolean error = false;
		try
		{
			LiveOddsInfoMessage oddsInfo = new LiveOddsInfoMessage(JSON_MESSAGE);
	 		Assert.assertEquals("2015-04-15", oddsInfo.getGameDay());
		}
		catch (ParseException e)
		{
			error = true;
		}
		Assert.assertFalse(error);
 	}

	@Test
	public void testLiveOddsInfoPersistanceKey()
	{
		boolean error = false;
		try
		{
			LiveOddsInfoMessage oddsInfo = new LiveOddsInfoMessage(JSON_MESSAGE);
	 		Assert.assertEquals("normal:Sportium:Football:PSG:BARCELONA", oddsInfo.getPersistanceKey());
	 		Assert.assertEquals("games:Football:2015-04-15", oddsInfo.getCandidatesPersistanceKey());
	 		Assert.assertEquals("odds:Football:live:PSG#-#BARCELONA", oddsInfo.getOddsPersistanceKey("PSG#-#BARCELONA"));
		}
		catch (ParseException e)
		{
			error = true;
		}
		Assert.assertFalse(error);
 	}

	@Test
	public void testLiveOddsInfoGameDescription()
	{
		boolean error = false;
		try
		{
			LiveOddsInfoMessage oddsInfo = new LiveOddsInfoMessage(JSON_MESSAGE);
	 		Assert.assertEquals("PSG#-#BARCELONA", oddsInfo.getGameDescription());
		}
		catch (ParseException e)
		{
			error = true;
		}
		Assert.assertFalse(error);
 	}

	private Set<String> buildCandidateSet()
	{
		String[] candidates = {"RIVER PLATE#-#SAN JOSE ORURO",
				"LYON#-#BASTIA",
				"BABELSBERG#-#COTTBUS",
				"VESTSJAELLAND#-#SONDERJYSKE",
				"PISTOIESE#-#SANTARCANGELO",
				"ABC#-#BARAUNAS",
				"AL-NEJMEH#-#AL RIFFA",
				"SEONGNAM#-#INCHEON UTD",
				"MANISASPOR#-#GALATASARAY",
				"SPORTING CRISTAL#-#GUARANI ASUNCION",
				"PORTO#-#BAYERN",
				"ALTACH#-#WIENER NEUSTADT",
				"MARIBOR#-#CELJE",
				"BRISBANE ROAR#-#MELBOURNE VICTORY",
				"CELTIC#-#KILMARNOCK",
				"ISTIQLOL#-#AL QADSIA",
				"VIKTORIA PLZEN#-#TEPLICE",
				"OQSCHETPES#-#SHAKHTER KARAGANDA",
				"BUSAN#-#JEONBUK MOTORS",
				"AL WAHDA#-#AL WIHDAT",
				"KAISAR#-#TARAZ",
				"GENOA#-#PARMA",
				"AYEYAWADY UTD#-#NEW RADIANT",
				"SOUTH CHINA#-#PAHANG",
				"GLOBAL#-#YADANARBON",
				"TOBOL#-#AKTOBE",
				"RACING CLUB#-#DEPORTIVO TACHIRA",
				"LIVINGSTON#-#RANGERS",
				"MARTINA FRANCA#-#CASERTANA",
				"LJUNGSKILE#-#BROMMAPOJKARNA",
				"PANTHRAKIKOS#-#OLYMPIACOS",
				"AL KUWAIT#-#JAISH",
				"PARIS SAINT GERMAIN#-#BARCELONA",
				"LAO TOYOTA#-#PERSIB BANDUNG",
				"JUAN AURICH#-#TIGRES",
				"MILLONARIOS#-#ALIANZA PETROLERA",
				"ERBIL#-#AHAL",
				"SPORTING II#-#FEIRENSE",
				"ULSAN#-#SUWON",
				"THE STRONGEST#-#EMELEC",
				"ZHETYSU#-#ATYRAU",
				"ASTANA#-#ORDABASY"};
	    return new HashSet(Arrays.asList(candidates));
	}

	@Test
	public void testLiveOddsInfoNormalizeGame()
	{
		boolean error = false;
		try
		{
			LiveOddsInfoMessage oddsInfo = new LiveOddsInfoMessage(JSON_MESSAGE);
			Set<String> candidates = buildCandidateSet();
			BestMatch bestMatch = oddsInfo.normalizeGame(candidates);
			Assert.assertEquals("PARIS SAINT GERMAIN#-#BARCELONA", bestMatch.getBestCandidate());
			Assert.assertEquals(2, oddsInfo.getNormalizedPlayers(bestMatch.getBestCandidate()).size());
			Assert.assertEquals("PARIS SAINT GERMAIN", oddsInfo.getNormalizedPlayers(bestMatch.getBestCandidate()).get(0));
			Assert.assertEquals("BARCELONA", oddsInfo.getNormalizedPlayers(bestMatch.getBestCandidate()).get(1));
			Assert.assertTrue(bestMatch.isValid());
		}
		catch (ParseException e)
		{
			error = true;
		}
		Assert.assertFalse(error);
 	}

	@Test
	public void testLiveOddsInfoScores()
	{
		boolean error = false;
		try
		{
			LiveOddsInfoMessage oddsInfo = new LiveOddsInfoMessage(JSON_MESSAGE);
			Assert.assertEquals(2, oddsInfo.getScores().size());
			Assert.assertEquals(0, oddsInfo.getScores().get(0).intValue());
			Assert.assertEquals(1, oddsInfo.getScores().get(1).intValue());
		}
		catch (ParseException e)
		{
			error = true;
		}
		Assert.assertFalse(error);
	}

	@Test
	public void testLiveOddsInfoSuspended()
	{
		boolean error = false;
		try
		{
			LiveOddsInfoMessage oddsInfo = new LiveOddsInfoMessage(JSON_SUSPENDED_MESSAGE);
	 		Assert.assertTrue(oddsInfo.isSuspended());
			Assert.assertEquals(0, oddsInfo.getOdds().size());
		}
		catch (ParseException e)
		{
			error = true;
		}
		Assert.assertFalse(error);
	}
}
