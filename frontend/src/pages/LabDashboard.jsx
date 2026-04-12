import { useMemo, useRef, useState } from 'react'
import Badge from '../components/Badge'
import Card from '../components/Card'
import PatientLabDetails from '../components/PatientLabDetails'
import { labPatients } from '../data/labData'

const priorityTone = {
  High: 'risk',
  Medium: 'warning',
  Low: 'success',
}

const LabDashboard = () => {
  const [selectedPatientId, setSelectedPatientId] = useState('')
  const [uploadedByPatient, setUploadedByPatient] = useState({})
  const detailRef = useRef(null)

  const selectedPatient = useMemo(
    () => labPatients.find((patient) => patient.id === selectedPatientId) || null,
    [selectedPatientId],
  )

  const focusDetails = () => {
    if (detailRef.current) {
      detailRef.current.scrollIntoView({ behavior: 'smooth', block: 'start' })
      detailRef.current.focus()
    }
  }

  const selectPatient = (patientId) => {
    setSelectedPatientId(patientId)
  }

  const handleUploadClick = (patientId) => {
    setSelectedPatientId(patientId)
    requestAnimationFrame(() => {
      focusDetails()
    })
  }

  const handlePatientFileChange = (event) => {
    const selectedFile = event.target.files?.[0]

    if (!selectedFile || !selectedPatientId) {
      return
    }

    setUploadedByPatient((current) => ({
      ...current,
      [selectedPatientId]: selectedFile.name,
    }))
  }

  return (
    <div className="space-y-5">
      <Card title="Patient Queue" subtitle="Current sample processing pipeline">
        <div className="space-y-3">
          {labPatients.map((patient) => (
            <button
              key={patient.id}
              onClick={() => selectPatient(patient.id)}
              className={`w-full text-left flex flex-col justify-between gap-3 rounded-xl border p-4 transition md:flex-row md:items-center ${
                selectedPatientId === patient.id
                  ? 'border-cyan-300 bg-cyan-50/70'
                  : 'border-slate-100 bg-white hover:border-slate-200'
              }`}
            >
              <div>
                <p className="text-sm font-semibold text-slate-900">{patient.name}</p>
                <p className="text-sm text-slate-500">{patient.id}</p>
              </div>

              <div className="flex flex-wrap items-center gap-3">
                <span className="text-sm text-slate-600">{patient.test}</span>
                <Badge tone={priorityTone[patient.priority]}>{patient.priority}</Badge>
                <button
                  type="button"
                  onClick={(event) => {
                    event.stopPropagation()
                    handleUploadClick(patient.id)
                  }}
                  className="rounded-lg bg-cyan-600 px-3 py-2 text-xs font-medium text-white transition hover:bg-cyan-700"
                >
                  Upload Report
                </button>
              </div>
            </button>
          ))}
        </div>
      </Card>

      <div>
        <section ref={detailRef} tabIndex={-1} className="outline-none">
          <PatientLabDetails
            patient={selectedPatient}
            uploadedFileName={selectedPatient ? uploadedByPatient[selectedPatient.id] || '' : ''}
            onFileChange={handlePatientFileChange}
          />
        </section>
      </div>
    </div>
  )
}

export default LabDashboard
