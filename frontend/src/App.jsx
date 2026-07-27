import { useState } from "react";
import UploadResume from "./components/UploadResume";
import PredictionCard from "./components/PredictionCard";
import ChatBox from "./components/ChatBox";

function App() {
    const [result, setResult] = useState(null);

    return (
        <div className="app-shell">
            <div className="ambient ambient-one" />
            <div className="ambient ambient-two" />

            <header className="topbar">
                <a className="brand" href="#top" aria-label="TalentInsight AI home">
                    <span className="brand-mark">TI</span>
                    <span className="brand-copy">
                        <strong>TalentInsight</strong>
                        <small>AI recruiting intelligence</small>
                    </span>
                </a>

                <div className="system-status" aria-label="AI engine status">
                    <span className="status-dot" />
                    Intelligence engine online
                </div>
            </header>

            <main id="top" className="main-content">
                <section className="hero">
                    <div className="eyebrow">
                        <span>✦</span>
                        Candidate intelligence, reimagined
                    </div>
                    <h1>
                        See the candidate
                        <span> behind the résumé.</span>
                    </h1>
                    <p className="hero-copy">
                        Turn any résumé into a clear, evidence-backed hiring signal
                        in seconds—then explore every detail with your AI copilot.
                    </p>

                    <div className="workflow" aria-label="Analysis workflow">
                        <div className="workflow-step is-active">
                            <span>01</span>
                            Upload résumé
                        </div>
                        <div className="workflow-line" />
                        <div className={`workflow-step ${result ? "is-active" : ""}`}>
                            <span>02</span>
                            Review insight
                        </div>
                        <div className="workflow-line" />
                        <div className={`workflow-step ${result ? "is-active" : ""}`}>
                            <span>03</span>
                            Ask anything
                        </div>
                    </div>
                </section>

                <section className="workspace" aria-label="Candidate analysis workspace">
                    <UploadResume setResult={setResult} />

                    {!result && (
                        <aside className="preview-card">
                            <div className="preview-top">
                                <span className="mini-label">Your analysis</span>
                                <span className="preview-badge">Preview</span>
                            </div>
                            <div className="preview-visual">
                                <div className="score-orbit">
                                    <span>AI</span>
                                </div>
                                <div className="signal-bars" aria-hidden="true">
                                    <i style={{ height: "38%" }} />
                                    <i style={{ height: "58%" }} />
                                    <i style={{ height: "48%" }} />
                                    <i style={{ height: "76%" }} />
                                    <i style={{ height: "92%" }} />
                                    <i style={{ height: "68%" }} />
                                </div>
                            </div>
                            <h2>From document to decision</h2>
                            <p>
                                Get hiring probability, résumé match quality, and
                                a structured view of candidate strengths.
                            </p>
                            <div className="preview-metrics">
                                <div>
                                    <span className="metric-icon metric-purple">↗</span>
                                    <p><strong>Fit signal</strong><small>Decision-ready score</small></p>
                                </div>
                                <div>
                                    <span className="metric-icon metric-mint">✦</span>
                                    <p><strong>AI assistant</strong><small>Context-aware answers</small></p>
                                </div>
                            </div>
                        </aside>
                    )}
                </section>

                {result && (
                    <section className="results-layout" aria-live="polite">
                        <PredictionCard result={result} />
                        <ChatBox enabled candidateName={result.filename} />
                    </section>
                )}

                {!result && <ChatBox enabled={false} />}
            </main>

            <footer>
                <span>TalentInsight AI</span>
                <p>Human judgment, amplified by intelligent signals.</p>
                <span className="footer-secure">● Private by design</span>
            </footer>
        </div>
    );
}

export default App;
