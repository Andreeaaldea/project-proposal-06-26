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
    PRESETS = {
        "Custom (20x, 6.5 µm, 1.07)": {"pa": 2048, "px": 6.5, "mag": 20.0, "lpm": 1.07},
        "Dragonfly + Sona-6 (40x)": {"pa": 2048, "px": 6.5, "mag": 40.0, "lpm": 1.07},
        "Dragonfly + Sona-11 (40x)": {"pa": 2048, "px": 11.0, "mag": 40.0, "lpm": 1.07},
        "ASLM 160mm + Orca (13x)": {"pa": 2048, "px": 6.5, "mag": 13.0, "lpm": 1.0},
        "ASLM 200mm + Orca (17x)": {"pa": 2048, "px": 6.5, "mag": 17.0, "lpm": 1.0},
        "ASLM 300mm + Orca (25x)": {"pa": 2048, "px": 6.5, "mag": 25.0, "lpm": 1.0},
    }
    return (PRESETS,)


@app.cell(hide_code=True)
def _(math):
    def acquisition(pa, px, mag, lpm, sx, sy, sz, exp, zstep, overlap,
                    exposure, parallel, spectral, targets, bits, compress, fudge, whoops):
        side = (px / (mag * lpm)) * pa
        px_nm = (side / pa) * 1000
        area = side * side
        zslices = (sz * exp) / (zstep / 1000)
        frames = math.ceil((sx * sy * exp * exp) / (area / 1e6))
        sweeps = math.ceil(targets / parallel)
        rounds = math.ceil(targets / spectral)
        time_ms = frames * (1 + overlap) * zslices * exposure * sweeps / (fudge * whoops)
        data_b = pa * pa * frames * zslices * targets * (bits / 8) * compress
        voxels = pa * pa * zslices * frames
        return {
            "side_um": side, "px_nm": px_nm, "px_exp_nm": px_nm / exp,
            "area_um2": area, "zslices": zslices, "frames": frames,
            "sweeps": sweeps, "rounds": rounds,
            "time_ms": time_ms, "data_b": data_b, "voxels": voxels,
        }

    def human_time(ms):
        if ms < 1000: return f"{ms:,.0f} ms"
        s = ms / 1000
        if s < 60: return f"{s:,.1f} s"
        if s < 3600: return f"{s/60:,.1f} min"
        if s < 86400: return f"{s/3600:,.2f} h"
        return f"{s/86400:,.2f} d"

    def human_bytes(b):
        for u, scale in [("PB", 1e15), ("TB", 1e12), ("GB", 1e9), ("MB", 1e6), ("KB", 1e3)]:
            if b >= scale: return f"{b/scale:,.2f} {u}"
        return f"{b:,.0f} B"

    def human_vox(v):
        for u, scale in [("Pvox", 1e15), ("Tvox", 1e12), ("Gvox", 1e9), ("Mvox", 1e6), ("Kvox", 1e3)]:
            if v >= scale: return f"{v/scale:,.2f} {u}"
        return f"{v:,.0f} vox"

    return acquisition, human_bytes, human_time, human_vox


@app.cell(hide_code=True)
def _(mo):
    sx = mo.ui.number(value=0.8, start=0.001, step=0.01, label="x (mm)")
    sy = mo.ui.number(value=0.8, start=0.001, step=0.01, label="y (mm)")
    sz = mo.ui.number(value=0.8, start=0.001, step=0.01, label="z (mm)")
    return sx, sy, sz


@app.cell(hide_code=True)
def _(PRESETS, mo):
    m_pre = mo.ui.dropdown(options=list(PRESETS), value="Custom (20x, 6.5 µm, 1.07)", label="Preset")
    return (m_pre,)


@app.cell(hide_code=True)
def _(PRESETS, m_pre, mo):
    _p = PRESETS[m_pre.value]
    m_pa = mo.ui.number(value=_p["pa"], start=1, step=1, label="px array")
    m_px = mo.ui.number(value=_p["px"], start=0.1, step=0.1, label="px size µm")
    m_mag = mo.ui.number(value=_p["mag"], start=1.0, step=0.5, label="mag")
    m_lpm = mo.ui.number(value=_p["lpm"], start=0.1, step=0.01, label="lpm")
    m_exp = mo.ui.number(value=20.0, start=1.0, step=0.5, label="expansion")
    m_zs = mo.ui.number(value=0.5, start=0.01, step=0.05, label="z-step µm")
    m_ov = mo.ui.number(value=0.15, start=0.0, stop=0.9, step=0.01, label="overlap")
    m_ex = mo.ui.number(value=20.0, start=0.1, step=1.0, label="exposure ms")
    m_par = mo.ui.number(value=1, start=1, step=1, label="parallel")
    m_spec = mo.ui.number(value=1, start=1, step=1, label="spectral")
    m_tar = mo.ui.number(value=1, start=1, step=1, label="targets")
    m_bits = mo.ui.number(value=12, start=1, step=1, label="bits")
    m_cmp = mo.ui.number(value=0.8, start=0.01, step=0.05, label="compress")
    m_fdg = mo.ui.number(value=1.0, start=0.01, step=0.1, label="fudge")
    m_wh = mo.ui.number(value=1.0, start=0.01, step=0.1, label="whoops")
    return (
        m_bits,
        m_cmp,
        m_ex,
        m_exp,
        m_fdg,
        m_lpm,
        m_mag,
        m_ov,
        m_pa,
        m_par,
        m_px,
        m_spec,
        m_tar,
        m_wh,
        m_zs,
    )


@app.cell(hide_code=True)
def _(PRESETS, mo):
    r_pre = mo.ui.dropdown(options=list(PRESETS), value="Dragonfly + Sona-6 (40x)", label="Preset")
    return (r_pre,)


@app.cell(hide_code=True)
def _(PRESETS, mo, r_pre):
    _p = PRESETS[r_pre.value]
    r_pa = mo.ui.number(value=_p["pa"], start=1, step=1, label="px array")
    r_px = mo.ui.number(value=_p["px"], start=0.1, step=0.1, label="px size µm")
    r_mag = mo.ui.number(value=_p["mag"], start=1.0, step=0.5, label="mag")
    r_lpm = mo.ui.number(value=_p["lpm"], start=0.1, step=0.01, label="lpm")
    r_exp = mo.ui.number(value=20.0, start=1.0, step=0.5, label="expansion")
    r_zs = mo.ui.number(value=0.4, start=0.01, step=0.05, label="z-step µm")
    r_ov = mo.ui.number(value=0.1, start=0.0, stop=0.9, step=0.01, label="overlap")
    r_ex = mo.ui.number(value=300.0, start=0.1, step=10.0, label="exposure ms")
    r_par = mo.ui.number(value=2, start=1, step=1, label="parallel")
    r_spec = mo.ui.number(value=6, start=1, step=1, label="spectral")
    r_tar = mo.ui.number(value=1, start=1, step=1, label="targets")
    r_bits = mo.ui.number(value=12, start=1, step=1, label="bits")
    r_cmp = mo.ui.number(value=0.8, start=0.01, step=0.05, label="compress")
    r_fdg = mo.ui.number(value=1.0, start=0.01, step=0.1, label="fudge")
    r_wh = mo.ui.number(value=1.0, start=0.01, step=0.1, label="whoops")
    return (
        r_bits,
        r_cmp,
        r_ex,
        r_exp,
        r_fdg,
        r_lpm,
        r_mag,
        r_ov,
        r_pa,
        r_par,
        r_px,
        r_spec,
        r_tar,
        r_wh,
        r_zs,
    )


@app.cell(hide_code=True)
def _(
    acquisition,
    m_bits,
    m_cmp,
    m_ex,
    m_exp,
    m_fdg,
    m_lpm,
    m_mag,
    m_ov,
    m_pa,
    m_par,
    m_px,
    m_spec,
    m_tar,
    m_wh,
    m_zs,
    sx,
    sy,
    sz,
):
    m_res = acquisition(
        pa=m_pa.value, px=m_px.value, mag=m_mag.value, lpm=m_lpm.value,
        sx=sx.value, sy=sy.value, sz=sz.value, exp=m_exp.value,
        zstep=m_zs.value, overlap=m_ov.value, exposure=m_ex.value,
        parallel=m_par.value, spectral=m_spec.value, targets=m_tar.value,
        bits=m_bits.value, compress=m_cmp.value, fudge=m_fdg.value, whoops=m_wh.value,
    )
    return (m_res,)


@app.cell(hide_code=True)
def _(
    acquisition,
    r_bits,
    r_cmp,
    r_ex,
    r_exp,
    r_fdg,
    r_lpm,
    r_mag,
    r_ov,
    r_pa,
    r_par,
    r_px,
    r_spec,
    r_tar,
    r_wh,
    r_zs,
    sx,
    sy,
    sz,
):
    r_res = acquisition(
        pa=r_pa.value, px=r_px.value, mag=r_mag.value, lpm=r_lpm.value,
        sx=sx.value, sy=sy.value, sz=sz.value, exp=r_exp.value,
        zstep=r_zs.value, overlap=r_ov.value, exposure=r_ex.value,
        parallel=r_par.value, spectral=r_spec.value, targets=r_tar.value,
        bits=r_bits.value, compress=r_cmp.value, fudge=r_fdg.value, whoops=r_wh.value,
    )
    return (r_res,)


@app.cell(hide_code=True)
def _(human_bytes, human_time, human_vox, m_res, mo, r_res, sx, sy, sz):
    total_time = m_res["time_ms"] + r_res["time_ms"]
    total_bytes = m_res["data_b"] + r_res["data_b"]
    total_vox = m_res["voxels"] + r_res["voxels"]

    results_table = mo.md(f"""
    |  | Multiplexing | Morphology | Combined |
    |---|---:|---:|---:|
    | Image side (µm) | {m_res['side_um']:.1f} | {r_res['side_um']:.1f} |   |
    | Px size / expanded (nm) | {m_res['px_nm']:.1f} / {m_res['px_exp_nm']:.2f} | {r_res['px_nm']:.1f} / {r_res['px_exp_nm']:.2f} |   |
    | Sweeps × rounds | {m_res['sweeps']} × {m_res['rounds']} | {r_res['sweeps']} × {r_res['rounds']} |   |
    | z-slices × xy-frames | {m_res['zslices']:,.0f} × {m_res['frames']:,} | {r_res['zslices']:,.0f} × {r_res['frames']:,} |   |
    | **Imaging time** | **{human_time(m_res['time_ms'])}** | **{human_time(r_res['time_ms'])}** | **{human_time(total_time)}** |
    | **Data volume** | **{human_bytes(m_res['data_b'])}** | **{human_bytes(r_res['data_b'])}** | **{human_bytes(total_bytes)}** |
    | **Voxels** | **{human_vox(m_res['voxels'])}** | **{human_vox(r_res['voxels'])}** | **{human_vox(total_vox)}** |

    <sub>Sample: {sx.value} × {sy.value} × {sz.value} mm, area {sx.value * sy.value:.4f} mm², volume {sx.value * sy.value * sz.value:.4f} mm³</sub>
    """)
    return (results_table,)


@app.cell(hide_code=True)
def _(
    m_bits,
    m_cmp,
    m_ex,
    m_exp,
    m_fdg,
    m_lpm,
    m_mag,
    m_ov,
    m_pa,
    m_par,
    m_pre,
    m_px,
    m_spec,
    m_tar,
    m_wh,
    m_zs,
    mo,
    r_bits,
    r_cmp,
    r_ex,
    r_exp,
    r_fdg,
    r_lpm,
    r_mag,
    r_ov,
    r_pa,
    r_par,
    r_pre,
    r_px,
    r_spec,
    r_tar,
    r_wh,
    r_zs,
    results_table,
    sx,
    sy,
    sz,
):

    multiplex_col = mo.vstack([
        mo.md("**Multiplexing**"),
        m_pre,
        mo.hstack([m_pa, m_px, m_mag, m_lpm], justify="start", gap=0.5, wrap=True),
        mo.hstack([m_exp, m_zs, m_ov, m_ex], justify="start", gap=0.5, wrap=True),
        mo.hstack([m_par, m_spec, m_tar], justify="start", gap=0.5, wrap=True),
        mo.accordion({
            "Advanced (data + safety)": mo.hstack(
                [m_bits, m_cmp, m_fdg, m_wh], justify="start", gap=0.5, wrap=True
            )
        }),
    ], gap=0.5)

    morph_col = mo.vstack([
        mo.md("**Morphology**"),
        r_pre,
        mo.hstack([r_pa, r_px, r_mag, r_lpm], justify="start", gap=0.5, wrap=True),
        mo.hstack([r_exp, r_zs, r_ov, r_ex], justify="start", gap=0.5, wrap=True),
        mo.hstack([r_par, r_spec, r_tar], justify="start", gap=0.5, wrap=True),
        mo.accordion({
            "Advanced (data + safety)": mo.hstack(
                [r_bits, r_cmp, r_fdg, r_wh], justify="start", gap=0.5, wrap=True
            )
        }),
    ], gap=0.5)

    multimorph_tab = mo.vstack([
        mo.hstack([
            mo.md("**Sample (mm)**"), sx, sy, sz,
        ], justify="start", gap=1, align="center"),
        mo.hstack([multiplex_col, morph_col], widths="equal", gap=2, align="start"),
        results_table,
    ], gap=1)
    return (multimorph_tab,)


@app.cell(hide_code=True)
def _(mo):
    ls_vx = mo.ui.number(value=281.0, start=1.0, step=1.0, label="vox x nm")
    ls_vy = mo.ui.number(value=281.0, start=1.0, step=1.0, label="vox y nm")
    ls_vz = mo.ui.number(value=281.0, start=1.0, step=1.0, label="vox z nm")
    ls_sx = mo.ui.number(value=0.25, start=0.001, step=0.01, label="bio x mm")
    ls_sy = mo.ui.number(value=0.25, start=0.001, step=0.01, label="bio y mm")
    ls_sz = mo.ui.number(value=0.25, start=0.001, step=0.01, label="bio z mm")
    ls_exp = mo.ui.number(value=20.0, start=1.0, step=0.5, label="expansion")
    ls_depth = mo.ui.number(value=2.0, start=0.01, step=0.1, label="depth mm")
    ls_tp = mo.ui.number(value=2.4, start=0.001, step=0.1, label="Gvox/s")
    ls_n = mo.ui.number(value=1, start=1, step=1, label="microscopes")
    return (
        ls_depth,
        ls_exp,
        ls_n,
        ls_sx,
        ls_sy,
        ls_sz,
        ls_tp,
        ls_vx,
        ls_vy,
        ls_vz,
    )


@app.cell(hide_code=True)
def _(
    human_time,
    ls_depth,
    ls_exp,
    ls_n,
    ls_sx,
    ls_sy,
    ls_sz,
    ls_tp,
    ls_vx,
    ls_vy,
    ls_vz,
    math,
    mo,
):
    vox_nm3 = ls_vx.value * ls_vy.value * ls_vz.value
    bio_vol = ls_sx.value * ls_sy.value * ls_sz.value
    phys_x = ls_sx.value * ls_exp.value
    phys_y = ls_sy.value * ls_exp.value
    phys_z = ls_sz.value * ls_exp.value
    phys_vol = phys_x * phys_y * phys_z
    vox_n = (phys_vol * 1e18) / vox_nm3
    total_s = vox_n / (ls_tp.value * 1e9 * ls_n.value)
    nz = max(1, math.ceil(phys_z / ls_depth.value))
    nx = max(1, math.ceil(phys_x / ls_depth.value))

    ls_table = mo.md(f"""
    |  | Value |
    |---|---:|
    | Voxel volume | {vox_nm3:,.0f} nm³ |
    | Bio sample volume | {bio_vol:.4f} mm³ |
    | Physical sample (mm) | {phys_x:.2f} × {phys_y:.2f} × {phys_z:.2f} |
    | Physical volume | {phys_vol:,.2f} mm³ |
    | Voxels to image | {vox_n:.2e} |
    | z-sections × x-sections | {nz} × {nx} |
    | **Total time** | **{human_time(total_s * 1000)}** |
    | Per z-section | {human_time((total_s / nz) * 1000)} |
    | Per x-section | {human_time((total_s / nx) * 1000)} |
    """)

    ls_tab = mo.vstack([
        mo.hstack([
            mo.md("**Voxel (nm)**"), ls_vx, ls_vy, ls_vz,
            mo.md("**Bio (mm)**"), ls_sx, ls_sy, ls_sz,
        ], justify="start", gap=0.5, wrap=True, align="center"),
        mo.hstack([ls_exp, ls_depth, ls_tp, ls_n], justify="start", gap=0.5, wrap=True),
        ls_table,
    ], gap=1)
    return (ls_tab,)


@app.cell(hide_code=True)
@app.cell(hide_code=True)
def _(mo):
    # RA nucleus volume at each developmental timepoint (Herrmann & Arnold 1991).
    # Single source for internal consistency; do not mix with Bottjer et al. 1985
    # (different hemisphere/volume convention, larger absolute values).
    _ra_volumes = {
        "25 dph (rec. 28 dph)": 0.112,
        "50 dph (rec. 56 dph)": 0.263,
        "70 dph (interpolated)": 0.247,
        "90 dph (rec. 90+ dph)": 0.223,
    }

    def _edge_mm(vol_mm3):
        """Cube-root edge length (mm) of an equivalent-volume cube."""
        return vol_mm3 ** (1.0 / 3.0)

    _rows = "\n".join(
        f"| {age} | {v:.3f} | {_edge_mm(v):.3f} |"
        for age, v in _ra_volumes.items()
    )

    ra_volume_tab = mo.md(f"""
    **RA nucleus volume across development** (Herrmann & Arnold, 1991).
    Enter the cube-root edge length as the sample x = y = z (mm) for an
    approximately cuboidal bounding box, or scale to the true RA aspect ratio.

    | Timepoint | RA volume (mm³) | Equivalent cube edge (mm) |
    |---|---|---|
    {_rows}

    <sub>Male RA peaks near 50–56 dph (0.263 mm³) then declines ~14–15% into
    adulthood. The 70 dph value is interpolated between the ~56 dph peak and the
    90+ dph adult value (0.263 − 0.41 × (0.263 − 0.223) ≈ 0.247 mm³). Values are
    bilateral-convention from a single source; halve for a single hemisphere if
    imaging one RA. Do not pool with Bottjer et al. 1985.</sub>
    """)
    return (ra_volume_tab,)


@app.cell(hide_code=True)
def _(ls_tab, mo, multimorph_tab, ra_volume_tab):
    _notes = mo.md(
        r"""
    **Multiplex/morphology mode** (per-frame exposure):

    - `image_side_µm = (px_size_µm / (mag * lpm)) * px_array`
    - `pixel_size_image_nm = (image_side_µm / px_array) * 1000`
    - `z_slices = (sample_z_mm * expansion) / (z_step_µm / 1000)`
    - `xy_frames = ceil(sample_area_mm² * expansion² / (image_area_µm² / 10⁶))`
    - `sweeps = ceil(targets / parallel)`, `rounds = ceil(targets / spectral)`
    - `time_ms = xy_frames * (1 + overlap) * z_slices * exposure * sweeps / (fudge * whoops)`
    - `data_bytes = px_array² * xy_frames * z_slices * targets * (bits/8) * compression`

    **Light-sheet mode** (sustained voxel rate):

    - `physical_volume_mm³ = bio_x * bio_y * bio_z * expansion³`
    - `voxels_to_image = physical_volume_mm³ * 10¹⁸ / voxel_volume_nm³`
    - `time_s = voxels_to_image / (Gvoxel/s * 10⁹ * n_microscopes)`

    Fudge and whoops are safety margins (1 = no adjustment, >1 = faster than nominal).
    """
    )

    _glossary = mo.accordion({
        "Sample geometry": mo.md(
            r"""
    **`x / y / z (mm)`**: Edge lengths of the *pre-expansion* biological sample. The calculator multiplies by the expansion factor to get the imaged (post-expansion) volume.

    **`z-slices`** (derived): Number of optical sections needed to cover the expanded z-depth at the chosen z-step.

    **`xy-frames`** (derived): Number of camera tiles needed to cover the expanded sample area in xy, including overlap.
    """
        ),
        "Optics": mo.md(
            r"""
    **`px array`**: Number of pixels per side on the camera sensor. 2048 is standard for current sCMOS (Andor Sona, Hamamatsu Orca-Fusion). Drives field of view at a given pixel pitch.

    **`px size (µm)`**: Physical edge length of one sensor pixel. 6.5 µm is standard sCMOS; 11 µm for the Sona-11. Larger pixels collect more photons per pixel (better SNR) but yield coarser sampling at fixed magnification.

    **`mag`**: Objective magnification (e.g. 20x, 40x). Higher mag gives smaller effective pixel size in sample space (better resolution sampling) but smaller FOV per frame, so more tiles and longer acquisition.

    **`lpm`** (light path magnification): Additional magnification or demagnification between objective and camera (relay optics, intermediate magnifier). Dragonfly default is 1.07; most other systems are 1.0.

    **Image side / image area** (derived): Physical edge length and area of one camera frame at the sample. Derived from pixel size, mag, lpm, and pixel array.

    **Imaging pixel size** (derived): Effective edge length of one camera pixel measured at the sample. Should be below half the optical resolution limit to satisfy Nyquist.

    **Imaging pixel size (expanded)** (derived): The same pixel referred back to the *original* biological sample (pre-expansion). At 20x expansion with a 304 nm imaging pixel, you're sampling at ~15 nm in the biological sample frame.
    """
        ),
        "Acquisition": mo.md(
            r"""
    **`expansion`**: Linear expansion factor of the sample. 4x for standard ExM, ~10x for X10 / MAGNIFY, 16-20x for iterative or pan-ExM. Each unit of linear expansion cubes the volume to image and squares the xy tile count, so total acquisition time scales steeply with expansion.

    **`z-step (µm)`**: Distance between adjacent optical sections, measured in the (expanded) physical sample space. Should satisfy Nyquist for the axial PSF (typically 0.3-0.5 µm for high-NA confocal).

    **`overlap`**: Fractional overlap between neighbouring xy tiles, needed for stitching. Typical 0.1-0.15. Higher overlap gives more redundancy and robustness against stage drift, but more frames and time.

    **`exposure (ms)`**: Time each frame integrates signal on the camera. Longer exposure improves SNR roughly linearly but slows acquisition linearly. The right value depends on fluorophore brightness, label density, and required SNR. Typical: 10-50 ms for bright multiplexed FISH, 100-500 ms for dimmer morphology stains.
    """
        ),
        "Multiplexing": mo.md(
            r"""
    **`parallel`**: Number of cameras (or spectral lanes) acquiring simultaneously. With 2 parallel cameras you can grab two spectral channels per exposure instead of sequentially.

    **`spectral`**: Number of distinct fluorophores imageable together in one round, separated by emission wavelength. Limited by spectral overlap; typically 2-6 for confocal.

    **`targets`**: Total molecular species to image. For multiplexed FISH or barcoded ExM this can run into the hundreds. When targets exceed spectral channels, sequential rounds (with strip-restain or barcoded probe exchange) are needed.

    **`sweeps`** (derived): Acquisition cycles needed to cover all targets given the parallel count: `ceil(targets / parallel)`.

    **`rounds`** (derived): Number of imaging rounds needed given spectral channels: `ceil(targets / spectral)`.
    """
        ),
        "Data": mo.md(
            r"""
    **`bits`**: Bit depth per pixel. 12-bit is standard for sCMOS fluorescence; 16-bit gives more dynamic range (useful for quantitative imaging) but doubles raw file size on disk.

    **`compress`**: Fraction of raw data retained after lossless compression. Fluorescence microscopy data typically compresses to 0.5-0.8 of raw because background regions have low entropy.
    """
        ),
        "Safety factors": mo.md(
            r"""
    **`fudge`** and **`whoops`**: Both are multipliers that divide the imaging time. Mathematically equivalent; the two are separate so you can categorise different sources of uncertainty.

    Setting these `> 1` means "I expect the rig to run faster than the bare formula suggests" (optimistic). Setting them `< 1` means "I expect overhead I haven't modelled" (conservative). Set to 1 for no adjustment.

    By convention `whoops` covers things going *wrong* (autofocus retries, stage drift recoveries, system crashes); `fudge` covers everything else (e.g. you happen to know your camera readout is sub-nominal). The split is purely cosmetic.
    """
        ),
        "Light-sheet specific": mo.md(
            r"""
    **`vox x / y / z (nm)`**: Voxel edge sizes in post-expansion physical space. In light-sheet imaging, voxel size is set by the optical system (objective + light sheet geometry) plus the z-stepping or sweep rate, rather than the camera pixel pitch alone.

    **`bio x / y / z (mm)`**: Pre-expansion sample dimensions, same convention as the multiplex/morphology tab.

    **`depth (mm)`**: Maximum imaging depth into the expanded sample in a single slab, limited by objective working distance, light-sheet scattering, or signal degradation. Drives how many physical z- or x-sections you need to cover the sample.

    **`Gvox/s`** (imaging throughput): Sustained voxel acquisition rate of the system, including camera readout, stage motion, and illumination overhead. Typical ASLM rigs: 1-3 Gvoxel/s.

    **`microscopes`**: Number of identical rigs running in parallel on the same sample. Linearly reduces total time.

    **z-sections / x-sections** (derived): Number of physical slabs needed in each axis because the imaging depth is shorter than the expanded sample dimension.
    """
        ),
    })

    mo.vstack([
        mo.md("# Imaging Throughput Calculator"),
        mo.ui.tabs({
            "Multiplex + Morphology": multimorph_tab,
            "Light-Sheet": ls_tab,
            "RA volumes": ra_volume_tab,
            "Glossary": _glossary,
            "Formulas": _notes,
        }),
    ], gap=0.5)
    return


if __name__ == "__main__":
    app.run()
