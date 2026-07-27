import { useState } from "react";
import api from "../services/api";

const SUGGESTIONS = [
    "What are their strongest skills?",
    "Summarize their experience",
    "What should I ask in the interview?",
];

function ChatBox({ enabled = true, candidateName = "" }) {
    const [question, setQuestion] = useState("");
    const [messages, setMessages] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    const askQuestion = async (preset) => {
        const nextQuestion = (typeof preset === "string" ? preset : question).trim();
        if (!nextQuestion || loading || !enabled) return;

        setMessages((current) => [...current, { role: "user", text: nextQuestion }]);
        setQuestion("");
        setError("");
        setLoading(true);

        try {
            const res = await api.post("/ask", { question: nextQuestion });
            setMessages((current) => [...current, { role: "assistant", text: res.data.answer }]);
        } catch (err) {
            console.error(err);
            setError("The assistant couldn’t respond. Please try again.");
        } finally {
            setLoading(false);
        }
    };

    if (!enabled) {
        return (
            <section className="assistant-teaser">
                <div className="assistant-orb">✦</div>
                <div>
                    <span className="mini-label">Talent copilot</span>
                    <h2>Ask deeper questions after analysis</h2>
                    <p>
                        Once your résumé is processed, explore strengths, experience,
                        gaps, and interview topics in a natural conversation.
                    </p>
                </div>
                <div className="teaser-prompts" aria-hidden="true">
                    <span>Summarize their experience</span>
                    <span>Where are the strongest signals?</span>
                    <span>Suggest interview questions</span>
                </div>
            </section>
        );
    }

    return (
        <article className="chat-card">
            <div className="chat-header">
                <div className="assistant-avatar">✦</div>
                <div>
                    <h2>Talent copilot</h2>
                    <p><span /> Ready · Context loaded</p>
                </div>
                <span className="ai-pill">AI</span>
            </div>

            <div className="chat-context">
                <span>Reading</span>
                <strong title={candidateName}>{candidateName}</strong>
            </div>

            <div className="messages" aria-live="polite">
                {messages.length === 0 && (
                    <div className="welcome-message">
                        <span>✦</span>
                        <div>
                            <strong>What would you like to know?</strong>
                            <p>I can help you explore the candidate’s profile and prepare for the next step.</p>
                        </div>
                    </div>
                )}

                {messages.map((message, index) => (
                    <div className={`message ${message.role}`} key={`${message.role}-${index}`}>
                        {message.role === "assistant" && <span className="message-avatar">✦</span>}
                        <p>{message.text}</p>
                    </div>
                ))}

                {loading && (
                    <div className="message assistant">
                        <span className="message-avatar">✦</span>
                        <div className="typing" aria-label="Assistant is thinking"><i /><i /><i /></div>
                    </div>
                )}
            </div>

            {messages.length === 0 && (
                <div className="suggestions">
                    {SUGGESTIONS.map((suggestion) => (
                        <button type="button" key={suggestion} onClick={() => askQuestion(suggestion)}>
                            {suggestion}<span>↗</span>
                        </button>
                    ))}
                </div>
            )}

            {error && <p className="chat-error" role="alert">{error}</p>}

            <div className="composer">
                <textarea
                    rows="1"
                    placeholder="Ask about this candidate…"
                    value={question}
                    onChange={(event) => setQuestion(event.target.value)}
                    onKeyDown={(event) => {
                        if (event.key === "Enter" && !event.shiftKey) {
                            event.preventDefault();
                            askQuestion();
                        }
                    }}
                    aria-label="Question for Talent copilot"
                />
                <button
                    type="button"
                    onClick={() => askQuestion()}
                    disabled={!question.trim() || loading}
                    aria-label="Send question"
                >
                    ↑
                </button>
            </div>
            <small className="composer-note">Press Enter to send · Shift + Enter for a new line</small>
        </article>
    );
}

export default ChatBox;
