import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend,
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend);

export default function PowerChart({ current = 0, predicted = 0 }) {
  // mock timeseries for demo; replace with real timeseries from backend later
  const labels = ["10:00", "10:15", "10:30", "10:45", "11:00", "11:15", "11:30"];
  const dataPoints = [480, 500, 520, 540, current || 542.4, 560, predicted || 610];

  const data = {
    labels,
    datasets: [
      {
        label: "Power Usage (kW)",
        data: dataPoints,
        borderColor: "#1f8ef1",
        backgroundColor: "rgba(31,142,241,0.12)",
        tension: 0.3,
        pointRadius: 3,
      },
    ],
  };

  const options = {
    responsive: true,
    plugins: {
      legend: { display: false },
      tooltip: { mode: "index", intersect: false },
    },
    scales: {
      x: { grid: { display: false } },
      y: {
        beginAtZero: false,
        grid: { color: "rgba(255,255,255,0.03)" },
      },
    },
  };

  return (
    <div className="power-chart card" style={{ padding: 12 }}>
      <Line data={data} options={options} />
      <div className="chart-meta" style={{ marginTop: 8, display: "flex", gap: 12 }}>
        <div>Current Load: <strong>{current} kW</strong></div>
        <div>Predicted Peak: <strong>{predicted} kW</strong></div>
      </div>
    </div>
  );
}