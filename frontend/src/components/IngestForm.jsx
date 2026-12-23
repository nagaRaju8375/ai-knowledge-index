import { useState } from "react";
import { ingestItem } from "../api";

export default function IngestForm({ onIngested }) {
  const [sourceType, setSourceType] = useState("note");
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [statusMsg, setStatusMsg] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setStatusMsg("");
    setLoading(true);
    try {
      const res = await ingestItem({
        source_type: sourceType,
        title: title.trim() || undefined,
        content: content.trim(),
      });
      setTitle("");
      setContent("");
      setStatusMsg(res.message);
      onIngested(res.item);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="card" onSubmit={handleSubmit}>
      <h2>Add to Inbox</h2>
      <div className="toggle-row">
        <button
          type="button"
          className={sourceType === "note" ? "tab active" : "tab"}
          onClick={() => setSourceType("note")}
        >
          Note
        </button>
        <button
          type="button"
          className={sourceType === "url" ? "tab active" : "tab"}
          onClick={() => setSourceType("url")}
        >
          URL
        </button>
      </div>

      <input
        type="text"
        placeholder="Optional title"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
      />

      {sourceType === "note" ? (
        <textarea
          rows={4}
          placeholder="Paste a short note, idea, or reference..."
          value={content}
          onChange={(e) => setContent(e.target.value)}
          required
        />
      ) : (
        <input
          type="url"
          placeholder="https://example.com/article"
          value={content}
          onChange={(e) => setContent(e.target.value)}
          required
        />
      )}

      {error && <p className="error">{error}</p>}
      {statusMsg && <p className="success">{statusMsg}</p>}

      <button type="submit" disabled={loading || !content.trim()}>
        {loading ? "Indexing..." : "Save & Index"}
      </button>
    </form>
  );
}
