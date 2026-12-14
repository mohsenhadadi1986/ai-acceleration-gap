import type { ReactNode } from "react";

type Props = {
  id: string;
  eyebrow: string;
  title: string;
  summary: string;
  controls: ReactNode;
  chart: ReactNode;
};

export function Section({ id, eyebrow, title, summary, controls, chart }: Props) {
  return (
    <section className="model-section" id={id}>
      <div className="section-copy">
        <p className="eyebrow">{eyebrow}</p>
        <h2>{title}</h2>
        <p className="summary">{summary}</p>
        <div className="controls">{controls}</div>
      </div>
      <div className="section-chart">{chart}</div>
    </section>
  );
}
