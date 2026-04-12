import { useNavigate } from 'react-router-dom'
import Card from '../components/Card'

const LoginPage = () => {
  const navigate = useNavigate()

  return (
    <div className="mx-auto flex min-h-screen max-w-5xl items-center px-4 py-10 md:px-8">
      <div className="grid w-full gap-8 lg:grid-cols-[1.1fr_0.9fr]">
        <div className="rounded-3xl border border-cyan-100 bg-white/80 p-8 shadow-sm backdrop-blur-sm md:p-10">
          <p className="text-xs uppercase tracking-[0.2em] text-cyan-700">ORCA</p>
          <h1 className="mt-3 text-4xl font-semibold leading-tight text-slate-900 md:text-5xl">
            AI Healthcare Workflow System
          </h1>
          <p className="mt-4 max-w-lg text-slate-600">
            Launch role-based workflows instantly for doctor review, lab operations,
            and administrative decisions.
          </p>
        </div>

        <Card
          title="Role Access"
          subtitle="Demo login without authentication"
          className="rounded-3xl p-7 md:p-8"
        >
          <div className="space-y-3">
            <button
              onClick={() => navigate('/doctor')}
              className="w-full rounded-xl bg-emerald-600 px-4 py-3 text-sm font-medium text-white transition hover:bg-emerald-700"
            >
              Login as Doctor
            </button>
            <button
              onClick={() => navigate('/lab')}
              className="w-full rounded-xl bg-amber-500 px-4 py-3 text-sm font-medium text-white transition hover:bg-amber-600"
            >
              Login as Lab
            </button>
            <button
              onClick={() => navigate('/admin')}
              className="w-full rounded-xl bg-rose-600 px-4 py-3 text-sm font-medium text-white transition hover:bg-rose-700"
            >
              Login as Admin
            </button>
          </div>
        </Card>
      </div>
    </div>
  )
}

export default LoginPage
