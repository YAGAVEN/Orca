import { useParams } from 'react-router-dom'
import DashboardLayout from '../layouts/DashboardLayout'
import DoctorDashboard from './DoctorDashboard'

const allowedViews = ['diagnosis', 'overview', 'records']

const DoctorWorkspace = () => {
  const { patientId = '', view } = useParams()
  const activeView = allowedViews.includes(view) ? view : 'diagnosis'

  const navItems = [
    {
      label: 'Patient Diagnosis',
      path: `/doctor/${patientId}/diagnosis`,
    },
    {
      label: 'Doctor Overview',
      path: `/doctor/${patientId}/overview`,
    },
    {
      label: 'Patient Past Records',
      path: `/doctor/${patientId}/records`,
    },
  ]

  return (
    <DashboardLayout
      role="Doctor"
      navItems={navItems}
      header={`Doctor Dashboard • Patient ${patientId}`}
    >
      <DoctorDashboard patientId={patientId} activeView={activeView} />
    </DashboardLayout>
  )
}

export default DoctorWorkspace
