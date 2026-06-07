import { useEffect, useRef, useState } from "react";
import { Chart, registerables } from "chart.js";
import API from "../api";

Chart.register(...registerables);

export default function ReportsChart() {
  const canvasRef = useRef(null);
  const chartRef  = useRef(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    API.get("/reports/weekly")
      .then((res) => {
        const labels = res.data.map((d) => d.date);
        const counts = res.data.map((d) => d.count);

        if (chartRef.current) chartRef.current.destroy();
        chartRef.current = new Chart(canvasRef.current, {
          type: "bar",
          data: {
            labels,
            datasets: [{
              label: "Trips",
              data: counts,
              backgroundColor: counts.map((c) =>
                c >= 3 ? "rgba(231,76,60,0.7)" : c >= 1 ? "rgba(243,156,18,0.7)" : "rgba(31,142,241,0.4)"
              ),
              borderRadius: 4,
            }],
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
              x: { ticks: { color: "#7a9cbf", font: { size: 10 } }, grid: { color: "rgba(255,255,255,0.04)" } },
              y: { ticks: { color: "#7a9cbf", font: { size: 10 }, stepSize: 1 }, grid: { color: "rgba(255,255,255,0.06)" }, beginAtZero: true },
            },
          },
        });
      })
      .catch(() => setError(true));

    return () => { if (chartRef.current) chartRef.current.destroy(); };
  }, []);

  if (error) return <div className="muted" style={{ fontSize: 12 }}>Chart unavailable</div>;
  return <div style={{ position: "relative", height: 140 }}><canvas ref={canvasRef} /></div>;
}
