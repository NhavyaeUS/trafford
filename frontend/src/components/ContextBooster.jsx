import { useMemo } from "react";

export default function ContextBooster({ userInput, onSuggestionClick }) {
  const suggestions = useMemo(() => {
    const missing = [];
    const text = userInput.toLowerCase();

    // Check numbers
    if (!/\d+/.test(text)) {
      missing.push({ label: "Budget ($)", append: "[Considering a budget of $___]" });
      missing.push({ label: "Timeline (Months)", append: "[Over a timeline of ___ months]" });
    }

    // Check business nouns
    const businessNouns = ["roi", "competitors", "risk", "market", "audience"];
    const hasNouns = businessNouns.some(n => text.includes(n));
    if (!hasNouns) {
      missing.push({ label: "Competitors", append: "[Analyzing competitors like ___]" });
      missing.push({ label: "Risk Factors", append: "[Mitigating risk factors such as ___]" });
      missing.push({ label: "Market Size", append: "[Targeting a market size of ___]" });
    }

    // Check strong verbs
    const strongVerbs = ["optimize", "forecast", "evaluate", "build", "strategy", "analyze", "predict"];
    const hasVerbs = strongVerbs.some(v => text.includes(v));
    if (!hasVerbs) {
      missing.push({ label: "Forecast ROI", append: "[To forecast an ROI of ___]" });
      missing.push({ label: "Evaluate Risks", append: "[And evaluate potential risks by ___]" });
    }

    return missing;
  }, [userInput]);

  if (!suggestions.length || userInput.trim().length === 0) return null;

  return (
    <>
      {suggestions.map((suggestion, idx) => (
        <button
          key={idx}
          onClick={() => onSuggestionClick(suggestion.append)}
          className="text-xs px-3 py-1.5 rounded-full bg-slate-800 text-slate-300 
                     border border-purple-500/30 hover:bg-purple-600 hover:text-white 
                     transition-colors font-medium cursor-pointer flex items-center gap-1"
        >
          <span className="text-purple-400 font-bold">+</span> {suggestion.label}
        </button>
      ))}
    </>
  );
}
