import Card from './Card'

const AIPanel = ({ title = 'AI Panel', children, footer }) => {
  return (
    <Card
      title={title}
      subtitle="Model-assisted insights for faster workflows"
      className="border-cyan-100 bg-cyan-50/70"
    >
      <div className="space-y-3">{children}</div>
      {footer && <div className="mt-4 border-t border-cyan-100 pt-3">{footer}</div>}
    </Card>
  )
}

export default AIPanel
