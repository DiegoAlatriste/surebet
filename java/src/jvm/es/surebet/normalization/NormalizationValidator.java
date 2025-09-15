package es.surebet.normalization;

public interface NormalizationValidator
{
	boolean isValid(String input, String bestCandidate, double probability);
}
