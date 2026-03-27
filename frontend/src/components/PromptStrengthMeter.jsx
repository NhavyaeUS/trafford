import { useMemo } from "react";

export default function PromptStrengthMeter({ userInput }) {
  const { score, advice } = useMemo(() => {
    let currentScore = 0;
    const missing = [];

    // Length > 80 check
    if (userInput.length > 80) {
      currentScore += 25;
    } else {
      missing.push("Make it longer (> 80 chars) for a real plan");
    }

    // Number check
    if (/\d+/.test(userInput)) {
      currentScore += 25;
    } else {
      missing.push("Add numbers for better data extraction (e.g. $5k, 3 months)");
    }

    // Domain Keywords check
    const domainKeywords = ["market", "budget", "audience", "competitor", "risk", "roi", "scale"];
    const hasDomainKeyword = domainKeywords.some(kw => userInput.toLowerCase().includes(kw));
    if (hasDomainKeyword) {
      currentScore += 25;
    } else {
      missing.push("Mention domain keywords (e.g. market, budget, audience)");
    }

    // Action Verbs check
    const actionVerbs = ["evaluate", "build", "research", "calculate", "strategy", "analyze", "predict", "compare", "optimize"];
    const hasActionVerb = actionVerbs.some(verb => userInput.toLowerCase().includes(verb));
    if (hasActionVerb) {
      currentScore += 25;
    } else {
      missing.push("Use action verbs (e.g. evaluate, build, research)");
    }

    let finalAdvice = "";
    if (currentScore === 100) {
      finalAdvice = "Perfect! Your prompt is strong and actionable.";
    } else if (missing.length > 0) {
      finalAdvice = missing[0]; // Show the first missing criteria as advice
    }

    return { score: currentScore, advice: finalAdvice };
  }, [userInput]);

  let barColor = "bg-red-500";
  if (score > 30 && score <= 70) barColor = "bg-yellow-500";
  else if (score > 70) barColor = "bg-green-500";

  return (
    <div className="w-full mt-2">
      <div className="h-1.5 w-full bg-slate-800 rounded-full overflow-hidden">
        <div 
          className={`h-full transition-all duration-500 ease-out ${barColor}`} 
          style={{ width: `${score}%` }}
        />
      </div>
      <p className="text-xs text-slate-500 mt-1.5 transition-colors">
        {advice}
      </p>
    </div>
  );
}
