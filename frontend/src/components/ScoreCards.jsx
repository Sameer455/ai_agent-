function ScoreRing({ score, size = 120, strokeWidth = 8 }) {
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;

  const getColor = (s) => {
    if (s >= 70) return "#22c55e";
    if (s >= 50) return "#eab308";
    return "#ef4444";
  };

  return (
    <div className="relative inline-flex items-center justify-center">
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="rgba(255,255,255,0.06)"
          strokeWidth={strokeWidth}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={getColor(score)}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          className="score-ring-circle"
          style={{ transition: "stroke-dashoffset 1.5s ease-out" }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-3xl font-extrabold text-white">{score}%</span>
        <span className="text-[10px] uppercase tracking-widest text-slate-400 mt-0.5">ATS Score</span>
      </div>
    </div>
  );
}

function MetricCard({ value, label, suffix = "%", color }) {
  const colorClass = color || "text-indigo-300";
  return (
    <div className="glass rounded-xl p-5 text-center hover:scale-[1.03] transition-transform duration-300">
      <div className={`text-3xl font-bold ${colorClass}`}>
        {value}{suffix}
      </div>
      <div className="text-xs uppercase tracking-wide text-slate-400 mt-1.5">
        {label}
      </div>
    </div>
  );
}

function getScoreColor(score) {
  if (score >= 70) return "text-green-400";
  if (score >= 50) return "text-yellow-400";
  return "text-red-400";
}

export default function ScoreCards({ result }) {
  return (
    <div className="animate-fade-in-up">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-5 items-center">
        {/* Composite Score Ring */}
        <div className="flex justify-center">
          <div className="glass rounded-2xl p-6 shadow-xl shadow-indigo-950/30">
            <ScoreRing score={result.composite_score} />
          </div>
        </div>

        {/* Semantic Match */}
        <MetricCard
          value={result.semantic_score}
          label="Semantic Match"
          color={getScoreColor(result.semantic_score)}
        />

        {/* Skill Coverage */}
        <MetricCard
          value={result.skill_coverage_pct}
          label="Skill Coverage"
          color={getScoreColor(result.skill_coverage_pct)}
        />

        {/* Experience */}
        <MetricCard
          value={result.experience_years}
          suffix=" yrs"
          label={result.experience_gap}
          color="text-indigo-300"
        />
      </div>
    </div>
  );
}
