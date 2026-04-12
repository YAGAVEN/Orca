import Card from '../components/Card'

const DoctorOverview = ({ patientId }) => {
  return (
    <div className="space-y-5">
      <Card title="Diagnosis Summary" subtitle={`Patient ${patientId}`} className="border-slate-100">
        <p className="text-sm leading-6 text-slate-700">
          Preliminary review indicates stable vitals with mild respiratory stress and no immediate
          escalation trigger. Continue observation and close follow-up.
        </p>
      </Card>

      <Card title="Suggested Prescription" className="border-slate-100">
        <p className="text-sm leading-6 text-slate-700">
          Start low-dose anti-inflammatory regimen, maintain hydration protocol, and schedule a
          repeat panel in 24 hours.
        </p>
      </Card>

      <Card title="Clinical Notes" className="border-slate-100">
        <p className="text-sm leading-6 text-slate-700">
          Patient demonstrates positive response to current treatment. Recommend interdisciplinary
          review if lab variance remains above threshold in next cycle.
        </p>

        <div className="mt-5 grid gap-2 md:grid-cols-3">
          <button className="rounded-xl bg-emerald-600 px-4 py-3 text-sm font-medium text-white transition hover:bg-emerald-700">
            Approve Documentation
          </button>
          <button className="rounded-xl bg-slate-700 px-4 py-3 text-sm font-medium text-white transition hover:bg-slate-800">
            Edit
          </button>
          <button className="rounded-xl bg-cyan-600 px-4 py-3 text-sm font-medium text-white transition hover:bg-cyan-700">
            Submit
          </button>
        </div>
      </Card>
    </div>
  )
}

export default DoctorOverview
