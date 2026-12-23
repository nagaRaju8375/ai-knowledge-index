import { useState } from "react";
import { queryInbox } from "../api";

export default function QueryPanel() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleAsk(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await queryInbox(question.trim());
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <h2>Ask Your Inbox</h2>
      <form className="query-form" onSubmit={handleAsk}>
        <input
          type="text"
          placeholder="What did I save about RAG or deployment?"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          required
          minLength={3}
        />
        <button type="submit" disabled={loading || question.trim().length < 3}>
          {loading ? "Thinking..." : "Ask"}
        </button>
      </form>

      {error && <p className="error">{error}</p>}

      {result && (
        <div className="answer-box">
          <h3>Answer</h3>
          <p>{result.answer}</p>

          {result.citations.length > 0 && (
            <div className="citations">
              <h4>Cited Sources</h4>
              {result.citations.map((c, idx) => (
                <div key={`${c.item_id}-${idx}`} className="citation">
                  <div className="citation-header">
                    <strong>
                      [Source {idx + 1}] {c.title}
                    </strong>
                    <span className="score">score: {c.similarity_score}</span>
                  </div>
                  <p className="snippet">{c.snippet}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
