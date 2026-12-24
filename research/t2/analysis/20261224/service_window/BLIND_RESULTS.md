# Clock-blind service opportunity and vacancy theorem — executed 2026-12-24

Plan df3efdd; 768 fresh-seed runs, 300 subset checks plus witness/replay controls pass. Source 9390dc9. B = no predicted downstream exits; S = known schedule. 24 cells, 8 matched seeds. AI-assisted research record, not student direct work.

| difference | residence lower/equal/higher | mean vehicle-seconds |
|---|---:|---:|
| B−L | 0/24/0 | 0 |
| B−E | 16/6/2 | −4732.04 |
| B−S | 4/12/8 | +2703.96 |
| S−L | 8/12/4 | −2703.96 |

B and L are identical in all nine reported metrics for **192/192 paired runs**, not just cell means. S−L at offsets 0,6,12: 0, +790.11, −8901.98. Upstream-only B−S +2609.92 mean. S−L mean blocked seconds +17.80; mean exits +3.48. Exact observed calendar helps on average here but can hurt; no significance/field conclusions. Prior exploratory offsets selected after results.

## Derived identity (own model, not a novelty claim)

Let x_i in {0,1}, i=0,...,C−1 be occupancy at a decision **after** the current tick. No subsequent admissions or exits until first candidate admission; parallel unit cell movement as in ReceivingCells. Let d=min{i:x_i=0}, infinity if full. For an available queued destination and a headway-eligible instant within the H integer ticks t,...,t+H−1, a service opportunity exists iff d < H. Proof: if d>0, cells 0,...,d−1 are occupied and d vacant. The vehicle at d−1 moves into d on the next parallel tick, and no vehicle earlier than d−1 moves (its downstream cell was occupied in the snapshot). Hence the first vacancy moves to d−1; repeat inductively. At d=0 it remains vacant until admission. Full remains full. The earliest eligibility can be any tick within the window because vacancy persists after reaching 0.

Corollary: H=1 equals immediate-entry predicate E (when eligible now). H>=C equals nonfull predicate L, subject to nonempty queue and at least one headway-eligible tick. For FIFO apply to front destination; for bypass take existential over first C_u queued destinations. This explains why 15-tick geometry forecast equals L on 5-cell links (and any tested longer link with a vacancy in its first 15 cells). Not a universal equivalence for 20-cell links: occupy cells 0–14, leave cell 15 vacant, then L true, B false at H=15, true at H=16. If downstream exits are permitted, the first vacancy may instead be created by exit; if additional entries, competing inflows, turning, different update order or motion, theorem need not apply. This is a first-admission opportunity theorem, not a throughput or delay optimum.

8192 exhaustive finite cases (length 1–8, all occupancies, horizon 1–C+1, earliest 0 or H−1) plus long-link counterexample passed; run vacancy.py. This exact simple criterion could remove unnecessary forecast cost under stated assumptions; do not extrapolate to real geometry.

Data hashes: blind_runs.csv bed9cf72e5bcf0fa6e33f326f35aebf20703f6fd36619cbd5e30355a6ceb754a; blind_contrasts.csv ea1e0ed6e18b624ee7b255a2076bef2cded4c793977c2533b3bb229cd813f413. Next: prospective longer-link regime where H<C; separate phase offset from empty-start transient; stronger comparator using expected service amount, not only existence.
