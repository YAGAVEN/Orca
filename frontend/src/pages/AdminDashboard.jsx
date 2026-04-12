import { useNavigate } from 'react-router-dom'
import Card from '../components/Card'
import { adminPatients } from '../data/adminData'

const AdminDashboard = () => {
  const navigate = useNavigate()

  return (
    <div className="space-y-5">
      <Card title="Patient List" subtitle="Select a patient to open detailed case review">
        <div className="space-y-2">
          {adminPatients.map((patient) => (
            <button
              key={patient.id}
              onClick={() => navigate(`/admin/patient/${patient.id}`)}
              className="w-full rounded-xl border border-slate-100 bg-white p-3 text-left transition hover:border-cyan-300 hover:bg-cyan-50"
            >
              <p className="text-sm font-semibold text-slate-900">{patient.name}</p>
              <p className="text-xs text-slate-500">{patient.id}</p>
            </button>
          ))}
        </div>
      </Card>

      <Card title="Workflow" subtitle="Patient details are now reviewed on a dedicated page">
        <p className="text-sm text-slate-600">
          Click any patient from the list to open full medical, insurance, and claim history with
          claim approval controls.
        </p>
      </Card>
    </div>
  )
}

export default AdminDashboard
