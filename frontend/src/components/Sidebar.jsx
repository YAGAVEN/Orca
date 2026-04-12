import { NavLink, useNavigate } from 'react-router-dom'

const Sidebar = ({ role, navItems }) => {
  const navigate = useNavigate()

  return (
    <aside className="w-full shrink-0 rounded-2xl border border-slate-200/80 bg-white/85 p-4 shadow-sm backdrop-blur-sm lg:w-72">
      <button
        onClick={() => navigate('/login')}
        className="mb-8 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-left transition hover:border-cyan-200 hover:bg-cyan-50"
      >
        <p className="text-xs uppercase tracking-[0.18em] text-cyan-700">ORCA</p>
        <p className="mt-1 text-lg font-semibold text-slate-900">{role} Portal</p>
      </button>

      <nav className="space-y-2">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `block rounded-xl px-4 py-3 text-sm font-medium transition ${
                isActive
                  ? 'bg-cyan-600 text-white shadow-sm'
                  : 'text-slate-700 hover:bg-slate-100 hover:text-slate-900'
              }`
            }
          >
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="mt-8 rounded-xl bg-slate-900 p-4 text-sm text-slate-200">
        <p className="font-medium text-white">Shift Snapshot</p>
        <p className="mt-2 text-slate-300">AI triage active, workflows synced, queue stable.</p>
      </div>
    </aside>
  )
}

export default Sidebar
