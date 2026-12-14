import type { ParamSpec, ParamValues } from '../types/api'
import { ParameterSlider } from './ParameterSlider'

interface Props {
  parameters: ParamSpec[]
  values: ParamValues
  onChange: (key: string, value: number) => void
}

/** Generic panel: builds sliders from registry parameter specs. */
export function ParameterPanel({ parameters, values, onChange }: Props) {
  return (
    <div className="parameter-panel">
      <h3>Explore parameters</h3>
      {parameters.map((spec) => (
        <ParameterSlider
          key={spec.key}
          spec={spec}
          value={values[spec.key] ?? spec.default}
          onChange={onChange}
        />
      ))}
    </div>
  )
}
