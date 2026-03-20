# Netsanet Consensus Simulation

Benchmark simulation comparing the Kidan Directed Topological Consensus Model against PBFT (Practical Byzantine Fault Tolerance) baseline.

## Results

| Nodes | PBFT Messages | Kidan Messages | Reduction | PBFT Latency | Kidan Latency | Advantage |
|-------|--------------|----------------|-----------|-------------|---------------|-----------|
| 10 | 270 | 88 | 3.1x | 118.5µs | 85.0µs | 1.4x |
| 100 | 29,700 | 824 | 36x | 376.7µs | 99.4µs | 3.8x |
| 1,000 | 2,997,000 | 8,032 | 373x | 5.56ms | 131.2µs | 42x |
| 5,000 | 74,985,000 | 40,048 | 1,873x | 72.96ms | 162.8µs | 448x |
| 50,000 | 4,999,950,000 | 400,056 | 12,498x | 4.679s | 163.8µs | 28,562x |

## Run
```
python3 consensus_sim.py
```

**Requirements:** Python 3.8+ standard library only. Zero external dependencies.

**Parameters:**
- Topological dimension k = 8
- Byzantine threshold: f < n/3
- Base hop latency: 10–50µs ± 15% jitter
- PBFT model: 3 sequential phases + O(n²) queueing backpressure
- Kidan model: O(k) gossip + local verification + O(log_k(n)) propagation

## Architecture

Full technical architecture: [haylsystems.com](https://haylsystems.com)
Research overview: [research.haylsystems.com](https://research.haylsystems.com)

---

Copyright © 2026 Hayl Systems. All rights reserved. This simulation is provided strictly for technical due diligence and academic review.
