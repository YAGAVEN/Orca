import { useMemo } from 'react'
import { Navigate, useNavigate, useParams } from 'react-router-dom'
import Badge from '../components/Badge'
import Card from '../components/Card'
import { adminPatients } from '../data/adminData'

const statusTone = {
  'Review Required': 'warning',
  'Pending Fix': 'risk',
  Ready: 'success',
}

const labTone = {
  Completed: 'success',
  'Pending Confirmation': 'warning',
}

const stageTone = {
  Doctor: 'info',
  Lab: 'warning',
  Admin: 'success',
}

const probabilityTone = (probability) => {
  if (probability >= 75) {
    return 'success'
  }

  if (probability >= 50) {
    return 'warning'
  }

  return 'risk'
}

const StageBadge = ({ label, isActive }) => {
  return <Badge tone={isActive ? stageTone[label] : 'neutral'}>{label}</Badge>
}

const AdminPatientDetails = () => {
  const { patientId = '' } = useParams()
  const navigate = useNavigate()

  const patient = useMemo(
    () => adminPatients.find((item) => item.id.toLowerCase() === patientId.toLowerCase()),
    [patientId],
  )

  if (!patient) {
    return <Navigate to="/admin" replace />
  }

  const claimCount = patient.claims.length

  return (
    <div className="space-y-5">
      <Card
        title={patient.name}
        subtitle={patient.id}
        action={<Badge tone={statusTone[patient.status] || 'neutral'}>{patient.status}</Badge>}
      >
        <button
          onClick={() => navigate('/admin')}
          className="rounded-lg bg-slate-100 px-3 py-2 text-xs font-medium text-slate-700 transition hover:bg-slate-200"
        >
          Back to Patient List
        </button>
      </Card>

      <Card title="Current Status" subtitle="Diagnosis, labs, and workflow stage">
        <div className="space-y-3">
          <div className="rounded-xl bg-slate-50 p-3">
            <p className="text-xs uppercase tracking-wide text-slate-500">Diagnosis Summary</p>
            <p className="mt-1 text-sm text-slate-700">{patient.diagnosisSummary}</p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <p className="text-sm text-slate-600">Lab Completion:</p>
            <Badge tone={labTone[patient.labCompletionStatus] || 'neutral'}>
              {patient.labCompletionStatus}
            </Badge>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <p className="text-sm text-slate-600">Workflow Stage:</p>
            <StageBadge label="Doctor" isActive={patient.workflowStage === 'Doctor'} />
            <span className="text-slate-400">→</span>
            <StageBadge label="Lab" isActive={patient.workflowStage === 'Lab'} />
            <span className="text-slate-400">→</span>
            <StageBadge label="Admin" isActive={patient.workflowStage === 'Admin'} />
          </div>
        </div>
      </Card>

      <div className="grid gap-5 xl:grid-cols-2">
        <Card title="Patient Past Details" subtitle="Diagnoses, lab reports, and medications">
          <div className="space-y-4">
            <div>
              <p className="mb-2 text-sm font-medium text-slate-900">Previous Diagnoses</p>
              <ul className="space-y-2">
                {patient.previousDiagnoses.map((item) => (
                  <li key={item} className="rounded-lg bg-slate-50 px-3 py-2 text-sm text-slate-700">
                    {item}
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <p className="mb-2 text-sm font-medium text-slate-900">Past Lab Reports</p>
              <ul className="space-y-2">
                {patient.pastLabReports.map((item) => (
                  <li key={item} className="rounded-lg bg-slate-50 px-3 py-2 text-sm text-slate-700">
                    {item}
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <p className="mb-2 text-sm font-medium text-slate-900">Medications</p>
              <ul className="space-y-2">
                {patient.medications.map((item) => (
                  <li key={item} className="rounded-lg bg-slate-50 px-3 py-2 text-sm text-slate-700">
                    {item}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </Card>

        <div className="space-y-5">
          <Card title="Insurance Details" subtitle="Coverage and policy identity">
            <div className="space-y-3 text-sm text-slate-700">
              <p>
                <span className="font-medium text-slate-900">Company:</span> {patient.insurance.company}
              </p>
              <p>
                <span className="font-medium text-slate-900">Policy Type:</span> {patient.insurance.type}
              </p>
              <p>
                <span className="font-medium text-slate-900">Policy ID:</span> {patient.insurance.policyId}
              </p>
            </div>
          </Card>

          <Card title="Claim History" subtitle={`${claimCount} insurance claim${claimCount === 1 ? '' : 's'}`}>
            <ul className="space-y-2">
              {patient.claims.map((claim) => (
                <li
                  key={`${claim.year}-${claim.reason}`}
                  className="rounded-lg bg-slate-50 px-3 py-2 text-sm text-slate-700"
                >
                  {claim.year} - {claim.reason}
                </li>
              ))}
            </ul>
          </Card>
        </div>
      </div>

      <Card
        title="Claim Approval Panel"
        subtitle="AI-assisted insights to support claim approval decision"
        action={<Badge tone="warning">Final Decision Required</Badge>}
        className="border-cyan-100 bg-cyan-50/70"
      >
        <div className="flex items-center justify-between rounded-xl bg-white p-3">
          <p className="text-sm text-slate-600">AI Confidence Score</p>
          <Badge tone={probabilityTone(patient.probability)}>{patient.probability}%</Badge>
        </div>

        <div className="rounded-xl bg-white p-3">
          <p className="mb-2 text-sm font-medium text-slate-900">AI Observations</p>
          <ul className="space-y-2 text-sm text-slate-700">
            {patient.reasons.map((reason) => (
              <li key={reason} className="rounded-lg bg-slate-50 px-3 py-2">
                {reason}
              </li>
            ))}
          </ul>
        </div>

        <p className="text-sm text-slate-600">
          Admin must review AI insights before submitting claim to insurance provider.
        </p>

        <div className="grid gap-2 md:grid-cols-3">
          <button className="rounded-xl bg-emerald-600 px-4 py-3 text-sm font-medium text-white transition hover:bg-emerald-700">
            Approve &amp; Send Claim
          </button>
          <button className="rounded-xl bg-rose-600 px-4 py-3 text-sm font-medium text-white transition hover:bg-rose-700">
            Reject Claim
          </button>
          <button className="rounded-xl bg-amber-500 px-4 py-3 text-sm font-medium text-white transition hover:bg-amber-600">
            Request Additional Documents
          </button>
        </div>
      </Card>
    </div>
  )
}

export default AdminPatientDetails
