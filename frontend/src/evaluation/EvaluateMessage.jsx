import { useState } from "react";
import MetricCard from "./MetricCard";
import { evaluateMessage } from "./evaluationApi";
import "./EvaluateForm.css";

function EvaluateMessage() {
  const [originalMessage, setOriginalMessage] = useState("");
  const [extractedMessage, setExtractedMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const handleEvaluate = async () => {
    if (!originalMessage || !extractedMessage) {
      setError("Please enter both the original and the extracted message.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const data = await evaluateMessage(originalMessage, extractedMessage);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="eval-form">
      <div className="eval-field">
        <label>Original secret message</label>
        <textarea
          rows={3}
          placeholder="The message you embedded"
          value={originalMessage}
          onChange={(e) => setOriginalMessage(e.target.value)}
        />
      </div>

      <div className="eval-field">
        <label>Extracted message</label>
        <textarea
          rows={3}
          placeholder="The message your decode step recovered"
          value={extractedMessage}
          onChange={(e) => setExtractedMessage(e.target.value)}
        />
      </div>

      {error && <p className="eval-error">{error}</p>}

      <button className="eval-btn" onClick={handleEvaluate} disabled={loading}>
        {loading ? "Evaluating..." : "Evaluate Message Recovery"}
      </button>

      <MetricCard title="Message Recovery (Bit Error Rate)" metrics={result} />
    </div>
  );
}

export default EvaluateMessage;
