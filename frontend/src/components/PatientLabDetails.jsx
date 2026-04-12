import Badge from './Badge'
import Card from './Card'

const statusTone = {
  Pending: 'warning',
  Completed: 'success',
}

const PatientLabDetails = ({ patient, uploadedFileName, onFileChange }) => {
  if (!patient) {
    return (
      <Card title="Patient Detail View" subtitle="Select a patient to inspect required tests and upload report">
        <p className="text-sm text-slate-500">Choose a patient from the queue to start the lab workflow.</p>
      </Card>
    )
  }

  return (
    <Card title="Patient Detail View" subtitle="Patient-specific tests and report upload">
      <div className="space-y-5">
        <div className="rounded-xl border border-slate-100 bg-white p-4">
          <p className="text-sm font-semibold text-slate-900">{patient.name}</p>
          <p className="text-sm text-slate-500">{patient.id}</p>
        </div>

        <div className="rounded-xl border border-slate-100 bg-white p-4">
          <p className="mb-2 text-sm font-medium text-slate-900">Required Tests</p>
          <ul className="space-y-2">
            {patient.tests.map((test) => (
              <li key={test} className="rounded-lg bg-slate-50 px-3 py-2 text-sm text-slate-700">
                {test}
              </li>
            ))}
          </ul>
        </div>

        <div className="flex items-center gap-3 rounded-xl border border-slate-100 bg-white p-4">
          <span className="text-sm text-slate-600">Test Status:</span>
          <Badge tone={statusTone[patient.status] || 'neutral'}>{patient.status}</Badge>
        </div>

        <div className="rounded-xl border border-slate-100 bg-white p-4">
          <p className="mb-3 text-sm font-medium text-slate-900">Upload Report</p>
          <label className="inline-flex cursor-pointer items-center rounded-xl bg-cyan-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-cyan-700">
            Choose File
            <input
              type="file"
              accept=".pdf,.png,.jpg,.jpeg"
              onChange={onFileChange}
              className="hidden"
            />
          </label>
          <p className="mt-3 text-sm text-slate-500">
            {uploadedFileName ? `Uploaded: ${uploadedFileName}` : 'No file uploaded for this patient.'}
          </p>
        </div>
      </div>
    </Card>
  )
}

export default PatientLabDetails
