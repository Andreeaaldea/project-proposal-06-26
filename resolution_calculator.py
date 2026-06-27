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
    exp = mo.ui.number(start=4, stop=24, value=10, step=1, label="Expansion factor (x)")
    na = mo.ui.number(start=0.3, stop=1.4, value=1.0, step=0.05, label="Objective NA")
    lam = mo.ui.number(start=405, stop=780, value=520, step=10, label="Emission wavelength (nm)")
    pxcam = mo.ui.number(start=1.0, stop=30.0, value=6.5, step=0.5,
                         label="Camera pixel size (µm)")
    custom_name = mo.ui.text(value="My structure", label="Custom structure")
    custom_size = mo.ui.number(start=1.0, stop=5000.0, value=50.0, step=1.0,
                               label="its true size (nm)")
    return custom_name, custom_size, exp, lam, na, pxcam


@app.cell(hide_code=True)
def _(TARGETS, custom_name, custom_size, exp, lam, mo, na, pxcam, resolve, volume_cost):
    _N, _NA, _lam = exp.value, na.value, lam.value
    _ref = resolve(100, _N, _NA, _lam)   # reference for global metrics (d cancels)
    _fold, _span = volume_cost(_N)

    # Magnification that samples the gel at the suggested (Nyquist) pixel — i.e.
    # fine enough to capture the FULL optical resolution (the finest detail).
    # One camera pixel must cover px_gel nm on the gel, so total mag =
    # camera pixel size / suggested gel pixel size. This is the upper value: no
    # structure ever needs more magnification than this.
    _mag = (pxcam.value * 1000.0) / _ref['px_gel']

    # Minimum magnification to resolve a given structure (recover its shape, i.e.
    # ~3 detail points across). To get 3 points across a structure of true size d
    # you must sample features of size d/3; in the gel that is N*d/3, but never
    # finer than the optical limit r_gel. Nyquist-sample that feature (/2.3), then
    # set the magnification so a camera pixel covers it.
    def _min_mag(d):
        feat_gel = max(_N * d / 3.0, _ref['r_gel'])
        return (pxcam.value * 1000.0) / (feat_gel / 2.3)

    _summary = mo.md(f"""
    | What it means | Value |
    |---|---:|
    | Optical resolution — finest detail the microscope sees, on the swollen gel | {_ref['r_gel']:.0f} nm |
    | **Effective resolution — finest detail back in the real tissue** | **{_ref['r_eff']:.1f} nm** |
    | Suggested pixel size, in real-tissue units | {_ref['px_bio']:.1f} nm |
    | Suggested pixel size, on the gel | {_ref['px_gel']:.0f} nm |
    | **Magnification to capture the finest detail** | **{_mag:.1f}×** |
    | Volume increase vs the unexpanded sample | {_fold:,.0f}× |
    | Expanded size of a 250 µm region (≈ one RA) | {_span:.2f} mm |
    """)

    _rows = "\n".join(
        f"| {name} | {d} nm | {(_r := resolve(d, _N, _NA, _lam))['elements']:.1f} | "
        f"{_min_mag(d):.0f}× | {_r['verdict']} |"
        for name, d, _note in TARGETS
    )
    # Your own structure, computed the same way.
    _cn = custom_name.value.strip() or "Custom structure"
    _c = resolve(custom_size.value, _N, _NA, _lam)
    _custom_row = (f"| **{_cn}** | **{custom_size.value:.0f} nm** | "
                   f"**{_c['elements']:.1f}** | **{_min_mag(custom_size.value):.0f}×** | "
                   f"**{_c['verdict']}** |")
    _targets = mo.md(f"""
    | Structure | True size | Detail points across | Min. mag to resolve | Result |
    |---|---:|---:|---:|---|
    {_rows}
    {_custom_row}

    <sub>**Min. mag to resolve** is the smallest total magnification (objective ×
    relay) that samples finely enough to recover this structure's shape, for your
    expansion, NA, wavelength, and camera pixel. Larger structures need less.
    3 or more detail points across → shape is recoverable (**resolved**);
    1–3 → detectable but blurred (**marginal**); under 1 → too small to see
    (**unresolved**). If the Result is not "resolved", the optics/expansion are the
    limit and more magnification will not help — raise the expansion factor instead.
    The **bold** row is your own structure. Every term is explained on the
    **Glossary** tab.</sub>
    """)

    calc_tab = mo.vstack([
        mo.md(
            "Set the expansion factor, objective NA, emission wavelength, and your "
            "camera's pixel size below. The first table reports the resolution you can "
            "expect and the magnification to use; the second checks each candidate "
            "structure. If any term is unclear, the **Glossary** tab explains all of "
            "them in plain language."
        ),
        mo.hstack([exp, na, lam, pxcam], justify="start", gap=1, wrap=True),
        _summary,
        mo.md("**Add your own structure** to the table below:"),
        mo.hstack([custom_name, custom_size], justify="start", gap=1, wrap=True),
        _targets,
    ], gap=1)
    return (calc_tab,)


@app.cell(hide_code=True)
def _(mo):
    glossary_md = mo.md(
        r"""
    **The settings you choose**

    - **Expansion factor (×)** — how many times the gel swells the sample in each
      direction. At 10× a 26 nm gap is physically stretched to 260 nm (and the volume
      grows 1000×). Bigger expansion gives finer detail, but far more to image.
    - **Objective NA (numerical aperture)** — how much light the lens gathers, which
      sets how fine a detail it can separate. Higher is sharper; good objectives are
      about 1.0–1.4.
    - **Emission wavelength** — the colour of light the fluorescent label gives off,
      in nanometres. Shorter (bluer) light resolves slightly finer detail.
    - **Camera pixel size (µm)** — the physical size of one pixel on your camera sensor.
      Typical scientific cameras are 6.5 µm (e.g. Andor Sona, Hamamatsu Orca) or 11 µm.
      This is only used to work out the magnification you need.

    **The numbers the calculator reports**

    - **Optical resolution (on the gel)** — the smallest gap the microscope can tell
      apart, measured on the swollen gel. Set purely by wavelength and NA (the physical
      "diffraction limit"). A smaller number means finer detail.
    - **Effective resolution (in real tissue)** — *the headline number.* Because the gel
      is blown up N×, two points that sit very close together in the real tissue end up
      far apart in the gel, so the microscope can separate them. It is the optical
      resolution divided by the expansion factor, and it is the finest detail you can
      honestly claim about the **original** tissue.
    - **Suggested pixel size** (the "Nyquist" rule) — how small each pixel should be so
      you don't throw away the detail you just gained: roughly 2.3× finer than the
      resolution. "On the gel" is what you dial into the microscope; "in real-tissue
      units" is that same pixel translated back to the original tissue scale.
    - **Magnification to capture the finest detail** — the total magnification (objective
      × any relay optics) that makes one camera pixel land on the suggested gel pixel, so
      you sample the **full optical resolution** (the smallest thing the microscope can
      see). It equals your camera pixel size ÷ the suggested gel pixel. This is the *upper*
      figure: no structure ever needs more than this. For a specific structure you usually
      need less — see the per-structure column below.
    - **Detail points across** — how many separately-resolvable points fit across a
      structure (its size ÷ the effective resolution). 1 point: you can just tell
      something is there; 3 or more points: you can make out its shape.
    - **Min. mag to resolve (per structure)** — the *smallest* magnification at which your
      camera pixels are fine enough to recover that structure's shape (about 3 detail
      points across it). Bigger structures need less magnification; tiny ones need more.
      Pick the nearest available objective **at or above** this value (a bit higher
      oversamples — safe but slower; lower loses the structure). If a structure's **Result**
      is not "resolved", it is limited by the optics and expansion, not by magnification —
      no objective will resolve it and you must raise the expansion factor instead.
    - **Result** — **resolved** = 3+ detail points, shape recoverable; **marginal** =
      1–3, detectable but blurred; **unresolved** = under 1 point, too small to see.
    - **Volume increase** — expanding N× in every direction multiplies the volume to
      image by N³ (10× → 1000× more data and time). This is the price of finer detail.
    - **Expanded size of a 250 µm region** — how physically large a 250 µm piece of
      tissue (about the width of one RA nucleus) becomes after expansion — a quick check
      that it still fits within the objective's working distance.
    - **Distortion floor (~20 nm)** — real gels never swell perfectly evenly, so there is
      a practical limit below which the "finer" numbers become optimistic. The LICONN
      protocol reaches about 20 nm. The resolution you can truly achieve is the larger of
      the calculated value and this floor.
    """
    )

    formulae_md = mo.md(
        r"""
    - **Apparent size**: a structure of true size $d$ in an $N\times$ gel appears as $N\cdot d$.
    - **Optical resolution (on gel)**: $r = \lambda / (2\,\mathrm{NA})$ (Abbe lateral limit).
    - **Effective resolution**: $r_{\text{eff}} = r / N$. Shape is recoverable when $r_{\text{eff}} \le d/3$.
    - **Suggested pixel (Nyquist)**: $r / 2.3$ on the gel, i.e. $r / (2.3\,N)$ in real-tissue units.
    - **Magnification for finest detail**: $M = p_{\text{cam}} / p_{\text{gel}}$, the camera pixel size over the suggested gel pixel.
    - **Detail points across**: $d / r_{\text{eff}}$.
    - **Min. mag to resolve a structure**: $M_{\min} = p_{\text{cam}} \big/ \dfrac{\max(N d/3,\; r)}{2.3}$ — sample the feature size needed for 3 points across ($d/3$), but never finer than the optical limit $r$.
    - **Volume increase**: scales as $N^3$; a 250 µm region spans $0.25\,N$ mm expanded.
    """
    )

    caveats_md = mo.md(
        r"""
    The effective resolution is the optical diffraction limit divided by expansion, assuming
    the gel swells perfectly evenly. Real expansion carries a few percent distortion and a
    practical floor; LICONN's published ~20 nm effective resolution already includes this.
    The achievable resolution is the larger of the calculator value and the protocol's
    distortion floor. Sub-20 nm outputs are the optical ceiling, not a guarantee.
    """
    )
    return caveats_md, formulae_md, glossary_md


@app.cell(hide_code=True)
def _(calc_tab, caveats_md, formulae_md, glossary_md, mo):
    mo.vstack([
        mo.md("# Expansion microscopy resolution calculator"),
        mo.ui.tabs({
            "Calculator": calc_tab,
            "Glossary": glossary_md,
            "How it's calculated": formulae_md,
            "Caveats": caveats_md,
        }),
    ], gap=1)
    return


if __name__ == "__main__":
    app.run()
