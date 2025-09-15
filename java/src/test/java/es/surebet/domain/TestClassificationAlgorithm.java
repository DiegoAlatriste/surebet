package es.surebet.domain;

import org.junit.Test;

import es.surebet.normalization.BestMatch;
import es.surebet.normalization.ClassificationAlgorithm;
import junit.framework.Assert;
import junit.framework.TestCase;

public class TestClassificationAlgorithm extends TestCase
{
	@Test
	public void testEditDistance()
	{
		ClassificationAlgorithm algorithm = new ClassificationAlgorithm();
		int distance = algorithm.calculateEditDistance("FABRICE MARTIN/NEAL SKUPSKI#-#ROMAIN BARBOSA/STEVE DARCIS",
		                                               "MARTIN/SKUPSKI#-#BARBOSA/DARCIS");
		Assert.assertEquals(26, distance);

		distance = algorithm.calculateEditDistance("AMINAT KUSHKHOVA#-#JESSIKA PONCHET",
		                                           "LENKA KUNCIKOVA#-#JULIA HELBET");
		Assert.assertEquals(18, distance);

		distance = algorithm.calculateEditDistance("ALANYASPOR#-#SAMSUNSPOR", "BURSASPOR#-#ANTALYASPOR");
		Assert.assertEquals(12, distance);
	}

	@Test
	public void testLongestCommonSubstring()
	{
		ClassificationAlgorithm algorithm = new ClassificationAlgorithm();
		int longestSubstring = algorithm.calculateLongestSubstring("FABRICE MARTIN/NEAL SKUPSKI#-#ROMAIN BARBOSA/STEVE DARCIS",
		                                                           "MARTIN/SKUPSKI#-#BARBOSA/DARCIS");
		Assert.assertEquals(10, longestSubstring);

		longestSubstring = algorithm.calculateLongestSubstring("AMINAT KUSHKHOVA#-#JESSIKA PONCHET",
                                                               "LENKA KUNCIKOVA#-#JULIA HELBET");
		Assert.assertEquals(7, longestSubstring);

		longestSubstring = algorithm.calculateLongestSubstring("ALANYASPOR#-#SAMSUNSPOR", "BURSASPOR#-#ANTALYASPOR");
		Assert.assertEquals(8, longestSubstring);
	}

	@Test
	public void testCalculateProbability()
	{
		ClassificationAlgorithm algorithm = new ClassificationAlgorithm();
		double probability = algorithm.calculateProbability("FABRICE MARTIN/NEAL SKUPSKI#-#ROMAIN BARBOSA/STEVE DARCIS",
		                                                    "MARTIN/SKUPSKI#-#BARBOSA/DARCIS", 
		                                                    "Tennis");
		Assert.assertEquals(0.991, probability, 0.01);

		probability = algorithm.calculateProbability("AMINAT KUSHKHOVA#-#JESSIKA PONCHET",
                                                     "LENKA KUNCIKOVA#-#JULIA HELBET",
                                                     "Tennis");
		Assert.assertEquals(0.1700038, probability, 0.01);

		probability = algorithm.calculateProbability("ALANYASPOR#-#SAMSUNSPOR", "BURSASPOR#-#ANTALYASPOR", "Football");
		Assert.assertEquals(0.4119665, probability, 0.01);
	}

	@Test
	public void testIsNormalizationValid()
	{
		ClassificationAlgorithm algorithm = new ClassificationAlgorithm();
		String input = "FABRICE MARTIN/NEAL SKUPSKI#-#ROMAIN BARBOSA/STEVE DARCIS";
		String candidate = "MARTIN/SKUPSKI#-#BARBOSA/DARCIS";
		double probability = algorithm.calculateProbability(input, candidate, "Tennis");
		BestMatch bestMatch = new BestMatch(input, candidate, probability);
		Assert.assertTrue(bestMatch.isValid());

		input = "AMINAT KUSHKHOVA#-#JESSIKA PONCHET";
		candidate = "LENKA KUNCIKOVA#-#JULIA HELBET";
		probability = algorithm.calculateProbability(input, candidate, "Tennis");
		bestMatch = new BestMatch(input, candidate, probability);
		Assert.assertFalse(bestMatch.isValid());

		input = "ALANYASPOR#-#SAMSUNSPOR";
		candidate = "BURSASPOR#-#ANTALYASPOR";
		probability = algorithm.calculateProbability(input, candidate, "Football");
		bestMatch = new BestMatch(input, candidate, probability);
		Assert.assertFalse(bestMatch.isValid());
	}
}
