package es.surebet.domain.surebet;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import es.surebet.domain.event.result.EventCombinedBookmakersResults;
import es.surebet.domain.event.result.Result;
import es.surebet.domain.holder.Holder;

public class SurebetResolver {
	
	public List<EventCombinedBookmakersResults> compute(Map<Holder, List<Result>> resultsByHolder, SurebetStrategy strategy){
		
		List<EventCombinedBookmakersResults> surebets = new ArrayList<EventCombinedBookmakersResults>();

		int holdersRequired = resultsByHolder.size();
		List<List<Result>> resultsMatrix = new ArrayList<List<Result>>();
		for(List<Result> entry : resultsByHolder.values()){
			resultsMatrix.add(entry);
			if (entry.size() > 0 && entry.get(0).getOddsMessage() != null)
				holdersRequired = entry.get(0).getOddsMessage().getHoldersRequired();
		}
		
		if (resultsByHolder.size() == holdersRequired)
		{
			ArrayList<EventCombinedBookmakersResults> arrayList = new ArrayList<EventCombinedBookmakersResults>();
			permutations(0, null, resultsMatrix, arrayList);
			
			for (EventCombinedBookmakersResults combinedBet : arrayList) {
				if(strategy.isSurebet(combinedBet)){
					surebets.add(combinedBet);
				}
			}
		}
		
		return surebets;
	}
	
	

	
	private void permutations(int depth,EventCombinedBookmakersResults previous,List<List<Result>> matrix, List<EventCombinedBookmakersResults> combinedBets){
			
			if(depth == matrix.size()){
				combinedBets.add(previous);
				return;
			}
		
			for (Result result :  matrix.get(depth)) {
				EventCombinedBookmakersResults newCombined = new EventCombinedBookmakersResults(previous);
				newCombined.append(result);					
				permutations(depth+1 , newCombined, matrix, combinedBets);
			}
		
	}
	
}

