# Example telemetry snapshots

## `fastapi_fastapi_weekly.csv`

| Field | Value |
|-------|--------|
| Repository | [fastapi/fastapi](https://github.com/fastapi/fastapi) (public) |
| Window | ISO weeks **2026-W26 – 2026-W51** (≈ late Jun – mid Dec 2026) |
| Collected | 2026-12-14 via GitHub REST `GET /repos/fastapi/fastapi/pulls` (paginated, `state=all`) |
| Purpose | Offline, reproducible classroom example for \(G\), \(V\), \(W\), \(R_{\mathrm{dev}}\) |

### Columns

| Column | Meaning |
|--------|---------|
| `week` | ISO week (`YYYY-Www`) |
| `opened` | PRs **created** that week ≈ generation \(G\) |
| `merged` | PRs **merged** that week ≈ validation throughput \(V\) |
| `open_backlog` | Running \(\sum(G-V)\) **within this window only** (starts at 0) — a proxy for open PRs awaiting review, **not** the true live open-PR count |
| `median_merge_hours` | Median hours from PR open → merge for PRs merged that week (capacity-strain / latency proxy) |
| `reopened` | Optional; blank in this snapshot |
| `adoption` | Optional AI adoption share \(A\); **unknown** for this public repo — left blank |

### Honest caveats

- **Merged ≠ review capacity.** Long-run merges cannot exceed opens; idle reviewers can still show \(V \le G\).
- **No causal AI claims.** This snapshot does not measure AI tool use. Do not attribute backlog growth to AI.
- **Truncated history.** Only recent PR pages were fetched; early-window backlog is relative to week 2026-W26, not absolute open count on GitHub.
- Use the committed CSV for offline demos; live `Fetch PR metrics` may differ as the repo evolves.
