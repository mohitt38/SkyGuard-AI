import { Navigate, Route, Routes } from "react-router-dom";

import { Layout } from "./components/Layout";
import { AboutPage } from "./pages/About";
import { AnomalyExplorerPage } from "./pages/AnomalyExplorer";
import { EvaluationPage } from "./pages/Evaluation";
import { LiveMonitorPage } from "./pages/LiveMonitor";
import { OverviewPage } from "./pages/Overview";
import { SensorHealthPage } from "./pages/SensorHealth";

export function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<OverviewPage />} />
        <Route path="overview" element={<Navigate to="/" replace />} />
        <Route path="live" element={<LiveMonitorPage />} />
        <Route path="anomalies" element={<AnomalyExplorerPage />} />
        <Route path="sensor-health" element={<SensorHealthPage />} />
        <Route path="health" element={<SensorHealthPage />} />
        <Route path="about" element={<AboutPage />} />
        <Route path="evaluation" element={<EvaluationPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
