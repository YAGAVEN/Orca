import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import DashboardLayout from '../layouts/DashboardLayout'
import { navByRole } from '../data/navData'
import AdminDashboard from '../pages/AdminDashboard'
import AdminPatientDetails from '../pages/AdminPatientDetails'
import DoctorLanding from '../pages/DoctorLanding'
import DoctorWorkspace from '../pages/DoctorWorkspace'
import LabDashboard from '../pages/LabDashboard'
import LoginPage from '../pages/LoginPage'

const AppRouter = () => {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/login" replace />} />
        <Route path="/login" element={<LoginPage />} />

        <Route path="/doctor" element={<DoctorLanding />} />
        <Route path="/doctor/:patientId" element={<DoctorWorkspace />} />
        <Route path="/doctor/:patientId/:view" element={<DoctorWorkspace />} />

        <Route
          path="/lab"
          element={
            <DashboardLayout role="Lab" navItems={navByRole.lab} header="Lab Dashboard">
              <LabDashboard />
            </DashboardLayout>
          }
        />

        <Route
          path="/admin"
          element={
            <DashboardLayout role="Admin" navItems={navByRole.admin} header="Admin Dashboard">
              <AdminDashboard />
            </DashboardLayout>
          }
        />

        <Route
          path="/admin/patient/:patientId"
          element={
            <DashboardLayout role="Admin" navItems={navByRole.admin} header="Patient Case Review">
              <AdminPatientDetails />
            </DashboardLayout>
          }
        />

        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  )
}

export default AppRouter
