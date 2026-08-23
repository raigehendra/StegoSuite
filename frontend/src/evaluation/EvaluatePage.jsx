import { useState } from "react";
import { useNavigate } from "react-router-dom";
import EvaluateImage from "./EvaluateImage";
import EvaluateAudio from "./EvaluateAudio";
import "./EvaluatePage.css";

const TABS = [
  { key: "image", label: "Image (MSE / PSNR)" },
  { key: "audio", label: "Audio (MSE / SNR)" },
];

function EvaluatePage() {
  const [activeTab, setActiveTab] = useState("image");
  const navigate = useNavigate();

  return (
    <div className="evaluate-page">
      <button
        type="button"
        className="evaluate-back-btn"
        onClick={() => navigate("/homepage")}
      >
        ← Back to Main
      </button>
      <h2>Performance Evaluation</h2>
      <p className="evaluate-subtitle">
        Upload the original and stego files to compute the quality metrics used
        in this project.
      </p>

      <div className="evaluate-tabs">
        {TABS.map((tab) => (
          <button
            key={tab.key}
            className={`evaluate-tab ${activeTab === tab.key ? "active" : ""}`}
            onClick={() => setActiveTab(tab.key)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <div className="evaluate-content">
        {activeTab === "image" && <EvaluateImage />}
        {activeTab === "audio" && <EvaluateAudio />}
      </div>
    </div>
  );
}

export default EvaluatePage;
