import Sidebar from '../components/Sidebar'

const DashboardLayout = ({ role, navItems, header, children }) => {
  return (
    <div className="mx-auto max-w-7xl px-4 py-6 md:px-8 md:py-8">
      <div className="mb-6 rounded-2xl border border-cyan-100 bg-white/80 px-5 py-5 shadow-sm backdrop-blur-sm">
        <p className="text-xs uppercase tracking-[0.2em] text-cyan-700">ORCA Workflow System</p>
        <h1 className="mt-2 text-2xl font-semibold text-slate-900">{header}</h1>
      </div>

      <div className="grid gap-6 lg:grid-cols-[18rem_1fr]">
        <Sidebar role={role} navItems={navItems} />
        <main>{children}</main>
      </div>
    </div>
  )
}

export default DashboardLayout
