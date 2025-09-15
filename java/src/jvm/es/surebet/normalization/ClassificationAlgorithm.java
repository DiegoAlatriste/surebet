package es.surebet.normalization;

public class ClassificationAlgorithm
{
	/**
	 * Logistic regression model coefficients (output from R):
	 * 
	 * Estimate Std. Error z value Pr(>|z|)
	 * (Intercept)       -1.86274    0.69507  -2.680 0.007364 **
	 * sportFootball     -1.14474    0.44383  -2.579 0.009902 **
	 * i_double1          3.62470    1.06678   3.398 0.000679 ***
	 * o_double1          2.63226    1.11236   2.366 0.017963 *
	 * distance          -0.27241    0.02903  -9.383  < 2e-16 ***
	 * longest_substring  0.74006    0.04925  15.028  < 2e-16 ***
	 * 
	 * @param game
	 * @param candidate
	 * @return
	 */
	public double calculateProbability(String game, String candidate, String sport)
	{
		double logit = -1.86274;
		int distance = this.calculateEditDistance(game, candidate);
		int longestSubstring = this.calculateLongestSubstring(game, candidate);
		boolean gameDouble = isDouble(game);
		boolean candidateDouble = isDouble(candidate);
	    if ("Football".equalsIgnoreCase(sport))
	        logit += -1.14474;
	    if (gameDouble)
	        logit += 3.62470;
	    if (candidateDouble)
	        logit += 2.63226;
	    logit += -0.27241 * distance;
	    logit += 0.74006 * longestSubstring;

		return 1/(1+Math.exp(-logit));
	}

	public int calculateEditDistance(String game, String candidate)
	{
	    int gameLength = game.length() + 1;                                                     
	    int candidateLength = candidate.length() + 1;                                                     

	    // the array of distances                                                       
	    int[] cost = new int[gameLength];                                                     
	    int[] newcost = new int[gameLength];                                                  

	    // initial cost of skipping prefix in String s0                                 
	    for (int i = 0; i < gameLength; i++) cost[i] = i;                                     

	    // dynamically computing the array of distances                                  
	    // transformation cost for each letter in s1                                    
	    for (int j = 1; j < candidateLength; j++)
	    {                                                
	        // initial cost of skipping prefix in String s1                             
	        newcost[0] = j;                                                             

	        // transformation cost for each letter in s0                                
	        for(int i = 1; i < gameLength; i++)
	        {                                             
	            // matching current letters in both strings                             
	            int match = (game.charAt(i - 1) == candidate.charAt(j - 1)) ? 0 : 1;             

	            // computing cost for each transformation                               
	            int cost_replace = cost[i - 1] + match;                                 
	            int cost_insert  = cost[i] + 1;                                         
	            int cost_delete  = newcost[i - 1] + 1;                                  

	            // keep minimum cost                                                    
	            newcost[i] = Math.min(Math.min(cost_insert, cost_delete), cost_replace);
	        }                                                                           
	        // swap cost/newcost arrays                                                 
	        int[] swap = cost; cost = newcost; newcost = swap;                          
	    }                                                                               

	    // the distance is the cost for transforming all letters in both strings        
	    return cost[gameLength - 1];
	}

	public int calculateLongestSubstring(String game, String candidate)
	{
		if (game == null || candidate == null || game.length() == 0 || candidate.length() == 0)
		    return 0;

		int maxLen = 0;
		int fl = game.length();
		int sl = candidate.length();
		int[][] table = new int[fl+1][sl+1];

		for(int s=0; s <= sl; s++)
			table[0][s] = 0;
		for(int f=0; f <= fl; f++)
			table[f][0] = 0;

		for (int i = 1; i <= fl; i++)
		{
		    for (int j = 1; j <= sl; j++)
		    {
		        if (game.charAt(i-1) == candidate.charAt(j-1))
		        {
		            if (i == 1 || j == 1)
		                table[i][j] = 1;
		            else
		                table[i][j] = table[i - 1][j - 1] + 1;
		            if (table[i][j] > maxLen)
		                maxLen = table[i][j];
		        }
		    }
		}

		return maxLen;
	}

	public boolean isDouble(String gameDescription)
	{
		return gameDescription.indexOf("/") > -1;
	}
}
