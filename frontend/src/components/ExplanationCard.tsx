import type { ReactNode } from 'react'

interface Props {
  title?: string
  children: ReactNode
  tone?: 'default' | 'notice' | 'disclaimer'
}

/** Short plain-language teaching callout. */
export function ExplanationCard({
  title = 'Intuition',
  children,
  tone = 'default',
}: Props) {
  return (
    <aside className={`explanation-card tone-${tone}`}>
      <h3>{title}</h3>
      <div className="explanation-body">{children}</div>
    </aside>
  )
}
