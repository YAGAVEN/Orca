import { useMemo, useState } from 'react'
import AIPanel from '../components/AIPanel'
import Badge from '../components/Badge'
import Card from '../components/Card'
import DoctorOverview from './DoctorOverview'
import { doctorAiSuggestions, doctorHistoryRecords } from '../data/doctorData'

const getRisk = (text) => {
  const value = text.toLowerCase()

  if (value.includes('critical') || value.includes('severe')) {
    return { label: '🔴 High Risk', tone: 'risk' }
  }

  if (value.includes('observe') || value.includes('monitor')) {
    return { label: '🟡 Medium Risk (Needs Lab Confirmation)', tone: 'warning' }
  }

  return { label: '🟢 Low Risk', tone: 'success' }
}

const DoctorDashboard = ({ patientId, activeView }) => {
  const [diagnosis, setDiagnosis] = useState('Mild chest discomfort, monitor vitals for 12 hours.')
  const [isRecording, setIsRecording] = useState(false)
  const [hasRecording, setHasRecording] = useState(false)
  const [uploadedFileName, setUploadedFileName] = useState('')

  const risk = useMemo(() => getRisk(diagnosis), [diagnosis])

  const filteredHistory = useMemo(() => {
    if (!patientId?.trim()) {
      return doctorHistoryRecords
    }

    return doctorHistoryRecords.filter((record) =>
      record.id.toLowerCase().includes(patientId.toLowerCase()),
    )
  }, [patientId])

  const inputPreview = useMemo(() => {
    const typed = diagnosis.trim()

    if (typed) {
      return typed
    }

    if (uploadedFileName) {
      return uploadedFileName
    }

    if (hasRecording) {
      return 'Recording captured'
    }

    return 'No input captured yet.'
  }, [diagnosis, uploadedFileName, hasRecording])

  const onFileSelect = (event) => {
    const selectedFile = event.target.files?.[0]
    setUploadedFileName(selectedFile?.name || '')
  }

  const startRecording = () => {
    setIsRecording(true)
  }

  const stopRecording = () => {
    if (isRecording) {
      setHasRecording(true)
    }
    setIsRecording(false)
  }

  return (
    <div className="space-y-5">
      <Card title="Patient Context" subtitle="Loaded from doctor landing screen">
        <div className="flex items-center gap-3">
          <p className="rounded-xl bg-slate-100 px-4 py-2 text-sm font-medium text-slate-700">
            Patient ID: {patientId}
          </p>
          <Badge tone="info">Live AI Sync</Badge>
        </div>
      </Card>

      {activeView === 'diagnosis' && (
        <Card>
          <div className="grid gap-5 xl:grid-cols-[1.1fr_0.9fr]">
            <div className="space-y-5">
              <Card title="Current Diagnosis" className="border-slate-100">
                <textarea
                  value={diagnosis}
                  onChange={(event) => setDiagnosis(event.target.value)}
                  className="h-40 w-full rounded-xl border border-slate-200 p-3 text-sm text-slate-800 outline-none transition focus:border-cyan-500"
                  placeholder="Write assessment notes"
                />

                <div className="mt-4 flex flex-wrap items-center gap-3">
                  <span className="text-sm text-slate-500">Denial Risk:</span>
                  <Badge tone={risk.tone}>{risk.label}</Badge>
                </div>
              </Card>

              <Card title="Speech Input" subtitle="Voice capture controls (UI simulation)">
                <div className="flex flex-wrap items-center gap-2">
                  <button
                    onClick={startRecording}
                    className="rounded-xl bg-cyan-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-cyan-700"
                  >
                    🎤 Start Recording
                  </button>
                  <button
                    onClick={stopRecording}
                    className="rounded-xl bg-slate-700 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-slate-800"
                  >
                    ⏹ Stop
                  </button>
                  {isRecording && <Badge tone="warning">Recording...</Badge>}
                </div>
              </Card>

              <Card title="File Upload" subtitle="Attach scan or notes">
                <input
                  type="file"
                  accept=".pdf,.png,.jpg,.jpeg"
                  onChange={onFileSelect}
                  className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700"
                />
                <p className="mt-3 text-sm text-slate-500">
                  {uploadedFileName ? `Uploaded: ${uploadedFileName}` : 'No file uploaded yet.'}
                </p>
              </Card>

              <Card title="Input Preview" subtitle="Latest captured input">
                <p className="rounded-xl bg-slate-50 p-3 text-sm text-slate-700">{inputPreview}</p>
              </Card>
            </div>

            <AIPanel title="AI Suggestions">
              {doctorAiSuggestions.map((suggestion) => (
                <p key={suggestion} className="rounded-xl bg-white p-3 text-sm text-slate-700">
                  {suggestion}
                </p>
              ))}
            </AIPanel>
          </div>
        </Card>
      )}

      {activeView === 'overview' && <DoctorOverview patientId={patientId} />}

      {activeView === 'records' && (
        <Card title="Patient Past Records" subtitle="Timeline view of previous conditions and tests">
          <div className="space-y-4">
            {filteredHistory.length === 0 ? (
              <p className="text-sm text-slate-500">No historical records for this patient ID.</p>
            ) : (
              filteredHistory.map((record) => (
                <div key={`${record.id}-${record.date}`} className="relative rounded-xl border border-slate-100 bg-white p-4 pl-6">
                  <span className="absolute left-2 top-6 h-2 w-2 rounded-full bg-cyan-500" aria-hidden="true" />
                  <div className="mb-2 flex flex-wrap items-center gap-2">
                    <Badge tone="info">{record.date}</Badge>
                    <Badge tone="neutral">{record.status}</Badge>
                  </div>
                  <p className="text-sm font-semibold text-slate-900">{record.condition}</p>
                  <p className="mt-1 text-sm text-slate-600">Test: {record.test}</p>
                  <p className="mt-1 text-sm text-slate-500">{record.summary}</p>
                </div>
              ))
            )}
          </div>
        </Card>
      )}
    </div>
  )
}

export default DoctorDashboard
