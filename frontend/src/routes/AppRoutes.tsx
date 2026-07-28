import { Navigate, Route, Routes } from 'react-router-dom';
import { PortalLayout } from '../layouts/PortalLayout';
import { AdministrationPage } from '../pages/AdministrationPage';
import { AssetsPage } from '../pages/AssetsPage';
import { DashboardPage } from '../pages/DashboardPage';
import { EngineeringPage } from '../pages/EngineeringPage';
import { ReportsPage } from '../pages/ReportsPage';
import { UtilitiesPage } from '../pages/UtilitiesPage';
import { SitePlanningPage } from '../pages/SitePlanningPage';

export function AppRoutes() {
  return (
    <Routes>
      <Route element={<PortalLayout />}>
        <Route index element={<DashboardPage />} />
        <Route path="engineering" element={<EngineeringPage />} />
        <Route path="utilities" element={<UtilitiesPage />} />
        <Route path="assets" element={<AssetsPage />} />
        <Route path="reports" element={<ReportsPage />} />
        <Route path="administration" element={<AdministrationPage />} />
        <Route path="site-planning" element={<SitePlanningPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
