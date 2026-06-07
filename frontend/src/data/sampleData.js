const sampleData = {
  summary: {
    totalRooms: 524,
    activeAlerts: 12,
    normalStatus: 508,
    currentLoadKW: 542.4,
    predictedPeakKW: 610.0
  },
  floors: [
    { id: 1, name: "F1", rooms: [101,102,103,104] },
    { id: 2, name: "F2", rooms: [201,202,203,204] },
    { id: 3, name: "F3", rooms: [301,302,303,304] }
  ],
  rooms: [
    { id: "101", floor: 1, status: "Normal", tripped: 0, occupancy: "Occupied", severity: "Low", lastUpdated: "5 mins ago" },
    { id: "102", floor: 1, status: "Tripped", tripped: 3, occupancy: "Occupied", severity: "Critical", lastUpdated: "1 min ago" }
  ],
  alerts: [
    { id: "AL-1001", room: "402", severity: "Critical", title: "Main Breaker Trip", time: "2 mins ago", summary: "Sudden load spike detected on Circuit A (AC Unit)." }
  ]
};
export default sampleData;
