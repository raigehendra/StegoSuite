import { useState } from "react";
import "./MetricCard.css";
import MetricChart from "./MetricChart";

// Maps a quality_rating string returned by the backend to a badge color.
function badgeClass(rating) {
  if (!rating) return "badge-neutral";
  if (rating.startsWith("Excellent") || rating.startsWith("Identical")) return "badge-good";
  if (rating.startsWith("Good")) return "badge-good";
  if (rating.startsWith("Acceptable")) return "badge-ok";
  return "badge-poor";
}

function Row({ label, value }) {
  if (value === undefined || value === null) return null;
  return (
    <div className="metric-row">
      <span className="metric-label">{label}</span>
      <span className="metric-value">{String(value)}</span>
    </div>
  );
}

// title: card heading, e.g. "Image Quality"
// metrics: the JSON object returned by one of the /evaluate/* endpoints,
//          or the quality_evaluation object auto-attached to a decode response
function MetricCard({ title, metrics }) {
  const [showChart, setShowChart] = useState(false);

  if (!metrics) return null;

  const rating = metrics.quality_rating;
  const hasChartableData = ["mse", "psnr_db", "ssim", "snr_db", "accuracy_percent", "capacity_used_percent"]
    .some((key) => metrics[key] !== undefined && metrics[key] !== null);

  return (
    <div className="metric-card">
      <div className="metric-card-header">
        <h3>{title}</h3>
        {rating && <span className={`badge ${badgeClass(rating)}`}>{rating}</span>}
      </div>

      {metrics.auto_detected && (
        <p className="metric-auto-note">
          Detected automatically — original file was recognized, no manual upload needed
          {metrics.matched_original_filename ? ` (matched: ${metrics.matched_original_filename})` : ""}.
        </p>
      )}

      <div className="metric-card-body">
        <Row label="MSE" value={metrics.mse} />
        <Row label="PSNR (dB)" value={metrics.psnr_db} />
        <Row label="SSIM" value={metrics.ssim} />
        <Row label="SSIM rating" value={metrics.ssim_rating} />
        <Row label="SNR (dB)" value={metrics.snr_db} />
        <Row label="Bit Error Rate" value={metrics.bit_error_rate} />
        <Row label="Accuracy (%)" value={metrics.accuracy_percent} />
        <Row label="Exact message match" value={
          metrics.exact_match === undefined ? undefined : (metrics.exact_match ? "Yes" : "No")
        } />
        <Row label="Samples compared" value={metrics.samples_compared} />
        <Row label="Dimensions evaluated" value={
          metrics.dimensions_evaluated
            ? `${metrics.dimensions_evaluated.width} x ${metrics.dimensions_evaluated.height}`
            : undefined
        } />
        <Row label="Embedding capacity used" value={
          metrics.capacity_used_percent !== undefined
            ? `${metrics.capacity_used_percent}% (${metrics.bits_used} / ${metrics.capacity_bits} bits)`
            : undefined
        } />
        {metrics.cropped_for_comparison && (
          <p className="metric-note">
            Note: image sizes differed slightly, so both were auto-cropped to their shared region before comparing.
          </p>
        )}
        {metrics.trimmed_for_comparison && (
          <p className="metric-note">
            Note: audio lengths differed slightly, so both were trimmed to the same length before comparing.
          </p>
        )}

        {hasChartableData && (
          <>
            <button
              type="button"
              className="metric-chart-toggle"
              onClick={() => setShowChart((v) => !v)}
            >
              {showChart ? "Hide Graph" : "View Graph"}
            </button>
            {showChart && <MetricChart metrics={metrics} />}
          </>
        )}
      </div>
    </div>
  );
}

export default MetricCard;
