# Figure 6 legend

**Figure 6 — Feasibility of the developmental project.**
Seven panels assess whether the proposed expansion-microscopy campaign is technically
achievable and can be completed within a realistic timeline. The operating point
throughout is **16× single-round expansion**, with optical parameters following
LICONN (NA 1.15, λ 520 nm, Rayleigh criterion: ~276 nm pre-expansion) and a
6.5 µm camera pixel (physical). LICONN achieves ~20 nm effective lateral resolution
at 16× by dividing their pre-expansion Rayleigh optical limit (~276 nm) by the
expansion factor; the practical ceiling at ~16× is set by hydrogel mechanical
stability and fluorophore signal dilution, not by an optical diffraction floor.
Panels A–D concern *what can be seen* (resolution); panels E–G concern *whether it
can be done* (throughput and time).
The project comprises **24 samples** (6 animals × 4 developmental timepoints: 25,
50, 70, and 90 days post-hatching [dph]). Imaging uses two complementary
acquisition modes: a **multiplexed panel** mode (20× objective, four-channel
spectral imaging of synaptic markers) and a **morphology** mode (40× objective,
pan-protein label for ultrastructural reconstruction).

**Colour conventions**

| Colour | Meaning |
|---|---|
| Blue (#2c6fbb) | Multiplexed panel / 20× objective |
| Orange (#e08214) | Morphology / 40× objective; also the protocol bottleneck stage |
| Green (#1b7837) | Resolution curves and resolvable structures |
| Red (#c0392b) | LICONN distortion floor |
| Purple (#6a3d9a) | Imaging cost / project timeline |

**Resolvability criterion (panels B and C).** A structure of true (pre-expansion)
size *d* is classified as:
- **Resolved** (green, R): *d* ≥ 3 × achievable resolution — the structure's shape
  can be reconstructed.
- **Marginal** (yellow, M): *d* ≥ 1 × achievable resolution — the structure can be
  detected but not fully shaped.
- **Unresolved** (red): *d* < achievable resolution.

Achievable resolution = max(λ / (2 NA × *N*), 20 nm), where *N* is the expansion
factor.

---

**Panel A — Resolution vs expansion factor.**
The solid green curve shows the diffraction-limited lateral resolution as a function
of expansion factor, computed from LICONN's optical parameters: Rayleigh criterion
0.61 λ / NA, with NA 1.15 and λ 520 nm, giving ~276 nm pre-expansion. Dividing by
the expansion factor yields a monotonically declining curve with no hard floor —
resolution keeps improving with expansion until practical constraints intervene.
The filled circle marks 16× expansion → ~17 nm (Rayleigh / 16), which LICONN rounds
to ~20 nm in the paper. The grey shaded band from 16× to 24× indicates the
**practical ceiling**: above ~16× the hydrogel becomes mechanically unstable and the
fluorophore signal is diluted to the point where image quality degrades. This ceiling
is a physical and signal-to-noise limitation, not an optical diffraction floor.

**Panel B — Structure × expansion resolvability heatmap.**
Rows are the seven representative retino-accessory (RA) circuit structures targeted
by the project (true pre-expansion sizes in parentheses): synaptic cleft (20 nm),
Cx36 punctum (30 nm), AMPAR / PSD (80 nm), spine neck (120 nm), spine head
(400 nm), thin axon shaft (500 nm), axon bouton (800 nm). Columns are expansion
factors from 4× to 24× in steps of 2×. Each cell is coloured and labelled by
resolvability code (R / M / ·) at that expansion. The black rectangle highlights
the 16× operating column.

**Panel C — Minimum magnification to resolve each structure (at 16×).**
Horizontal bars show the minimum total objective magnification required to satisfy
the Nyquist criterion for each structure at 16× expansion; bars are coloured by
the same green / yellow / red scheme as panel B. Dotted vertical lines mark
standard objective magnifications (10×, 20×, 40×, 60×). Structures whose minimum
magnification exceeds what a conventional lens can deliver are labelled "(capped)".

**Panel D — Feasibility frontier.**
Dual-axis plot against expansion factor (4× – 24×). Left y-axis (green): achievable
resolution, identical to panel A. Right y-axis (purple, log scale): total project
imaging time in instrument-days, scaled as *N*³ relative to the 16× operating
point (volume per sample grows as the cube of expansion). The grey shaded band
marks the floor-limited regime (> ~12×) where resolution no longer improves. The
operating point annotation reads: 16× → ~20 nm, ~145 instrument-days, ~15.7 PB.

**Panel E — Throughput per timepoint.**
Stacked bars for each of the four timepoints (25, 50, 70, 90 dph). Blue segments
show multiplexed-panel imaging time (days per sample); orange segments show
morphology imaging time. Labels above each bar give the combined per-sample time
(d) and combined data volume (TB). The inset text summarises the full 24-sample
project: total ~145 instrument-days and ~15.7 PB; morphology acquisition is
rate-limiting at every timepoint.

**Panel F — Per-sample protocol breakdown.**
Horizontal bars show the duration (hours) of each of the 10 wet-lab stages of the
iDISCO + LICONN expansion pipeline for a single sample. The orange bar (immunolabelling,
29 h) is the bottleneck stage that sets the minimum achievable parallelisation cycle
in the staggered pipeline. The total per-sample preparation time is 148 h ≈ 6.2 days.

| Stage | Duration |
|---|---|
| Perfusion / fixation | 24 h |
| Slicing | 1 h |
| Epoxide treatment | 5 h |
| Clearing (iDISCO) | 28 h |
| First expandable gel | 7.5 h |
| Disruption / expansion | 13 h |
| Stabilising gel | 12 h |
| Immunolabelling *(bottleneck)* | 29 h |
| Second expandable gel | 13.5 h |
| Pan-protein labelling | 15 h |

**Panel G — Staggered pipeline: project preparation duration vs parallel capacity.**
The purple curve shows how total sample-preparation calendar time (days) decreases
as the number of immunolabelling slots run in parallel increases from 1 to 6. With
a single slot the pipeline is nearly sequential (~148 d, dotted grey line). Adding
a second slot roughly halves preparation time; diminishing returns set in beyond
capacity 4. Annotations at capacities 1, 2, and 4 state the resulting project
duration. This analysis assumes samples are staggered so that each new sample enters
immunolabelling as soon as a slot becomes free; all other stages are assumed non-limiting.
