// ReportsChart.jsx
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

export default function ReportsChart() {
  const labels = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"];
  const power = [4800,5200,5600,5400,6000,6200,5800]; // mock weekly totals
  const trips = [2,3,1,4,2,5,1]; // mock trips

  const data = {
    labels,
    datasets: [
      { label: "Power Usage (kW)", data: power, borderColor: "#1f8ef1", backgroundColor: "rgba(31,142,241,0.12)", yAxisID: "y1", tension:0.3 },
      { label: "Breaker Trips", data: trips, borderColor: "#ff6b6b", backgroundColor: "rgba(255,107,107,0.12)", yAxisID: "y2", tension:0.3 }
    ]
  };

  const options = {
    responsive: true,
    interaction: { mode: "index", intersect: false },
    scales: {
      y1: { type: "linear", position: "left", grid: { display: false } },
      y2: { type: "linear", position: "right", grid: { display: false }, ticks: { stepSize: 1 } }
    },
    plugins: { legend: { position: "top" } }
  };

  return <div style={{height:220}}><Line data={data} options={options} /></div>;
}
