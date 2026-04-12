import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Card from '../components/Card'

const DoctorLanding = () => {
  const [patientId, setPatientId] = useState('')
  const [touched, setTouched] = useState(false)
  const navigate = useNavigate()

  const handleLoadPatient = () => {
    const normalizedId = patientId.trim()
    setTouched(true)

    if (!normalizedId) {
      return
    }

    navigate(`/doctor/${encodeURIComponent(normalizedId)}`)
  }

  return (
    <div className="mx-auto flex min-h-screen max-w-3xl items-center px-4 py-10 md:px-8">
      <Card
        title="Doctor Workspace"
        subtitle="Load a patient profile to start diagnosis workflow"
        className="w-full rounded-3xl p-8 md:p-10"
      >
        <div className="space-y-4">
          <label htmlFor="patient-id" className="text-sm font-medium text-slate-700">
            Patient ID
          </label>
          <input
            id="patient-id"
            value={patientId}
            onChange={(event) => setPatientId(event.target.value)}
            className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-cyan-500"
            placeholder="Enter Patient ID (e.g., P-1002)"
          />

          <button
            onClick={handleLoadPatient}
            className="w-full rounded-xl bg-cyan-600 px-4 py-3 text-sm font-medium text-white transition hover:bg-cyan-700"
          >
            Load Patient
          </button>

          {touched && !patientId.trim() && (
            <p className="text-sm text-rose-600">Patient ID is required to continue.</p>
          )}
        </div>
      </Card>
    </div>
  )
}

export default DoctorLanding
