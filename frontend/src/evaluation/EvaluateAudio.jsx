import { useState } from "react";
import MetricCard from "./MetricCard";
import { evaluateAudio } from "./evaluationApi";
import "./EvaluateForm.css";

function EvaluateAudio() {
  const [originalFile, setOriginalFile] = useState(null);
  const [stegoFile, setStegoFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const handleEvaluate = async () => {
    if (!originalFile || !stegoFile) {
      setError("Please select both the original and stego audio file.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const data = await evaluateAudio(originalFile, stegoFile);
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
        <label>Original (cover) audio (.wav)</label>
        <input
          type="file"
          accept=".wav"
          onChange={(e) => setOriginalFile(e.target.files[0] || null)}
        />
      </div>

      <div className="eval-field">
        <label>Stego audio (.wav)</label>
        <input
          type="file"
          accept=".wav"
          onChange={(e) => setStegoFile(e.target.files[0] || null)}
        />
      </div>

      {error && <p className="eval-error">{error}</p>}

      <button className="eval-btn" onClick={handleEvaluate} disabled={loading}>
        {loading ? "Evaluating..." : "Evaluate Audio Quality"}
      </button>

      <MetricCard title="Audio Quality (MSE / SNR)" metrics={result} />
    </div>
  );
}

export default EvaluateAudio;
