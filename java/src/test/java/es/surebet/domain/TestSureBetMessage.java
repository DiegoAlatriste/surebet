package es.surebet.domain;

import junit.framework.Assert;

import org.junit.Test;

import es.surebet.message.SureBetMessage;

public class TestSureBetMessage
{
	@Test
	public void testBuildMessage3Options()
	{
		String jsonSureBetMessage = "{\"yield\":1.6771064861588163, \"bets\":[{\"raw\":\"empty\",\"amount\":27.480299050313192,\"holder\":{\"name\":\"Draw\",\"type\":\"Draw\"},\"bookmaker\":\"bwin\",\"odds\":3.7},{\"raw\":\"empty\",\"amount\":12.709638310769853,\"holder\":{\"name\":\"Torino\",\"type\":\"Away\"},\"bookmaker\":\"bwin\",\"odds\":8.0},{\"raw\":\"empty\",\"amount\":59.81006263891695,\"holder\":{\"name\":\"Roma\",\"type\":\"Home\"},\"bookmaker\":\"William Hill\",\"odds\":1.7}]}";
		SureBetMessage surebet = new SureBetMessage(jsonSureBetMessage);

		Assert.assertEquals(1.677, surebet.getYield().doubleValue(), 0.001);
		Assert.assertEquals("Roma vs Torino", surebet.getGameDescription());

		Assert.assertNotNull(surebet.getHomeInfo());
		Assert.assertEquals("Roma", surebet.getHomeInfo().getHolderName());
		Assert.assertEquals("William Hill", surebet.getHomeInfo().getBookmaker());
		Assert.assertEquals(59.810, surebet.getHomeInfo().getAmount(), 0.001);
		Assert.assertEquals(1.7, surebet.getHomeInfo().getOdds());

		Assert.assertNotNull(surebet.getAwayInfo());
		Assert.assertEquals("Torino", surebet.getAwayInfo().getHolderName());
		Assert.assertEquals("bwin", surebet.getAwayInfo().getBookmaker());
		Assert.assertEquals(12.710, surebet.getAwayInfo().getAmount(), 0.001);
		Assert.assertEquals(8.0, surebet.getAwayInfo().getOdds());

		Assert.assertNotNull(surebet.getDrawInfo());
		Assert.assertEquals("Draw", surebet.getDrawInfo().getHolderName());
		Assert.assertEquals("bwin", surebet.getDrawInfo().getBookmaker());
		Assert.assertEquals(27.480, surebet.getDrawInfo().getAmount(), 0.001);
		Assert.assertEquals(3.7, surebet.getDrawInfo().getOdds());
	}

	@Test
	public void testBuildMessage2Options()
	{
		String jsonSureBetMessage = "{\"yield\":1.6771064861588163, \"bets\":[{\"raw\":\"empty\",\"amount\":12.709638310769853,\"holder\":{\"name\":\"Torino\",\"type\":\"Away\"},\"bookmaker\":\"bwin\",\"odds\":8.0},{\"raw\":\"empty\",\"amount\":59.81006263891695,\"holder\":{\"name\":\"Roma\",\"type\":\"Home\"},\"bookmaker\":\"William Hill\",\"odds\":1.7}]}";
		SureBetMessage surebet = new SureBetMessage(jsonSureBetMessage);

		Assert.assertEquals(1.677, surebet.getYield().doubleValue(), 0.001);
		Assert.assertEquals("Roma vs Torino", surebet.getGameDescription());

		Assert.assertNotNull(surebet.getHomeInfo());
		Assert.assertEquals("Roma", surebet.getHomeInfo().getHolderName());
		Assert.assertEquals("William Hill", surebet.getHomeInfo().getBookmaker());
		Assert.assertEquals(59.810, surebet.getHomeInfo().getAmount(), 0.001);
		Assert.assertEquals(1.7, surebet.getHomeInfo().getOdds());

		Assert.assertNotNull(surebet.getAwayInfo());
		Assert.assertEquals("Torino", surebet.getAwayInfo().getHolderName());
		Assert.assertEquals("bwin", surebet.getAwayInfo().getBookmaker());
		Assert.assertEquals(12.710, surebet.getAwayInfo().getAmount(), 0.001);
		Assert.assertEquals(8.0, surebet.getAwayInfo().getOdds());

		Assert.assertNull(surebet.getDrawInfo());
	}
}
