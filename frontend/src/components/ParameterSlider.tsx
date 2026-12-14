import type { ParamSpec } from '../types/api'

interface Props {
  spec: ParamSpec
  value: number
  onChange: (key: string, value: number) => void
}

/** One labeled range input driven by the shared parameter registry. */
export function ParameterSlider({ spec, value, onChange }: Props) {
  const isFirst = spec.first_appearance !== false
  return (
    <label
      className={
        isFirst ? 'parameter-slider parameter-slider--first' : 'parameter-slider'
      }
    >
      <div className="parameter-slider__header">
        <span className="parameter-slider__label">
          {spec.label}{' '}
          <span className="parameter-slider__symbol">({spec.symbol})</span>
          {isFirst ? (
            <span className="parameter-slider__new">New</span>
          ) : null}
        </span>
        <span className="parameter-slider__value">
          {formatValue(value, spec.step)}
          {spec.unit ? ` ${spec.unit}` : ''}
        </span>
      </div>
      <input
        type="range"
        min={spec.min}
        max={spec.max}
        step={spec.step}
        value={value}
        aria-label={spec.label}
        onChange={(e) => onChange(spec.key, Number(e.target.value))}
      />
      <p className="parameter-slider__hint">
        {isFirst ? spec.description : `Reminder: ${spec.description}`}
      </p>
    </label>
  )
}

function formatValue(value: number, step: number): string {
  const decimals = String(step).includes('.')
    ? String(step).split('.')[1].length
    : 0
  return value.toFixed(Math.min(decimals, 4))
}
