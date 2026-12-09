"""
Generates the inline SVG charts used on the project pages.

    python tools/charts/make_charts.py

Writes into src/_includes/charts/. Every number plotted here comes from
Logan's own spreadsheets, reports or lab data (sources noted per chart).
Re-run this script if any of those inputs change.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "src", "_includes", "charts"))
os.makedirs(OUT, exist_ok=True)


def fmt(v, nd=1):
    s = f"{v:.{nd}f}"
    return s.rstrip("0").rstrip(".") if "." in s else s


def write(name, svg):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", path)


# ---------------------------------------------------------------------------
# 1. A4: angular acceleration vs load inertia, with and without the 2:1 stage
#    Source: A4 Motion Calculator.xlsx (Sept 2026) and A4_ring_gear_report.pdf
#    alpha_L = N*T / (N^2*J_r + J_L)
# ---------------------------------------------------------------------------
def chart_a4_inertia():
    T = 0.0571          # N*m, motor continuous torque used in the model
    Jr = 9.25e-6        # kg*m^2, rotor inertia (92.5 g*cm^2)
    Nb = 190            # gearhead ratio (later identification)
    J_unloaded = 0.01486875602927   # L2 + end effector about A4, SolidWorks
    J_rod = 1.293533782             # heavy steel rod test case
    J_cross = 2 * Nb ** 2 * Jr

    def acc(N, J):
        return N * T / (N ** 2 * Jr + J)

    W, H = 760, 400
    ml, mr, mt, mb = 64, 170, 28, 56
    pw, ph = W - ml - mr, H - mt - mb
    xmin, xmax = math.log10(0.005), math.log10(3.0)
    ymin, ymax = 0, 40

    def X(J):
        return ml + (math.log10(J) - xmin) / (xmax - xmin) * pw

    def Y(a):
        return mt + (1 - (a - ymin) / (ymax - ymin)) * ph

    def path(N):
        pts = []
        n = 160
        for i in range(n + 1):
            lj = xmin + (xmax - xmin) * i / n
            J = 10 ** lj
            pts.append(f"{X(J):.1f},{Y(acc(N, J)):.1f}")
        return "M" + " L".join(pts)

    parts = []
    parts.append(
        f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="a4c-t a4c-d" class="chart-svg">'
        '<title id="a4c-t">Predicted A4 angular acceleration versus load inertia</title>'
        '<desc id="a4c-d">Two curves from the reflected-inertia model with a 190:1 gearhead. '
        'Direct coupling (N = 190) is faster for load inertia below about 0.67 kg m squared; '
        'keeping the 2:1 ring stage (N = 380) is faster above it.</desc>'
    )
    # grid + y ticks
    for a in range(0, 41, 10):
        y = Y(a)
        parts.append(f'<line class="c-grid" x1="{ml}" x2="{ml + pw}" y1="{y:.1f}" y2="{y:.1f}"/>')
        parts.append(f'<text class="c-tick" x="{ml - 10}" y="{y + 4:.1f}" text-anchor="end">{a}</text>')
    # x ticks (log)
    for J, lab in [(0.01, "0.01"), (0.03, "0.03"), (0.1, "0.1"), (0.3, "0.3"), (1, "1"), (3, "3")]:
        x = X(J)
        parts.append(f'<line class="c-axis" x1="{x:.1f}" x2="{x:.1f}" y1="{mt + ph}" y2="{mt + ph + 6}"/>')
        parts.append(f'<text class="c-tick" x="{x:.1f}" y="{mt + ph + 22}" text-anchor="middle">{lab}</text>')
    parts.append(f'<line class="c-axis" x1="{ml}" x2="{ml + pw}" y1="{mt + ph}" y2="{mt + ph}"/>')
    parts.append(
        f'<text class="c-title" x="{ml + pw / 2:.1f}" y="{H - 10}" text-anchor="middle">'
        'Load inertia about A4, J<tspan dy="4" font-size="10">L</tspan><tspan dy="-4"> (kg·m², log scale)</tspan></text>'
    )
    parts.append(
        f'<text class="c-title" transform="translate(16 {mt + ph / 2:.1f}) rotate(-90)" text-anchor="middle">'
        'Joint acceleration (rad/s²)</text>'
    )
    # crossover reference
    xc = X(J_cross)
    parts.append(f'<line class="c-ref" x1="{xc:.1f}" x2="{xc:.1f}" y1="{mt}" y2="{mt + ph}"/>')
    parts.append(
        f'<text class="c-ann" x="{xc + 6:.1f}" y="{mt + 14}">Equal at 2N²J<tspan dy="3" font-size="9">r</tspan>'
        f'<tspan dy="-3"> ≈ {J_cross:.2f}</tspan></text>'
    )
    # curves
    parts.append(f'<path class="c-line c-s2" d="{path(2 * Nb)}"/>')
    parts.append(f'<path class="c-line c-s1" d="{path(Nb)}"/>')
    # end labels
    ye1 = Y(acc(Nb, 3.0))
    ye2 = Y(acc(2 * Nb, 3.0))
    parts.append(f'<text class="c-lab c-s1-text" x="{ml + pw + 10}" y="{ye1 + 16:.1f}">Direct (N = 190)</text>')
    parts.append(f'<text class="c-lab c-s2-text" x="{ml + pw + 10}" y="{ye2 - 8:.1f}">With 2:1 ring (N = 380)</text>')
    # computed cases
    cases = [
        (J_unloaded, "Forearm + end effector", 0),
        (J_rod, "Steel-rod test load", 1),
    ]
    for J, name, k in cases:
        x = X(J)
        a1, a2 = acc(Nb, J), acc(2 * Nb, J)
        tip = f"{name}: J = {J:.4g} kg·m². Direct {a1:.1f} rad/s², with ring {a2:.1f} rad/s²"
        parts.append(f'<g class="c-hit" tabindex="0" data-tip="{tip}">')
        parts.append(f'<line class="c-ref-soft" x1="{x:.1f}" x2="{x:.1f}" y1="{Y(max(a1, a2)):.1f}" y2="{mt + ph}"/>')
        parts.append(f'<circle class="c-pt c-s1-fill" cx="{x:.1f}" cy="{Y(a1):.1f}" r="5"/>')
        parts.append(f'<circle class="c-pt c-s2-fill" cx="{x:.1f}" cy="{Y(a2):.1f}" r="5"/>')
        parts.append(f'<rect x="{x - 14:.1f}" y="{mt}" width="28" height="{ph}" fill="transparent"/>')
        parts.append("</g>")
        if k == 0:
            parts.append(f'<text class="c-val" x="{x + 10:.1f}" y="{Y(a1) + 4:.1f}">{a1:.1f}</text>')
            parts.append(f'<text class="c-val" x="{x + 10:.1f}" y="{Y(a2) + 4:.1f}">{a2:.1f}</text>')
            parts.append(f'<text class="c-ann" x="{x + 10:.1f}" y="{mt + ph - 10}">{name}</text>')
        else:
            parts.append(f'<text class="c-val" x="{x - 10:.1f}" y="{Y(a2) - 8:.1f}" text-anchor="end">{a2:.1f}</text>')
            parts.append(f'<text class="c-val" x="{x - 10:.1f}" y="{Y(a1) + 16:.1f}" text-anchor="end">{a1:.1f}</text>')
            parts.append(f'<text class="c-ann" x="{x - 10:.1f}" y="{mt + ph - 10}" text-anchor="end">{name}</text>')
    parts.append("</svg>")
    write("a4-inertia.svg", "".join(parts))
    return dict(unloaded=(acc(Nb, J_unloaded), acc(2 * Nb, J_unloaded)),
                rod=(acc(Nb, J_rod), acc(2 * Nb, J_rod)), cross=J_cross)


# ---------------------------------------------------------------------------
# 2. ENPH 259: measured motor speed vs setpoint voltage
#    Source: RPM_Data.png / Lab9 report (Dec 2025)
# ---------------------------------------------------------------------------
def chart_a4_accel_bars():
    """Grouped bars for the A4 page: peak acceleration of the old (ring gear)
    and new (direct) drivetrains, unloaded and under the heavy steel-rod load.
    Same model and inputs as chart_a4_inertia()."""
    T, Jr, Nb = 0.0571, 9.25e-6, 190
    J_arm, J_rod = 0.014868756, 1.293533782

    def acc(N, J):
        return N * T / (N ** 2 * Jr + J)

    groups = [
        ("Unloaded arm", J_arm),
        ("Heavy test load", J_rod),
    ]
    series = [  # (key, legend label, gear ratio)
        ("old", "With 2:1 ring gear (old, 380:1)", 2 * Nb),
        ("new", "Direct drive (new, 190:1)", Nb),
    ]
    vals = [[acc(N, J) for _, _, N in series] for _, J in groups]

    W, H = 560, 400
    ml, mr, mt, mb = 54, 12, 78, 92
    pw, ph = W - ml - mr, H - mt - mb
    ymax = 35.0
    base = mt + ph

    def Y(v):
        return base - v / ymax * ph

    bw, gap = 66, 2
    centres = [ml + pw * 0.27, ml + pw * 0.75]
    desc = "; ".join(
        f"{g}: with ring gear {fmt(v[0])} rad/s², direct drive {fmt(v[1])} rad/s²"
        for (g, _), v in zip(groups, vals)
    )
    p = [
        f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="a4b-t a4b-d" class="chart-svg">',
        '<title id="a4b-t">Predicted peak A4 acceleration, old ring-gear drive versus new direct drive</title>',
        f'<desc id="a4b-d">From the reflected-inertia model. {desc}.</desc>',
    ]
    # legend
    for i, (key, label, _) in enumerate(series):
        ly = 8 + i * 24
        p.append(f'<rect class="c-bar-{key}" x="{ml}" y="{ly}" width="14" height="14" rx="3"/>')
        p.append(f'<text class="c-lab" x="{ml + 22}" y="{ly + 12}">{label}</text>')
    # grid and y axis
    for t in (0, 10, 20, 30):
        y = Y(t)
        p.append(f'<line class="{"c-axis" if t == 0 else "c-grid"}" x1="{ml}" x2="{W - mr}" y1="{y:.1f}" y2="{y:.1f}"/>')
        p.append(f'<text class="c-tick" x="{ml - 10}" y="{y + 4:.1f}" text-anchor="end">{t}</text>')
    p.append(f'<text class="c-title" transform="translate(16 {mt + ph / 2:.1f}) rotate(-90)" text-anchor="middle">Peak acceleration (rad/s²)</text>')
    # bars
    notes = []
    for (g, _), v, cx in zip(groups, vals, centres):
        for i, ((key, label, N), a) in enumerate(zip(series, v)):
            x = cx - bw - gap / 2 if i == 0 else cx + gap / 2
            y = Y(a)
            h = base - y
            r = 4
            path = (f"M{x:.1f},{base:.1f} V{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} "
                    f"H{x + bw - r:.1f} Q{x + bw:.1f},{y:.1f} {x + bw:.1f},{y + r:.1f} V{base:.1f} Z")
            p.append(f'<g class="c-bar"><title>{g}, {label.split(" (")[0].lower()}: {fmt(a)} rad/s²</title>'
                     f'<path class="c-bar-{key}" d="{path}"/></g>')
            p.append(f'<text class="c-val" x="{x + bw / 2:.1f}" y="{y - 8:.1f}" text-anchor="middle">{fmt(a)}</text>')
            p.append(f'<text class="c-ann" x="{x + bw / 2:.1f}" y="{base + 18:.1f}" text-anchor="middle">{"Ring gear" if key == "old" else "Direct"}</text>')
        p.append(f'<text class="c-group" x="{cx:.1f}" y="{base + 46:.1f}" text-anchor="middle">{g}</text>')
        ratio = v[1] / v[0]
        note = (f"Direct drive {fmt(ratio)}× faster" if ratio >= 1
                else f"Ring gear only {fmt(1 / ratio)}× faster")
        p.append(f'<text class="c-note" x="{cx:.1f}" y="{base + 67:.1f}" text-anchor="middle">{note}</text>')
    p.append("</svg>")
    write("a4-accel.svg", "".join(p))
    return dict(zip([g for g, _ in groups], [[round(a, 2) for a in v] for v in vals]))


def chart_motor_rpm():
    data = [(0.243, 15), (0.575, 32), (0.824, 47), (1.169, 69), (1.595, 93), (1.951, 121)]
    pts = [(v, c * 30) for v, c in data]  # 10 slots, 0.2 s window -> rpm = 30 * count
    n = len(pts)
    sx = sum(p[0] for p in pts); sy = sum(p[1] for p in pts)
    sxx = sum(p[0] ** 2 for p in pts); sxy = sum(p[0] * p[1] for p in pts)
    m = (n * sxy - sx * sy) / (n * sxx - sx ** 2)
    c = (sy - m * sx) / n
    ybar = sy / n
    ss_res = sum((p[1] - (m * p[0] + c)) ** 2 for p in pts)
    ss_tot = sum((p[1] - ybar) ** 2 for p in pts)
    r2 = 1 - ss_res / ss_tot

    W, H = 760, 380
    ml, mr, mt, mb = 70, 40, 24, 56
    pw, ph = W - ml - mr, H - mt - mb

    def X(v):
        return ml + v / 2.5 * pw

    def Y(r):
        return mt + (1 - r / 4000) * ph

    parts = [
        f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="mrc-t mrc-d" class="chart-svg">'
        '<title id="mrc-t">Measured motor speed versus setpoint voltage</title>'
        f'<desc id="mrc-d">Six measured operating points from 450 to 3630 rpm. A linear fit gives '
        f'{m:.0f} rpm per volt with R squared {r2:.3f}.</desc>'
    ]
    for r in range(0, 4001, 1000):
        y = Y(r)
        parts.append(f'<line class="c-grid" x1="{ml}" x2="{ml + pw}" y1="{y:.1f}" y2="{y:.1f}"/>')
        parts.append(f'<text class="c-tick" x="{ml - 10}" y="{y + 4:.1f}" text-anchor="end">{r:,}</text>')
    for v in [0, 0.5, 1.0, 1.5, 2.0, 2.5]:
        x = X(v)
        parts.append(f'<line class="c-axis" x1="{x:.1f}" x2="{x:.1f}" y1="{mt + ph}" y2="{mt + ph + 6}"/>')
        parts.append(f'<text class="c-tick" x="{x:.1f}" y="{mt + ph + 22}" text-anchor="middle">{fmt(v)}</text>')
    parts.append(f'<line class="c-axis" x1="{ml}" x2="{ml + pw}" y1="{mt + ph}" y2="{mt + ph}"/>')
    parts.append(f'<text class="c-title" x="{ml + pw / 2:.1f}" y="{H - 10}" text-anchor="middle">Setpoint voltage, V<tspan dy="4" font-size="10">set</tspan><tspan dy="-4"> (V)</tspan></text>')
    parts.append(f'<text class="c-title" transform="translate(16 {mt + ph / 2:.1f}) rotate(-90)" text-anchor="middle">Motor speed (rpm)</text>')
    # ceiling of the measurement chain
    yc = Y(3750)
    parts.append(f'<line class="c-ref" x1="{ml}" x2="{ml + pw}" y1="{yc:.1f}" y2="{yc:.1f}"/>')
    parts.append(f'<text class="c-ann" x="{ml + 8}" y="{yc - 8:.1f}">Top speed reached: 125 counts per 0.2 s = 3,750 rpm</text>')
    # fit
    x0, x1 = 0.1, 2.1
    parts.append(f'<line class="c-fit" x1="{X(x0):.1f}" y1="{Y(m * x0 + c):.1f}" x2="{X(x1):.1f}" y2="{Y(m * x1 + c):.1f}"/>')
    parts.append(f'<text class="c-ann" x="{X(1.32):.1f}" y="{Y(m * 1.32 + c) + 34:.1f}">Least-squares fit: {m:,.0f} rpm/V, R² = {r2:.3f}</text>')
    for (v, cnt), (_, rpm) in zip(data, pts):
        tip = f"V_set = {v:.3f} V: {cnt} counts per 0.2 s = {rpm:,} rpm"
        parts.append(f'<g class="c-hit" tabindex="0" data-tip="{tip}">'
                     f'<circle class="c-pt c-s1-fill" cx="{X(v):.1f}" cy="{Y(rpm):.1f}" r="5.5"/>'
                     f'<circle cx="{X(v):.1f}" cy="{Y(rpm):.1f}" r="16" fill="transparent"/></g>')
    parts.append("</svg>")
    write("motor-rpm.svg", "".join(parts))
    return dict(slope=m, intercept=c, r2=r2)


# ---------------------------------------------------------------------------
# 3. Cam: spring force, effective lever arm and torque across the stroke
#    Source: CAM_CLOCKWISE_DXF_EXPORT_VERIFICATION.json (Aug 2026)
#    a + b q = spring force, q(theta) from a q + b q^2/2 = K theta
# ---------------------------------------------------------------------------
LBF = 4.4482216152605
INCH = 0.0254


def cam_model():
    a, b, z = 37.55, 92.9, 0.75          # lbf, lbf/in, in
    M = math.radians(150)
    K = (a * z + 0.5 * b * z * z) / M    # lbf*in
    return a, b, z, M, K


def chart_cam():
    a, b, z, M, K = cam_model()

    def q(th):
        return (-a + math.sqrt(a * a + 2 * b * K * th)) / b

    W = 760
    ml, mr = 70, 150
    pw = W - ml - mr
    panel_h, gap, mt = 96, 34, 18
    panels = [
        ("Spring force", "N", 0, 500, [0, 250, 500], lambda th: (a + b * q(th)) * LBF),
        ("Lever arm, dq/dθ", "mm", 0, 16, [0, 8, 16], lambda th: K / (a + b * q(th)) * INCH * 1000),
        ("Torque at the axle", "N·m", 0, 3, [0, 1.5, 3], lambda th: (a + b * q(th)) * (K / (a + b * q(th))) * 0.1129848290),
    ]
    H = mt + 3 * panel_h + 2 * gap + 52

    def X(deg):
        return ml + deg / 150 * pw

    parts = [
        f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="cam-t cam-d" class="chart-svg">'
        '<title id="cam-t">How the cam holds torque constant</title>'
        '<desc id="cam-d">Over the 150 degree stroke the spring force rises from about 167 to 477 newtons while '
        'the cam reduces the effective lever arm from about 14 to 4.9 millimetres per radian, so the product, '
        'the torque at the axle, stays at 2.34 newton metres.</desc>'
    ]
    for i, (name, unit, lo, hi, ticks, f) in enumerate(panels):
        top = mt + i * (panel_h + gap)

        def Y(v, top=top, lo=lo, hi=hi):
            return top + (1 - (v - lo) / (hi - lo)) * panel_h

        for t in ticks:
            parts.append(f'<line class="c-grid" x1="{ml}" x2="{ml + pw}" y1="{Y(t):.1f}" y2="{Y(t):.1f}"/>')
            parts.append(f'<text class="c-tick" x="{ml - 10}" y="{Y(t) + 4:.1f}" text-anchor="end">{fmt(t)}</text>')
        pts = []
        for k in range(0, 151):
            th = math.radians(k)
            pts.append(f"{X(k):.1f},{Y(f(th)):.1f}")
        cls = "c-s1" if i == 2 else "c-s2"
        parts.append(f'<path class="c-line {cls}" d="M{" L".join(pts)}"/>')
        v0, v1 = f(0.0), f(M)
        parts.append(f'<text class="c-lab" x="{ml + pw + 12}" y="{top + 16}">{name}</text>')
        parts.append(f'<text class="c-ann" x="{ml + pw + 12}" y="{top + 34}">{unit}</text>')
        if i == 2:
            parts.append(f'<text class="c-val" x="{X(75):.1f}" y="{Y(v0) - 10:.1f}" text-anchor="middle">{v0:.2f} N·m across the whole stroke</text>')
        else:
            parts.append(f'<text class="c-val" x="{X(0) + 6:.1f}" y="{Y(v0) + (16 if i == 0 else -8):.1f}">{v0:.0f}' if i == 0 else
                         f'<text class="c-val" x="{X(0) + 6:.1f}" y="{Y(v0) - 8:.1f}">{v0:.1f}')
            parts[-1] += "</text>"
            parts.append(f'<text class="c-val" x="{X(150) - 6:.1f}" y="{Y(v1) + (-8 if i == 0 else 16):.1f}" text-anchor="end">'
                         + (f"{v1:.0f}" if i == 0 else f"{v1:.1f}") + "</text>")
        # hit bands every 10 degrees
        for k in range(0, 151, 10):
            th = math.radians(k)
            F = (a + b * q(th)) * LBF
            arm = K / (a + b * q(th)) * INCH * 1000
            tip = f"θ = {k}°: force {F:.0f} N, lever arm {arm:.1f} mm, torque {F * arm / 1000:.2f} N·m"
            parts.append(f'<rect class="c-band" tabindex="-1" data-tip="{tip}" x="{X(k) - pw / 30:.1f}" y="{top}" width="{pw / 15:.1f}" height="{panel_h}" fill="transparent"/>')
    base = mt + 3 * panel_h + 2 * gap
    parts.append(f'<line class="c-axis" x1="{ml}" x2="{ml + pw}" y1="{base:.1f}" y2="{base:.1f}"/>')
    for d in range(0, 151, 30):
        parts.append(f'<line class="c-axis" x1="{X(d):.1f}" x2="{X(d):.1f}" y1="{base:.1f}" y2="{base + 6:.1f}"/>')
        parts.append(f'<text class="c-tick" x="{X(d):.1f}" y="{base + 22:.1f}" text-anchor="middle">{d}°</text>')
    parts.append(f'<text class="c-title" x="{ml + pw / 2:.1f}" y="{H - 8}" text-anchor="middle">Cam rotation, θ</text>')
    parts.append("</svg>")
    write("cam-torque.svg", "".join(parts))
    return dict(K_Nm=K * 0.1129848290, F0=a * LBF, F1=(a + b * z) * LBF)


def cam_data_json():
    """Data for the interactive cam figure (all lengths in mm, angles in deg)."""
    a, b, z, M, K = cam_model()
    prof = json.load(open(os.path.join(HERE, "cam_profile_theta0_mm.json")))
    data = {
        "profile": prof,              # closed cam contour at theta = 0 (mm), axle at origin
        "roller_r": 22.4625,
        "roller_x0": 63.5,
        "a_lbf": a, "b_lbf_in": b, "z_in": z, "stroke_deg": 150,
        "K_lbf_in": K,
    }
    path = os.path.normpath(os.path.join(HERE, "..", "..", "src", "_data", "cam.json"))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    print("wrote", path)


# ---------------------------------------------------------------------------
# 4. Hamstring: knee-flexion torque profile the machine should reproduce
#    Source: Hamstring Machine Calculations/Overview_MAINSHEET.xlsx,
#    "Leg Torque Input Profile" (force at the ankle x 508 mm calf length)
# ---------------------------------------------------------------------------
HAMSTRING = [(0, 128.016), (10, 109.728), (20, 117.856), (30, 119.888), (40, 94.488),
             (50, 98.552), (60, 96.3168), (70, 72.136), (80, 72.136), (90, 55.88),
             (100, 32.512)]


def chart_hamstring():
    W, H = 640, 360
    ml, mr, mt, mb = 62, 22, 16, 58
    pw, ph = W - ml - mr, H - mt - mb
    ymax = 150

    def X(deg):
        return ml + deg / 100 * pw

    def Y(v):
        return mt + (1 - v / ymax) * ph

    parts = [
        f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="ham-t ham-d" class="chart-svg">'
        '<title id="ham-t">Hamstring torque across knee flexion</title>'
        '<desc id="ham-d">Torque about the knee at 10 degree steps from 0 degrees, leg straight, to 100 degrees. '
        'It is highest near a straight leg, 128 newton metres at 0 degrees, stays near 95 to 120 between '
        '10 and 60 degrees, then falls to 33 newton metres at 100 degrees.</desc>'
    ]
    for t in (0, 50, 100, 150):
        cls = "c-axis" if t == 0 else "c-grid"
        parts.append(f'<line class="{cls}" x1="{ml}" x2="{ml + pw}" y1="{Y(t):.1f}" y2="{Y(t):.1f}"/>')
        parts.append(f'<text class="c-tick" x="{ml - 10}" y="{Y(t) + 4:.1f}" text-anchor="end">{t}</text>')
    for d in range(0, 101, 20):
        parts.append(f'<line class="c-axis" x1="{X(d):.1f}" x2="{X(d):.1f}" y1="{Y(0):.1f}" y2="{Y(0) + 6:.1f}"/>')
        parts.append(f'<text class="c-tick" x="{X(d):.1f}" y="{Y(0) + 22:.1f}" text-anchor="middle">{d}°</text>')
    parts.append(f'<text class="c-title" x="{ml + pw / 2:.1f}" y="{H - 6}" text-anchor="middle">'
                 'Knee flexion angle (0° = leg straight)</text>')
    parts.append(f'<text class="c-title" transform="translate(16 {mt + ph / 2:.1f}) rotate(-90)" '
                 'text-anchor="middle">Torque (N·m)</text>')
    pts = " L".join(f"{X(d):.1f},{Y(v):.1f}" for d, v in HAMSTRING)
    parts.append(f'<path class="c-line c-s1" d="M{pts}"/>')
    for d, v in HAMSTRING:
        parts.append(f'<g><title>{d}°: {v:.0f} N·m</title>'
                     f'<circle class="c-s1-fill c-pt" cx="{X(d):.1f}" cy="{Y(v):.1f}" r="4.5"/>'
                     f'<circle cx="{X(d):.1f}" cy="{Y(v):.1f}" r="14" fill="transparent"/></g>')
    d0, v0 = HAMSTRING[0]
    d1, v1 = HAMSTRING[-1]
    parts.append(f'<text class="c-val" x="{X(d0) + 8:.1f}" y="{Y(v0) - 10:.1f}">{v0:.0f} N·m</text>')
    parts.append(f'<text class="c-val" x="{X(d1) - 10:.1f}" y="{Y(v1) + 22:.1f}" text-anchor="end">{v1:.0f} N·m</text>')
    parts.append("</svg>")
    write("hamstring-torque.svg", "".join(parts))


# ---------------------------------------------------------------------------
# 5. Cam result: spring force rises, torque at the axle does not
#    Same model as chart 3 (Logan's design script, Aug 2026)
# ---------------------------------------------------------------------------
def chart_cam_result():
    a, b, z, M, K = cam_model()
    NM = 0.1129848290276167

    def q(th):
        return (-a + math.sqrt(a * a + 2 * b * K * th)) / b

    W = 640
    ml, mr = 62, 22
    pw = W - ml - mr
    panel_h, gap, mt = 104, 66, 30
    panels = [
        ("Spring force (N)", 0, 500, [0, 250, 500], "c-s2",
         lambda th: (a + b * q(th)) * LBF, "{:.0f} N"),
        ("Torque at the axle (N·m)", 0, 3, [0, 1.5, 3], "c-s1",
         lambda th: K * NM, "{:.2f} N·m"),
    ]
    H = mt + 2 * panel_h + gap + 50

    def X(deg):
        return ml + deg / 150 * pw

    parts = [
        f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="camr-t camr-d" class="chart-svg">'
        '<title id="camr-t">Spring force and torque at the axle across the cam stroke</title>'
        '<desc id="camr-d">From the design model. Over 150 degrees of cam rotation the spring force rises from '
        '167 to 477 newtons, while the torque needed to turn the cam stays at 2.34 newton metres.</desc>'
    ]
    for i, (name, lo, hi, ticks, cls, f, vf) in enumerate(panels):
        top = mt + i * (panel_h + gap)

        def Y(v, top=top, lo=lo, hi=hi):
            return top + (1 - (v - lo) / (hi - lo)) * panel_h

        parts.append(f'<text class="c-lab" x="{ml}" y="{top - 14}">{name}</text>')
        for t in ticks:
            c = "c-axis" if t == lo else "c-grid"
            parts.append(f'<line class="{c}" x1="{ml}" x2="{ml + pw}" y1="{Y(t):.1f}" y2="{Y(t):.1f}"/>')
            parts.append(f'<text class="c-tick" x="{ml - 10}" y="{Y(t) + 4:.1f}" text-anchor="end">{fmt(t)}</text>')
        pts = " L".join(f"{X(k):.1f},{Y(f(math.radians(k))):.1f}" for k in range(0, 151))
        parts.append(f'<path class="c-line {cls}" d="M{pts}"/>')
        v0, v1 = f(0.0), f(M)
        if i == 0:
            parts.append(f'<text class="c-val" x="{X(0) + 6:.1f}" y="{Y(v0) + 20:.1f}">{vf.format(v0)}</text>')
            parts.append(f'<text class="c-val" x="{X(150):.1f}" y="{Y(v1) + 20:.1f}" text-anchor="end">{vf.format(v1)}</text>')
        else:
            parts.append(f'<text class="c-val" x="{X(75):.1f}" y="{Y(v0) - 10:.1f}" text-anchor="middle">'
                         f'{vf.format(v0)} across the whole stroke</text>')
        for k in range(0, 151, 10):
            v = f(math.radians(k))
            parts.append(f'<g><title>{k}°: {vf.format(v)}</title><rect x="{X(k) - pw / 30:.1f}" y="{top}" '
                         f'width="{pw / 15:.1f}" height="{panel_h}" fill="transparent"/></g>')
        for d in range(0, 151, 30):
            parts.append(f'<line class="c-axis" x1="{X(d):.1f}" x2="{X(d):.1f}" y1="{Y(lo):.1f}" y2="{Y(lo) + 5:.1f}"/>')
            if i == 1:
                parts.append(f'<text class="c-tick" x="{X(d):.1f}" y="{Y(lo) + 21:.1f}" text-anchor="middle">{d}°</text>')
    parts.append(f'<text class="c-title" x="{ml + pw / 2:.1f}" y="{H - 6}" text-anchor="middle">Cam rotation</text>')
    parts.append("</svg>")
    write("cam-result.svg", "".join(parts))


if __name__ == "__main__":
    print(chart_a4_inertia())
    print(chart_a4_accel_bars())
    print(chart_motor_rpm())
    print(chart_cam())
    chart_hamstring()
    chart_cam_result()
    cam_data_json()
