import marimo

__generated_with = "0.23.5"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _():
    import marimo as mo
    import math
    return math, mo


@app.cell(hide_code=True)
def _():
    # Representative RA structures, true (pre-expansion) sizes in nm
    TARGETS = [
        ("Synaptic cleft", 20, "~20 nm, hardest target"),
        ("Cx36 / GJD2 punctum", 30, "gap-junction plaque, ~20-40 nm"),
        ("AMPAR / NMDAR cluster (PSD)", 80, "receptor nanocluster / PSD core, ~60-120 nm"),
        ("Spine neck", 120, "~100-200 nm, thinnest morphology"),
        ("Spine head", 400, "~0.3-0.6 um"),
        ("Thin dendrite shaft", 500, "~0.4-1 um"),
        ("Axon bouton", 800, "~0.5-1.5 um"),
    ]
    return (TARGETS,)


@app.cell(hide_code=True)
def _(math):
    def resolve(d_nm, N, NA, lam_nm):
        """Return resolution metrics for a structure of true size d_nm
        at expansion N, objective NA, emission wavelength lam_nm."""
        r_gel = lam_nm / (2.0 * NA)        # Abbe lateral resolution in the gel (nm)
        r_eff = r_gel / N                  # effective biological resolution (nm)
        px_gel = r_gel / 2.3               # Nyquist pixel in the gel (nm)
        px_bio = px_gel / N                # Nyquist pixel in biological units (nm)
        elements = d_nm / r_eff            # resolution elements across the structure
        if elements >= 3:
            verdict = "resolved"
        elif elements >= 1:
            verdict = "marginal"
        else:
            verdict = "unresolved"
        return {
            "r_gel": r_gel, "r_eff": r_eff, "px_gel": px_gel,
            "px_bio": px_bio, "elements": elements, "verdict": verdict,
        }

    def volume_cost(N, ra_um=250.0):
        """N^3 volume cost and expanded span of an ra_um-sized nucleus."""
        return N ** 3, ra_um * N / 1000.0   # (fold, mm)
    return resolve, volume_cost


@app.cell(hide_code=True)
def _(mo):
    exp = mo.ui.slider(start=4, stop=24, value=10, step=1, label="Expansion factor (x)")
    na = mo.ui.slider(start=0.3, stop=1.4, value=1.0, step=0.05, label="Objective NA")
    lam = mo.ui.slider(start=450, stop=700, value=520, step=10, label="Emission wavelength (nm)")
    return exp, lam, na


@app.cell(hide_code=True)
def _(TARGETS, exp, lam, mo, na, resolve, volume_cost):
    _N, _NA, _lam = exp.value, na.value, lam.value
    _ref = resolve(100, _N, _NA, _lam)   # reference for global metrics (d cancels)
    _fold, _span = volume_cost(_N)

    _summary = mo.md(f"""
    | Metric | Value |
    |---|---:|
    | Lateral resolution, in gel | {_ref['r_gel']:.0f} nm |
    | Effective resolution, biological | {_ref['r_eff']:.1f} nm |
    | Nyquist pixel, biological | {_ref['px_bio']:.1f} nm |
    | Nyquist pixel, in gel | {_ref['px_gel']:.0f} nm |
    | Volume cost vs 1x | {_fold:,.0f}x |
    | 250 um RA, expanded span | {_span:.2f} mm |
    """)

    _rows = "\n".join(
        f"| {name} | {d} nm | {resolve(d, _N, _NA, _lam)['elements']:.1f} | "
        f"{resolve(d, _N, _NA, _lam)['verdict']} |"
        for name, d, _note in TARGETS
    )
    _targets = mo.md(f"""
    | Structure | True size | Resolution elements | Verdict |
    |---|---:|---:|---|
    {_rows}

    <sub>resolved = 3+ elements across (shape recoverable); marginal = 1-3 (detectable);
    unresolved = below 1 element.</sub>
    """)

    mo.vstack([
        mo.md("# Expansion microscopy resolution calculator"),
        mo.md(
            "Enter the expansion factor, objective NA, and emission wavelength. "
            "The table shows whether each RA target is resolved at those settings. "
            "Effective resolution = Abbe limit / expansion; Nyquist pixel = resolution / 2.3."
        ),
        mo.hstack([exp, na, lam], justify="start", gap=1, wrap=True),
        _summary,
        _targets,
    ], gap=1)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({
        "Formulae": mo.md(
            r"""
    - **Apparent size**: a structure of true size $d$ in an $N\times$ gel appears as $N\cdot d$.
    - **Optical resolution (in gel)**: $r = \lambda / (2\,\mathrm{NA})$ (Abbe lateral limit).
    - **Effective biological resolution**: $r_{\text{eff}} = r / N$. Resolve shape when $r_{\text{eff}} \le d/3$.
    - **Nyquist pixel**: $r / 2.3$ in the gel, i.e. $r / (2.3\,N)$ in biological units.
    - **Volume cost**: scales as $N^3$; a 250 um nucleus spans $0.25\,N$ mm expanded.
    """
        ),
        "Limitation": mo.md(
            r"""
    The effective resolution is the optical diffraction limit divided by expansion, assuming
    isotropic, distortion-free expansion. Real expansion carries a few percent distortion and a
    practical floor; LICONN's published ~20 nm effective resolution already incorporates this.
    The achievable resolution is the larger of the calculator value and the protocol's distortion
    floor. Sub-20 nm outputs are the optical ceiling, not a guarantee.
    """
        ),
    })
    return


if __name__ == "__main__":
    app.run()
