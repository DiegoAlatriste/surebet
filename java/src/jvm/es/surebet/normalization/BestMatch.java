package es.surebet.normalization;

public class BestMatch
{
	private String input;
	private String bestCandidate;
	private double probability;
	private boolean valid;
	private NormalizationValidator validator;

	public BestMatch(String input, String bestCandidate, double probability)
	{
		super();
		this.input = input;
		this.bestCandidate = bestCandidate;
		this.validator = new NormalizationValidator()
		{
			public boolean isValid(String input, String bestCandidate, double probability)
			{
				return probability > 0.5;
			}
		};
		this.probability = probability;
		this.valid = validator.isValid(input, bestCandidate, probability);
	}

	public String getInput() {
		return input;
	}

	public String getBestCandidate() {
		return bestCandidate;
	}

	public double getProbability() {
		return probability;
	}

	public boolean isValid() {
		return valid;
	}

	public NormalizationValidator getValidator() {
		return validator;
	}

	@Override
	public String toString() {
		return "\"" + input + "\",\"" + bestCandidate + "\"," + probability + "," + valid;
	}
}
