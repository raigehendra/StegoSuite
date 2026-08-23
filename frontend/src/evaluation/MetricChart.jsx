import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Cell,
  LabelList,
} from "recharts";
import "./MetricChart.css";

// Builds one entry per metric using the REAL value for both the bar height
// and the label above it - nothing is rescaled or inverted. Because MSE,
// dB-based metrics, and percentages all have different natural ranges, the
// Y axis auto-fits to whatever metrics are actually present (see YAxis
// domain below), so each bar's height is a true, literal read of its value.
// "score" is kept only to pick a red/yellow/teal color per bar - it has no
// effect on height.
function buildChartData(metrics) {
  const data = [];

  if (metrics.mse !== undefined && metrics.mse !== null) {
    data.push({
      name: "MSE",
      value: metrics.mse,
      score: Math.max(0, 100 - Math.min(100, metrics.mse)),
      raw: `${metrics.mse} (lower is better)`,
      label: `${metrics.mse}`,
    });
  }

  if (metrics.psnr_db !== undefined && metrics.psnr_db !== null) {
    const isInf = metrics.psnr_db === "inf";
    const val = isInf ? Infinity : metrics.psnr_db;
    data.push({
      name: "PSNR",
      // Infinity can't be plotted, so an "inf" (identical images) result is
      // capped to a tall-but-finite bar; the label still reads the real "inf".
      value: isInf ? 60 : val,
      score: isInf ? 100 : Math.max(0, Math.min(100, (val / 50) * 100)),
      raw: isInf ? "inf dB (identical)" : `${metrics.psnr_db} dB`,
      label: isInf ? "inf dB" : `${metrics.psnr_db} dB`,
    });
  }

  if (metrics.snr_db !== undefined && metrics.snr_db !== null) {
    const isPosInf = metrics.snr_db === "inf";
    const isNegInf = metrics.snr_db === "-inf";
    const val = isPosInf ? Infinity : isNegInf ? -Infinity : metrics.snr_db;
    data.push({
      name: "SNR",
      value: isPosInf ? 60 : isNegInf ? 0 : val,
      score: isPosInf ? 100 : isNegInf ? 0 : Math.max(0, Math.min(100, (val / 40) * 100)),
      raw: `${metrics.snr_db} dB`,
      label: `${metrics.snr_db} dB`,
    });
  }

  if (metrics.accuracy_percent !== undefined && metrics.accuracy_percent !== null) {
    data.push({
      name: "Msg Accuracy",
      value: metrics.accuracy_percent,
      score: metrics.accuracy_percent,
      raw: `${metrics.accuracy_percent}%`,
      label: `${metrics.accuracy_percent}%`,
    });
  }

  if (metrics.capacity_used_percent !== undefined && metrics.capacity_used_percent !== null) {
    data.push({
      name: "Capacity Used",
      value: metrics.capacity_used_percent,
      score: Math.min(100, metrics.capacity_used_percent),
      raw: `${metrics.capacity_used_percent}%`,
      label: `${metrics.capacity_used_percent}%`,
    });
  }

  return data;
}

function scoreColor(score) {
  if (score >= 90) return "#2dd4bf";
  if (score >= 70) return "#facc15";
  return "#f87171";
}

function BarTopLabel({ x, y, width, value }) {
  if (value === undefined || value === null) return null;
  return (
    <text
      x={x + width / 2}
      y={y - 8}
      textAnchor="middle"
      className="metric-chart-bar-label"
    >
      {value}
    </text>
  );
}

function CustomTooltip({ active, payload }) {
  if (!active || !payload || !payload.length) return null;
  const point = payload[0].payload;
  return (
    <div className="metric-chart-tooltip">
      <strong>{point.name}</strong>
      <div>{String(point.raw)}</div>
    </div>
  );
}

function MetricChart({ metrics }) {
  const data = buildChartData(metrics || {});
  if (data.length === 0) return null;

  return (
    <div className="metric-chart">
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={data} margin={{ top: 24, right: 8, left: -16, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#232733" vertical={false} />
          <XAxis dataKey="name" tick={{ fill: "#9aa3af", fontSize: 12 }} axisLine={{ stroke: "#2a2f3a" }} />
          <YAxis domain={[0, (dataMax) => Math.ceil(dataMax * 1.15)]} tick={{ fill: "#9aa3af", fontSize: 12 }} axisLine={{ stroke: "#2a2f3a" }} />
          <Tooltip content={<CustomTooltip />} cursor={{ fill: "rgba(45, 212, 191, 0.06)" }} />
          <Bar dataKey="value" radius={[6, 6, 0, 0]}>
            {data.map((entry, index) => (
              <Cell key={index} fill={scoreColor(entry.score)} />
            ))}
            <LabelList dataKey="label" position="top" content={<BarTopLabel />} />
          </Bar>
        </BarChart>
      </ResponsiveContainer>
      <p className="metric-chart-note">
        Bar height reflects each metric's actual value - the exact figure is also shown above each bar.
      </p>
    </div>
  );
}

export default MetricChart;
