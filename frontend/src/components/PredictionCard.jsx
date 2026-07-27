const FEATURE_LABELS = {
    years_experience: { label: "Experience", format: (value) => `${value} ${value === 1 ? "year" : "years"}`, icon: "⌁" },
    skills_match_score: { label: "Technical skills", format: (value) => `${value}%`, icon: "✦" },
    education_level: { label: "Education", format: (value) => value, icon: "◇" },
    project_count: { label: "Projects found", format: (value) => value, icon: "▦" },
    resume_length: { label: "Résumé depth", format: (value) => `${Number(value).toLocaleString()} words`, icon: "≡" },
    github_activity: { label: "GitHub signal", format: (value) => value > 0 ? "Detected" : "Not detected", icon: "⌘" },
    internship_count: { label: "Internships", format: (value) => value, icon: "↗" },
    technical_skills_found: { label: "Skills found", format: (value) => value, icon: "✦" },
    relevant_education: { label: "Relevant degree", format: (value) => value ? "Yes" : "No", icon: "◇" },
};

function numericScore(value) {
    if (typeof value === "number") return value <= 1 ? value * 100 : value;
    const match = String(value ?? "").match(/[\d.]+/);
    return match ? Number(match[0]) : null;
}

function ScoreRing({ value, label, tone = "violet", emptyText = "N/A" }) {
    const score = numericScore(value);
    const display = score === null ? emptyText : `${Math.round(score)}%`;
    const angle = score === null ? 0 : Math.min(Math.max(score, 0), 100) * 3.6;

    return (
        <div className="score-block">
            <div className={`score-ring ${tone}`} style={{ "--score-angle": `${angle}deg` }}>
                <div><strong>{display}</strong><span>{label}</span></div>
            </div>
        </div>
    );
}

function PredictionCard({ result }) {
    const probability = numericScore(result?.prediction?.hiring_probability);
    const shortlisted = ["strong match", "promising candidate"].includes(
        String(result?.prediction?.prediction ?? "").toLowerCase()
    );
    const features = Object.entries(result.features || {});

    return (
        <article className="analysis-card">
            <div className="analysis-header">
                <div>
                    <span className="mini-label">Candidate intelligence</span>
                    <h2>Analysis complete</h2>
                    <p className="filename" title={result.filename}>
                        <span>✓</span>{result.filename}
                    </p>
                </div>
                <span className={`decision-badge ${shortlisted ? "positive" : "neutral"}`}>
                    <i />
                    {result.prediction?.prediction || "Analysis ready"}
                </span>
            </div>

            <div className="score-panel">
                <div className="decision-copy">
                    <span className="section-kicker">Candidate readiness</span>
                    <h3>{shortlisted ? "Strong candidate signal" : "Review candidate fit"}</h3>
                    <p>
                        {shortlisted
                            ? "This profile has strong evidence of relevant skills, practical work, and project experience. Review the evidence below before moving forward."
                            : "Review the profile against the role requirements and use the assistant to investigate specific experience."}
                    </p>
                    <div className="confidence-line">
                        <span>Readiness score</span>
                        <div><i style={{ width: `${Math.min(probability ?? 0, 100)}%` }} /></div>
                        <strong>{probability === null ? "—" : `${Math.round(probability)}%`}</strong>
                    </div>
                </div>
                <div className="rings">
                    <ScoreRing value={result.prediction?.hiring_probability} label="Readiness" />
                    <ScoreRing value={result.match_score} label="JD match" tone="mint" emptyText="Add JD" />
                </div>
            </div>

            <div className="features-section">
                <div className="section-title-row">
                    <div>
                        <span className="section-kicker">Evidence overview</span>
                        <h3>Candidate signals</h3>
                    </div>
                    <span className="signal-count">{features.length} signals extracted</span>
                </div>

                <div className="feature-grid">
                    {features.map(([key, value]) => {
                        const meta = FEATURE_LABELS[key] || {
                            label: key.replaceAll("_", " "),
                            format: (item) => String(item),
                            icon: "•",
                        };
                        return (
                            <div className="feature-item" key={key}>
                                <span className="feature-icon">{meta.icon}</span>
                                <div>
                                    <small>{meta.label}</small>
                                    <strong>{meta.format(value)}</strong>
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>

            <p className="disclaimer">
                <span>i</span>
                This is a role-readiness signal, not a literal prediction of hiring outcome.
            </p>
        </article>
    );
}

export default PredictionCard;
