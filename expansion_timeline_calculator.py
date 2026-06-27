import marimo

__generated_with = "0.18.4"
app = marimo.App(width="medium")


@app.cell
def _():
    return


@app.cell(hide_code=True)
def _():
    import marimo as mo
    import math
    return (mo,)


@app.cell(hide_code=True)
def _():
    # Protocol stages and their steps, with default durations in HOURS.
    # Durations from iDISCO clearing and the LICONN expansion protocol.
    # ("step label", default_hours, is_optional, is_overnight, has_range, (lo, hi))
    PROTOCOL = [
        ("Perfusion and fixation", [
            ("Perfusion and fixation", 24.0, False, False, False, None),
        ]),
        ("Slicing", [
            ("Slicing", 1.0, False, False, False, None),
        ]),
        ("Epoxide treatment", [
            ("Epoxide treatment", 5.0, False, False, False, None),
        ]),
        ("Clearing (iDISCO)", [
            ("iDISCO 1", 2.0, False, False, False, None),
            ("iDISCO 2 (overnight)", 12.0, False, True, False, None),
            ("iDISCO 3 (overnight)", 12.0, False, True, False, None),
            ("iDISCO 4", 2.0, False, False, False, None),
        ]),
        ("First expandable hydrogel", [
            ("Preparation", 0.5, False, False, False, None),
            ("Incubation", 4.0, False, False, False, None),
            ("Polymerisation", 3.0, False, False, False, None),
        ]),
        ("Disruption, expansion, neutralisation", [
            ("Homogenisation", 6.0, False, False, True, (4.0, 8.0)),
            ("DGME wash", 1.5, False, False, False, None),
            ("Neutralisation", 1.5, True, False, False, None),
            ("Expansion", 4.0, False, False, False, None),
        ]),
        ("Stabilising hydrogel + neutralisation", [
            ("Preparation", 0.5, False, False, False, None),
            ("Incubation", 5.0, False, False, False, None),
            ("Polymerisation", 3.0, False, False, False, None),
            ("Neutralisation", 1.5, True, False, False, None),
            ("Expansion", 1.5, False, False, False, None),
            ("Gel trimming", 2.0, False, False, False, None),
        ]),
        ("Immunolabelling", [
            ("Primary antibodies", 24.0, False, True, False, None),
            ("Secondary antibodies", 24.0, False, True, False, None),
            ("Washes and quenching", 1.0, False, False, False, None),
        ]),
        ("Second expandable hydrogel", [
            ("Preparation", 0.5, False, False, False, None),
            ("Incubation", 5.0, False, False, False, None),
            ("Polymerisation", 3.0, False, False, False, None),
            ("Neutralisation", 1.5, True, False, False, None),
            ("Expansion", 1.5, False, False, False, None),
            ("Stabilised gel slicing", 2.0, False, False, False, None),
        ]),
        ("Pan-protein labelling", [
            ("Pan-protein labelling", 12.0, False, True, False, None),
            ("Washes", 3.0, False, False, False, None),
        ]),
    ]
    return (PROTOCOL,)


@app.cell(hide_code=True)
def _(PROTOCOL, mo):
    # Build a number input per step and an optional-step include toggle.
    step_inputs = {}
    optional_toggles = {}
    for _stage, _steps in PROTOCOL:
        for _label, _default, _is_opt, _is_night, _has_range, _rng in _steps:
            _key = f"{_stage}::{_label}"
            step_inputs[_key] = mo.ui.number(
                value=_default, start=0.0, stop=200.0, step=0.5, label=_label
            )
            if _is_opt:
                optional_toggles[_key] = mo.ui.checkbox(
                    value=True, label=f"include {_label}"
                )
    include_optional = mo.ui.checkbox(value=True, label="Include optional neutralisation steps")
    return include_optional, step_inputs


@app.cell(hide_code=True)
def _(mo):
    n_samples = mo.ui.number(value=1, start=1, stop=200, step=1, label="Samples per batch")
    n_timepoints = mo.ui.number(value=4, start=1, stop=10, step=1, label="Timepoints")
    n_animals = mo.ui.number(value=6, start=1, stop=50, step=1, label="Animals per timepoint")
    parallel = mo.ui.number(value=1, start=1, stop=50, step=1, label="Samples processed in parallel")
    hours_per_day = mo.ui.number(value=24.0, start=1.0, stop=24.0, step=0.5,
                                 label="Working hours counted per day")
    return hours_per_day, n_animals, n_timepoints, parallel


@app.cell(hide_code=True)
def _(PROTOCOL, include_optional, mo, step_inputs):
    def stage_total(stage_name, steps):
        total = 0.0
        for _label, _default, _is_opt, _is_night, _has_range, _rng in steps:
            if _is_opt and not include_optional.value:
                continue
            total += step_inputs[f"{stage_name}::{_label}"].value
        return total

    per_sample_hours = sum(stage_total(s, st) for s, st in PROTOCOL)

    # Stage subtotal table
    _rows = []
    _cum = 0.0
    for _stage, _steps in PROTOCOL:
        _t = stage_total(_stage, _steps)
        _cum += _t
        _rows.append(f"| {_stage} | {_t:.1f} | {_cum:.1f} |")
    _table = "\n".join(_rows)

    stage_table = mo.md(f"""
    | Stage | Stage hours | Cumulative hours |
    |---|---:|---:|
    {_table}
    | **Total per sample** | **{per_sample_hours:.1f}** | **{per_sample_hours/24:.2f} days** |
    """)
    return per_sample_hours, stage_table


@app.cell(hide_code=True)
def _(PROTOCOL, mo, step_inputs):
    # Lay out the editable step inputs grouped by stage.
    _blocks = []
    for _stage, _steps in PROTOCOL:
        _ins = [step_inputs[f"{_stage}::{_label}"]
                for _label, *_ in _steps]
        _blocks.append(mo.vstack([mo.md(f"**{_stage}**"), *_ins], gap=0.25))
    steps_ui = mo.vstack(_blocks, gap=0.75)
    return (steps_ui,)


@app.cell(hide_code=True)
def _(hours_per_day, mo, n_animals, n_timepoints, parallel, per_sample_hours):
    total_samples = n_timepoints.value * n_animals.value
    # Sequential processing of all samples, batched by the parallel factor.
    batches = -(-total_samples // parallel.value)  # ceil division
    project_hours = batches * per_sample_hours
    project_days_elapsed = project_hours / 24.0
    project_days_worked = project_hours / hours_per_day.value

    project = mo.md(f"""
    ### Project estimate

    | Quantity | Value |
    |---|---:|
    | Total samples ({n_timepoints.value} timepoints × {n_animals.value} animals) | {total_samples} |
    | Samples in parallel | {parallel.value} |
    | Sequential batches | {batches} |
    | Hours per sample | {per_sample_hours:.1f} |
    | Total processing time (elapsed) | {project_hours:.0f} h ({project_days_elapsed:.1f} days) |
    | Total processing time (at {hours_per_day.value:.0f} h/day) | {project_days_worked:.1f} working days |

    <sub>Elapsed time counts overnight incubations as continuous wall-clock hours
    (the realistic measure, since fixation, clearing, and antibody steps proceed
    unattended). Working-days assumes only the entered hours/day are counted, which
    overstates duration for a protocol dominated by unattended incubations; elapsed
    time is the more meaningful figure here.</sub>
    """)
    return (project,)


@app.cell(hide_code=True)
def _(mo):
    # How many samples can occupy any one stage simultaneously, set by the
    # limiting shared resource (bench space, incubator/shaker slots, the person
    # doing hands-on steps). This is the throughput-limiting capacity for the
    # staggered pipeline: a stage can process this many samples at once, so its
    # effective per-sample occupancy is (stage duration / capacity).
    stage_capacity = mo.ui.number(
        value=2, start=1, stop=20, step=1,
        label="Samples that fit in one stage at once",
    )
    return (stage_capacity,)


@app.cell(hide_code=True)
def _(
    PROTOCOL,
    include_optional,
    per_sample_hours,
    stage_capacity,
    step_inputs,
):
    # Staggered (pipelined) project model.
    #
    # In a staggered pipeline, samples are started one after another so that while
    # one sample sits in a long unattended incubation, the next is already moving
    # through earlier stages. Once the pipeline is full, throughput is limited not
    # by the total per-sample latency but by the BOTTLENECK stage: the stage with
    # the largest (duration / capacity), since that is the longest a stage ties up
    # the shared resource per sample.
    #
    # Total project time = latency of one sample (fill) + (N - 1) * bottleneck
    # interval (the remaining samples each emerge one interval apart).

    def _stage_hours(stage_name, steps):
        total = 0.0
        for _label, _default, _is_opt, _is_night, _has_range, _rng in steps:
            if _is_opt and not include_optional.value:
                continue
            total += step_inputs[f"{stage_name}::{_label}"].value
        return total

    _cap = max(1, int(stage_capacity.value))
    _stage_durations = [(s, _stage_hours(s, st)) for s, st in PROTOCOL]
    # Effective per-sample occupancy of each stage given capacity.
    _intervals = [(s, d / _cap) for s, d in _stage_durations]
    bottleneck_stage, bottleneck_interval = max(_intervals, key=lambda x: x[1])
    bottleneck_raw = next(d for s, d in _stage_durations if s == bottleneck_stage)

    staggered_latency = per_sample_hours  # first sample's full path through pipeline
    return (
        bottleneck_interval,
        bottleneck_raw,
        bottleneck_stage,
        staggered_latency,
    )


@app.cell(hide_code=True)
def _(
    bottleneck_interval,
    bottleneck_raw,
    bottleneck_stage,
    mo,
    n_animals,
    n_timepoints,
    per_sample_hours,
    stage_capacity,
    staggered_latency,
):
    _total = n_timepoints.value * n_animals.value
    _cap = max(1, int(stage_capacity.value))
    # Fill the pipeline with one full-latency sample, then the rest emerge one
    # bottleneck interval apart.
    staggered_hours = staggered_latency + max(0, _total - 1) * bottleneck_interval
    staggered_days = staggered_hours / 24.0
    # Speed-up versus pure sequential processing of every sample back-to-back.
    _sequential_hours = _total * per_sample_hours
    _speedup = _sequential_hours / staggered_hours if staggered_hours else 1.0

    staggered = mo.md(f"""
    ### Staggered (pipelined) project estimate

    Samples are started in sequence so that unattended incubations of one sample
    overlap with hands-on work on the next. Throughput is limited by the bottleneck
    stage rather than by the full per-sample time.

    | Quantity | Value |
    |---|---:|
    | Total samples | {_total} |
    | Stage capacity (samples at once) | {_cap} |
    | Bottleneck stage | {bottleneck_stage} |
    | Bottleneck stage duration | {bottleneck_raw:.1f} h |
    | Effective interval between completions | {bottleneck_interval:.1f} h |
    | Pipeline fill (first sample latency) | {staggered_latency:.1f} h |
    | **Staggered project time** | **{staggered_hours:.0f} h ({staggered_days:.1f} days)** |
    | Speed-up vs back-to-back sequential | {_speedup:.1f}× |
    """)
    return (staggered,)


@app.cell(hide_code=True)
def _(
    hours_per_day,
    include_optional,
    mo,
    n_animals,
    n_timepoints,
    parallel,
    project,
    stage_capacity,
    stage_table,
    staggered,
    steps_ui,
):
    # Per-sample timeline: the protocol latency for a single sample.
    _per_sample_tab = mo.vstack([
        mo.md(
            "Per-sample processing time for the iterative expansion pipeline "
            "(iDISCO clearing + LICONN two-round expansion). Stage subtotals "
            "update as you edit step durations on the **Edit steps** tab; "
            "durations are in hours."
        ),
        include_optional,
        stage_table,
    ], gap=0.75)

    # Project: scale the per-sample timeline across all samples, both the
    # simple sequential-batch model and the staggered (pipelined) model.
    _project_controls = mo.hstack(
        [n_timepoints, n_animals, parallel, hours_per_day],
        justify="start", gap=1, wrap=True,
    )
    _project_tab = mo.vstack([
        mo.md(
            "Scale the per-sample timeline to the full project. The "
            "**sequential** model processes batches sized by the parallel "
            "factor; the **staggered** model overlaps unattended incubations "
            "across samples and is limited by the bottleneck stage."
        ),
        _project_controls,
        project,
        mo.md("### Staggered pipeline"),
        stage_capacity,
        staggered,
    ], gap=0.75)

    # Edit steps: the editable per-step durations grouped by stage.
    _edit_tab = mo.vstack([
        mo.md(
            "Edit any step duration (hours). Stage subtotals, the project "
            "estimate, and the bottleneck stage update automatically."
        ),
        steps_ui,
    ], gap=0.5)

    # Notes and assumptions.
    _notes_tab = mo.md(
        r"""
    - **Durations** are taken from iDISCO clearing and the LICONN expansion
      protocol. The homogenisation step has a quoted range of 4–8 h; the default
      is the 6 h midpoint and can be edited.
    - **Optional neutralisation** steps (one per hydrogel round) are included by
      default; untick the global toggle to exclude all of them.
    - **Overnight steps** (iDISCO 2/3, primary/secondary antibodies, pan-protein
      labelling) are counted as continuous elapsed hours, which is appropriate for
      unattended incubation.
    - **Per-sample total** is the sum of all included steps. With defaults this is
      ~167.5 h (≈7.0 days) elapsed, ranging ~165.5–169.5 h as homogenisation varies
      4–8 h.
    - **Project time** assumes samples are processed in sequential batches sized by
      the parallel factor; raising the parallel factor (processing several gels at
      once) divides the project time accordingly. This does not model instrument or
      personnel scheduling beyond the simple parallel factor.
    - This calculator estimates **sample preparation** time only; imaging time is
      estimated separately by the imaging throughput calculator.
    """
    )

    mo.vstack([
        mo.md("# Expansion protocol timeline calculator"),
        mo.ui.tabs({
            "Per-sample": _per_sample_tab,
            "Project": _project_tab,
            "Edit steps": _edit_tab,
            "Notes": _notes_tab,
        }),
    ], gap=0.75)
    return


if __name__ == "__main__":
    app.run()
