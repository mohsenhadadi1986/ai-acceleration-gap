const API_BASE = import.meta.env.VITE_API_BASE ?? "";

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(detail || res.statusText);
  }
  return res.json() as Promise<T>;
}

export type AccelerationResponse = {
  t: number[];
  T: number[];
  C: number[];
  R: number[];
  t_c: number;
};

export type AdoptionResponse = {
  t: number[];
  A: number[];
  A_star: number;
};

export type StressResponse = {
  t: number[];
  B: number[];
  B_star: number;
};

export type GrowthResponse = {
  t: number[];
  exponential: number[];
  super_exponential: number[];
  logistic: number[];
  t_star: number;
};

export type DevResponse = {
  t: number[];
  G: number[];
  V: number[];
  backlog: number[];
  R_dev: number[];
};

export type NonlinearResponse = {
  bifurcation: {
    R: number[];
    B_stable_low: (number | null)[];
    B_stable_high: (number | null)[];
    B_unstable: (number | null)[];
    r_fold_low: number | null;
    r_fold_high: number | null;
  };
  slowing: {
    R: number[];
    recovery_time: (number | null)[];
    r_fold: number | null;
  };
  trajectory: { t: number[]; B: number[] };
};

export type EntropyResponse = { H: number };

export const api = {
  acceleration: (body: Record<string, number>) =>
    post<AccelerationResponse>("/api/acceleration", body),
  adoption: (body: Record<string, number>) =>
    post<AdoptionResponse>("/api/adoption", body),
  stress: (body: Record<string, number>) =>
    post<StressResponse>("/api/stress", body),
  growth: (body: Record<string, number>) =>
    post<GrowthResponse>("/api/growth", body),
  devBottleneck: (body: Record<string, number>) =>
    post<DevResponse>("/api/dev-bottleneck", body),
  nonlinearStress: (body: Record<string, number>) =>
    post<NonlinearResponse>("/api/nonlinear-stress", body),
  entropy: (probabilities: number[]) =>
    post<EntropyResponse>("/api/entropy", { probabilities }),
};
