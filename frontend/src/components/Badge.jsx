const toneClasses = {
  success: 'bg-emerald-100 text-emerald-700 ring-emerald-600/20',
  warning: 'bg-amber-100 text-amber-700 ring-amber-600/20',
  risk: 'bg-rose-100 text-rose-700 ring-rose-600/20',
  info: 'bg-sky-100 text-sky-700 ring-sky-600/20',
  neutral: 'bg-slate-100 text-slate-700 ring-slate-600/20',
}

const Badge = ({ children, tone = 'neutral' }) => {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-medium ring-1 ring-inset ${toneClasses[tone] || toneClasses.neutral}`}
    >
      {children}
    </span>
  )
}

export default Badge
