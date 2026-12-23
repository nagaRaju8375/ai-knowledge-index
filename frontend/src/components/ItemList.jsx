export default function ItemList({ items, loading, error }) {
  return (
    <div className="card">
      <h2>Saved Items ({items.length})</h2>
      {loading && <p className="muted">Loading items...</p>}
      {error && <p className="error">{error}</p>}
      {!loading && items.length === 0 && (
        <p className="muted">No items saved yet. Add a note or URL to get started.</p>
      )}
      <ul className="item-list">
        {items.map((item) => (
          <li key={item.id} className="item">
            <div className="item-header">
              <strong>{item.title}</strong>
              <span className="badge">{item.source_type}</span>
            </div>
            <p className="preview">{item.preview}</p>
            <div className="meta">
              <span>{item.chunk_count} chunk(s)</span>
              <span>{new Date(item.created_at).toLocaleString()}</span>
              {item.source_url && (
                <a href={item.source_url} target="_blank" rel="noreferrer">
                  Open link
                </a>
              )}
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
