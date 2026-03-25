import { useState, useEffect } from "react"

export default function StrategyPanel({ strategies, evaluation, selectedStrategy, phase }) {
  const [revealedCount, setRevealedCount] = useState(0)
  const [showEvaluation, setShowEvaluation] = useState(false)
  const [animatedScores, setAnimatedScores] = useState({})

  // Animate strategies appearing one by one
  useEffect(() => {
    if (strategies.length > 0 && revealedCount < strategies.length) {
      const timer = setTimeout(() => {
        setRevealedCount(prev => prev + 1)
      }, 400)
      return () => clearTimeout(timer)
    }
  }, [strategies, revealedCount])

  // Animate evaluation appearing
  useEffect(() => {
    if (evaluation) {
      const timer = setTimeout(() => setShowEvaluation(true), 300)
      return () => clearTimeout(timer)
    }
  }, [evaluation])

  // Animate scores counting up
  useEffect(() => {
    if (evaluation && showEvaluation) {
      evaluation.evaluations.forEach((ev, i) => {
        const steps = 20
        const increment = ev.overall_score / steps
        let current = 0
        const interval = setInterval(() => {
          current += increment
          if (current >= ev.overall_score) {
            current = ev.overall_score
            clearInterval(interval)
          }
          setAnimatedScores(prev => ({
            ...prev,
            [ev.strategy_id]: Math.round(current)
          }))
        }, 30)
      })
    }
  }, [evaluation, showEvaluation])

  if (!strategies || strategies.length === 0) return null

  const STRATEGY_ICONS = {
    market_first: { letter: "M", color: "#3b82f6" },
    risk_first: { letter: "R", color: "#ef4444" },
    execution_first: { letter: "E", color: "#22c55e" }
  }

  const isSelected = (strategyId) => selectedStrategy?.id === strategyId
  const getEval = (strategyId) => evaluation?.evaluations?.find(e => e.strategy_id === strategyId)

  return (
    <div className="strategy-panel fade-in">
      <div className="strategy-header">
        <div className="strategy-header-left">
          <div className={`strategy-pulse ${evaluation ? 'done' : 'active'}`} />
          <h3 className="strategy-title">Tree-of-Thought Planning</h3>
        </div>
        {evaluation && (
          <span className="strategy-badge fade-in">
            Strategy Selected
          </span>
        )}
      </div>
      <p className="strategy-subtitle">
        {!evaluation 
          ? "Generating multiple reasoning strategies..."
          : `Selected: ${selectedStrategy?.name} (confidence: ${evaluation.confidence}%)`
        }
      </p>

      {/* Strategy Cards */}
      <div className="strategy-cards">
        {strategies.map((strategy, index) => {
          const ev = getEval(strategy.id)
          const score = animatedScores[strategy.id] || 0
          const selected = isSelected(strategy.id)
          const revealed = index < revealedCount

          return (
            <div
              key={strategy.id}
              className={`strategy-card ${revealed ? 'revealed' : ''} ${selected ? 'selected' : ''} ${evaluation && !selected ? 'dimmed' : ''}`}
            >
              {/* Selection indicator */}
              {selected && (
                <div className="strategy-selected-badge">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3">
                    <path d="M5 13l4 4L19 7" strokeLinecap="round" strokeLinejoin="round"/>
                  </svg>
                  OPTIMAL
                </div>
              )}

              <div className="strategy-card-header">
                <span className="strategy-icon" style={{
                  background: STRATEGY_ICONS[strategy.id]?.color || '#8b5cf6',
                  color: '#fff',
                  width: '28px',
                  height: '28px',
                  borderRadius: '6px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: '0.75rem',
                  fontWeight: 700
                }}>
                  {STRATEGY_ICONS[strategy.id]?.letter || '?'}
                </span>
                <div>
                  <h4 className="strategy-name">{strategy.name}</h4>
                  <p className="strategy-desc">{strategy.description}</p>
                </div>
              </div>

              {/* Priority areas */}
              <div className="strategy-priorities">
                {strategy.priority_areas.map((area, i) => (
                  <span key={i} className="strategy-priority-tag">{area}</span>
                ))}
              </div>

              {/* Reasoning */}
              <p className="strategy-reasoning">{strategy.reasoning}</p>

              {/* Strengths & Blind spots */}
              <div className="strategy-meta">
                <div className="strategy-meta-item strength">
                  <span className="meta-label">Strength</span>
                  <span className="meta-value">{strategy.strength}</span>
                </div>
                <div className="strategy-meta-item blindspot">
                  <span className="meta-label">Blind spot</span>
                  <span className="meta-value">{strategy.blind_spot}</span>
                </div>
              </div>

              {/* Evaluation scores */}
              {showEvaluation && ev && (
                <div className="strategy-scores fade-in">
                  <div className="score-bar-container">
                    <div className="score-bar-row">
                      <span className="score-label">Relevance</span>
                      <div className="score-bar-track">
                        <div
                          className={`score-bar-fill ${selected ? 'selected' : ''}`}
                          style={{ width: `${ev.relevance_score}%` }}
                        />
                      </div>
                      <span className="score-value">{ev.relevance_score}</span>
                    </div>
                    <div className="score-bar-row">
                      <span className="score-label">Completeness</span>
                      <div className="score-bar-track">
                        <div
                          className={`score-bar-fill ${selected ? 'selected' : ''}`}
                          style={{ width: `${ev.completeness_score}%` }}
                        />
                      </div>
                      <span className="score-value">{ev.completeness_score}</span>
                    </div>
                    <div className="score-bar-row">
                      <span className="score-label">Actionability</span>
                      <div className="score-bar-track">
                        <div
                          className={`score-bar-fill ${selected ? 'selected' : ''}`}
                          style={{ width: `${ev.actionability_score}%` }}
                        />
                      </div>
                      <span className="score-value">{ev.actionability_score}</span>
                    </div>
                  </div>
                  <div className="score-overall">
                    <span className="score-overall-label">Overall</span>
                    <span className={`score-overall-value ${selected ? 'selected' : ''}`}>{score}</span>
                  </div>
                  <p className="score-rationale">{ev.rationale}</p>
                </div>
              )}
            </div>
          )
        })}
      </div>

      {/* Selection reason */}
      {evaluation && showEvaluation && (
        <div className="strategy-selection-reason fade-in">
          <div className="selection-reason-icon" style={{width:'24px',height:'24px',borderRadius:'50%',background:'#7c3aed',display:'flex',alignItems:'center',justifyContent:'center',color:'#fff',fontSize:'0.7rem',fontWeight:700,flexShrink:0}}>AI</div>
          <div>
            <p className="selection-reason-label">Decision Rationale</p>
            <p className="selection-reason-text">{evaluation.selection_reason}</p>
          </div>
        </div>
      )}
    </div>
  )
}
