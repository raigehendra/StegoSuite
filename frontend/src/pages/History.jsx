import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import API_BASE_URL from "../config";
import SideBar from "./sidebar";
import "./History.css";

function History() {
  const navigate = useNavigate();
  const [history, setHistory] = useState([]);
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const userId = localStorage.getItem("user_id");
    if (!userId) {
      navigate("/");
      return;
    }

    fetch(`${API_BASE_URL}/history/${userId}`)
      .then((response) => {
        if (!response.ok) throw new Error("Failed to load history");
        return response.json();
      })
      .then((data) => setHistory(data.history || []))
      .catch(() => setError("Couldn't load your history right now."))
      .finally(() => setLoading(false));
  }, [navigate]);

  const filteredHistory = useMemo(() => {
    const query = search.trim().toLowerCase();
    return history.filter((item) => {
      const matchesFilter =
        filter === "all" ||
        (filter === "hide" && item.operation === "hide") ||
        (filter === "extract" && item.operation === "extract") ||
        (filter === "failed" && item.status !== "success");
      const filename = String(item.filename || item.file_name || "").toLowerCase();
      return matchesFilter && (!query || filename.includes(query));
    });
  }, [history, filter, search]);

  return (
    <div className="history-layout">
      <SideBar />
      <main className="history-main">
        <div className="history-header">
          <div>
            <h1>History</h1>
            <p>Review your recent hide and extract operations.</p>
          </div>
          <button className="history-back" onClick={() => navigate("/homepage")}>
            Back to dashboard
          </button>
        </div>

        <div className="history-toolbar">
          <input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search by filename..."
            aria-label="Search history by filename"
          />
          <div className="history-filters">
            {["all", "hide", "extract", "failed"].map((value) => (
              <button
                key={value}
                className={filter === value ? "selected" : ""}
                onClick={() => setFilter(value)}
              >
                {value[0].toUpperCase() + value.slice(1)}
              </button>
            ))}
          </div>
        </div>

        {loading && <p className="history-message">Loading history...</p>}
        {error && <p className="history-message error">{error}</p>}
        {!loading && !error && filteredHistory.length === 0 && (
          <p className="history-message">No matching history records.</p>
        )}

        {!loading && !error && filteredHistory.length > 0 && (
          <div className="history-list">
            {filteredHistory.map((item) => (
              <article className="history-item" key={item._id}>
                <div>
                  <strong>{item.filename || item.file_name || "Unnamed file"}</strong>
                  <span>{item.operation || "operation"} · {item.media_type || item.type || "media"}</span>
                </div>
                <div className="history-meta">
                  <span className={`history-status ${item.status === "success" ? "success" : "failed"}`}>
                    {item.status || "unknown"}
                  </span>
                  <time dateTime={item.timestamp}>
                    {item.timestamp ? new Date(item.timestamp).toLocaleString() : "Unknown time"}
                  </time>
                </div>
              </article>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

export default History;
