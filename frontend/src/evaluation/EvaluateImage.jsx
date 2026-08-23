import { useState } from "react";
import MetricCard from "./MetricCard";
import { evaluateImage } from "./evaluationApi";
import "./EvaluateForm.css";

function EvaluateImage() {
  const [originalFile, setOriginalFile] = useState(null);
  const [stegoFile, setStegoFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const handleEvaluate = async () => {
    if (!originalFile || !stegoFile) {
      setError("Please select both the original and stego image.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const data = await evaluateImage(originalFile, stegoFile);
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
        <label>Original (cover) image</label>
        <input
          type="file"
          accept=".png,.bmp,image/png,image/bmp"
          onChange={(e) => setOriginalFile(e.target.files[0] || null)}
        />
      </div>

      <div className="eval-field">
        <label>Stego image</label>
        <input
          type="file"
          accept=".png,.bmp,image/png,image/bmp"
          onChange={(e) => setStegoFile(e.target.files[0] || null)}
        />
      </div>

      {error && <p className="eval-error">{error}</p>}

      <button className="eval-btn" onClick={handleEvaluate} disabled={loading}>
        {loading ? "Evaluating..." : "Evaluate Image Quality"}
      </button>

      <MetricCard title="Image Quality (MSE / PSNR)" metrics={result} />
    </div>
  );
}

export default EvaluateImage;
