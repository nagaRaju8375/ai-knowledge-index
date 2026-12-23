import { useEffect, useState } from "react";
import { fetchItems } from "./api";
import IngestForm from "./components/IngestForm";
import ItemList from "./components/ItemList";
import QueryPanel from "./components/QueryPanel";

export default function App() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchItems()
      .then((data) => setItems(data.items))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  function handleIngested(newItem) {
    setItems((prev) => [newItem, ...prev]);
  }

  return (
    <main className="container">
      <header className="header">
        <h1>AI Knowledge Inbox</h1>
        <p className="muted">Save notes or URLs and ask grounded questions over them.</p>
      </header>

      <div className="grid">
        <section className="stack">
          <IngestForm onIngested={handleIngested} />
          <ItemList items={items} loading={loading} error={error} />
        </section>
        <section>
          <QueryPanel />
        </section>
      </div>
    </main>
  );
}
