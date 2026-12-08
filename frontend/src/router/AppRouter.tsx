import { Navigate, Route, Routes } from 'react-router-dom';
import { MainLayout } from '../components/layout/MainLayout';
import { ModelAuditPage } from '../pages/ModelAuditPage';
import { PolicySimulatorPage } from '../pages/PolicySimulatorPage';
import { ReservationsPage } from '../pages/ReservationsPage';

export const AppRouter = () => {
  return (
    <MainLayout>
      <Routes>
        <Route path="/" element={<Navigate to="/reservations" replace />} />
        <Route path="/reservations" element={<ReservationsPage />} />
        <Route path="/policy-simulator" element={<PolicySimulatorPage />} />
        <Route path="/model-audit" element={<ModelAuditPage />} />
        <Route path="*" element={<Navigate to="/reservations" replace />} />
      </Routes>
    </MainLayout>
  );
};
