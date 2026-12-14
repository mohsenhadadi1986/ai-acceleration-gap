import 'katex/dist/katex.min.css'
import { BlockMath } from 'react-katex'

interface Props {
  latex: string
  caption?: string
}

/** Render a display equation with KaTeX. */
export function EquationBlock({ latex, caption }: Props) {
  return (
    <figure className="equation-block">
      <BlockMath math={latex} />
      {caption ? <figcaption>{caption}</figcaption> : null}
    </figure>
  )
}
