import type { SymbolSpec } from '../types/api'

interface Props {
  symbols?: SymbolSpec[]
  title?: string
  /** When true, only render symbols marked first_appearance. */
  firstOnly?: boolean
}

/**
 * Plain-language definitions shown when the audience meets symbols.
 * First appearances are emphasized; later lessons still list reminders
 * so every equation stays readable.
 */
export function SymbolGlossary({
  symbols,
  title = 'Symbols in this lesson',
  firstOnly = false,
}: Props) {
  const items = (symbols || []).filter((s) =>
    firstOnly ? s.first_appearance !== false : true,
  )
  if (!items.length) return null

  const hasFirst = items.some((s) => s.first_appearance !== false)
  const heading =
    title === 'Symbols in this lesson' && hasFirst
      ? 'Meet these symbols'
      : title

  return (
    <aside className="symbol-glossary" aria-label={heading}>
      <h3>{heading}</h3>
      <dl>
        {items.map((s) => {
          const isFirst = s.first_appearance !== false
          return (
            <div
              key={s.symbol}
              className={
                isFirst
                  ? 'symbol-glossary__row symbol-glossary__row--first'
                  : 'symbol-glossary__row symbol-glossary__row--reminder'
              }
            >
              <dt>
                <span className="symbol-glossary__sym">{s.symbol}</span>
                {s.name ? (
                  <span className="symbol-glossary__name">{s.name}</span>
                ) : null}
                {isFirst ? (
                  <span className="symbol-glossary__badge">New</span>
                ) : (
                  <span className="symbol-glossary__badge symbol-glossary__badge--rem">
                    Reminder
                  </span>
                )}
              </dt>
              <dd>{s.plain}</dd>
            </div>
          )
        })}
      </dl>
    </aside>
  )
}
