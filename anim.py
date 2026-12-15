"""
anim.py
====================
A visual companion to scissor_production_line.py.

Shows the line as an animated conveyor:
  - Components are spawned at "Maker" stations and roll right.
  - At QC, defective parts fall off the belt; good ones land in their bin.
  - When all four bins have at least one part, four components travel
    diagonally into the Assembly station.
  - A finished scissor leaves Assembly and rides through Final QC and
    Packaging into the Shipped tray.
  - Live counters at the bottom track makes / rejects / shipped.

Run:
    python anim.py
The script writes scissor_production_line.gif next to itself.
"""

import random
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon
from matplotlib.transforms import Affine2D
import matplotlib.pyplot as plt

random.seed(42)

# ---------------------------------------------------------------------------
# Layout constants - one source of truth for where every station lives.
# ---------------------------------------------------------------------------
COMPONENT_TYPES = ["upper_blade", "lower_blade", "pivot_bolt", "rubber_grip"]
COLORS = {"upper_blade": "#8ecae6", "lower_blade": "#4895c4",
          "pivot_bolt": "#d4a94f", "rubber_grip": "#e07a5f"}

X_MAKER, X_QC, X_BIN          = 1.5, 3.5, 5.5
X_ASSEMBLY, X_FINAL_QC        = 8.0, 10.0
X_PACKAGING, X_SHIPPED        = 12.0, 14.0
LANE_Y = {"upper_blade": 8.0, "lower_blade": 5.8, "pivot_bolt": 3.6, "rubber_grip": 1.4}
LINE_Y  = 5.0
SPEED  = 0.13           # x units per frame
TOTAL_FRAMES = 260

# ---------------------------------------------------------------------------
# Figure setup - everything drawn here is static background.
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(12, 5.5), dpi=80)
ax.set_xlim(0, 15.5)
ax.set_ylim(-1, 10)
ax.set_aspect("equal")
ax.axis("off")
fig.patch.set_facecolor("#f7f9fc")

ax.text(7.75, 9.5, "Scissor Production Line",
        ha="center", fontsize=18, weight="bold", color="#222")


def draw_blade(x, y, color, flip=1, angle=0.0, size=1.0, z=5, grip=False):
    """One-piece blade: pointed edge, shank and finger hole. Pivot at (x, y)."""
    t = Affine2D().scale(size, size * flip).rotate_deg(angle).translate(x, y) + ax.transData
    blade = Polygon([(-0.08, -0.07), (0.5, 0.0), (-0.08, 0.07), (-0.24, -0.1)],
                    facecolor=color, edgecolor="#222", transform=t, zorder=z)
    ring = Ellipse((-0.34, -0.15), 0.26, 0.2, fill=False,
                   edgecolor=COLORS["rubber_grip"] if grip else color,
                   linewidth=(6 if grip else 3.5) * size, transform=t, zorder=z)
    return [ax.add_patch(blade), ax.add_patch(ring)]


def draw_part(kind, x, y, size=1.0, z=5):
    """Draw a blade, a slotted pivot bolt, or a whole scissor."""
    def bolt(r):
        head = Circle((x, y), r, facecolor=COLORS["pivot_bolt"],
                      edgecolor="#222", zorder=z + 1)
        slot = plt.Line2D([x - r * 0.7, x + r * 0.7], [y, y], color="#222",
                          linewidth=1.2 * size, zorder=z + 2)
        return [ax.add_patch(head), ax.add_line(slot)]

    if kind == "pivot_bolt":
        return bolt(0.16 * size)
    if kind == "rubber_grip":
        t = Affine2D().scale(size, size).translate(x, y) + ax.transData
        ring = Ellipse((0, 0), 0.34, 0.24, fill=False, edgecolor=COLORS[kind],
                       linewidth=6 * size, transform=t, zorder=z)
        return [ax.add_patch(ring)]
    if kind == "upper_blade":
        return draw_blade(x, y, COLORS[kind], 1, 0, size, z)
    if kind == "lower_blade":
        return draw_blade(x, y, COLORS[kind], -1, 0, size, z)
    return (draw_blade(x, y, COLORS["lower_blade"], -1, -18, size, z, True)
            + draw_blade(x, y, COLORS["upper_blade"], 1, 18, size, z, True)
            + bolt(0.06 * size))


def draw_station(x, y, w, h, label, color):
    box = FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.04",
        facecolor=color, edgecolor="#333", linewidth=1.2, zorder=2,
    )
    ax.add_patch(box)
    ax.text(x, y, label, ha="center", va="center",
            fontsize=8.5, weight="bold", zorder=3)


# Component lanes
MAKER_LABELS = {"upper_blade": "Forge\nupper blade",
                "lower_blade": "Forge\nlower blade",
                "pivot_bolt": "Turn\npivot bolt",
                "rubber_grip": "Mold\nrubber grip"}
for ct in COMPONENT_TYPES:
    y = LANE_Y[ct]
    draw_station(X_MAKER, y, 1.3, 0.9, MAKER_LABELS[ct], "#fff3cd")
    draw_station(X_QC,    y, 1.0, 0.9, "QC",          "#cce5ff")
    draw_station(X_BIN,   y, 1.0, 0.9, "Bin",         "#fffacd")
    ax.plot([X_MAKER + 0.65, X_BIN - 0.5], [y, y],
            color="#bbb", linewidth=1, zorder=1)
    ax.plot([X_BIN + 0.5, X_ASSEMBLY - 0.9], [y, LINE_Y],
            color="#bbb", linewidth=1, zorder=1)

# Downstream
draw_station(X_ASSEMBLY,   LINE_Y, 1.8, 5.0, "Assembly", "#ffe4e1")
draw_station(X_FINAL_QC,   LINE_Y, 1.2, 0.9, "Final\nQC", "#cce5ff")
draw_station(X_PACKAGING,  LINE_Y, 1.2, 0.9, "Pack",     "#d4edda")
draw_station(X_SHIPPED,    LINE_Y, 1.5, 6.0, "Shipped",  "#e8f5e9")

ax.plot([X_ASSEMBLY + 0.9, X_FINAL_QC - 0.6], [LINE_Y, LINE_Y],
        color="#bbb", linewidth=1, zorder=1)
ax.plot([X_FINAL_QC + 0.6, X_PACKAGING - 0.6], [LINE_Y, LINE_Y],
        color="#bbb", linewidth=1, zorder=1)
ax.plot([X_PACKAGING + 0.6, X_SHIPPED - 0.75], [LINE_Y, LINE_Y],
        color="#bbb", linewidth=1, zorder=1)

# Live text overlays
counter_text = ax.text(7.75, -0.55, "", ha="center", fontsize=11, weight="bold")
bin_labels   = {ct: ax.text(X_BIN, LANE_Y[ct] - 0.6, "",
                            ha="center", fontsize=8, weight="bold")
                for ct in COMPONENT_TYPES}

# ---------------------------------------------------------------------------
# Simulation state - mutated each frame.
# ---------------------------------------------------------------------------
items: list[dict] = []                            # things currently moving
bins  = {ct: 0 for ct in COMPONENT_TYPES}         # parts queued for assembly
spawn_timers = {ct: random.randint(0, 15) for ct in COMPONENT_TYPES}
arrivals_at_assembly = 0
counters = {
    "made":     {ct: 0 for ct in COMPONENT_TYPES},
    "rejected": 0,
    "shipped":  0,
}

# Per-frame artists (cleared each tick)
frame_artists: list = []
shipped_art: list  = []


def step_components(to_remove):
    """Move every component one tick along its path."""
    global arrivals_at_assembly
    for it in items:
        if it["kind"] != "component":
            continue
        stage = it["stage"]
        if stage == "to_qc":
            it["x"] += SPEED
            if it["x"] >= X_QC:
                it["stage"] = "falling" if it["defective"] else "to_bin"
        elif stage == "to_bin":
            it["x"] += SPEED
            if it["x"] >= X_BIN:
                bins[it["type"]] += 1
                to_remove.append(it)
        elif stage == "falling":
            it["y"] -= SPEED * 1.4
            if it["y"] < -0.5:
                counters["rejected"] += 1
                to_remove.append(it)
        elif stage == "to_assembly":
            tx, ty = X_ASSEMBLY - 0.5, LINE_Y
            dx, dy = tx - it["x"], ty - it["y"]
            dist = (dx * dx + dy * dy) ** 0.5
            if dist < SPEED:
                arrivals_at_assembly += 1
                to_remove.append(it)
            else:
                it["x"] += SPEED * dx / dist
                it["y"] += SPEED * dy / dist


def step_scissors(to_remove):
    """Advance assembled scissors through final QC, packaging, and shipping."""
    next_stage = {
        "to_final_qc":  ("to_packaging", X_FINAL_QC),
        "to_packaging": ("to_shipped",   X_PACKAGING),
        "to_shipped":   ("done",         X_SHIPPED),
    }
    for it in items:
        if it["kind"] != "scissor":
            continue
        stage = it["stage"]
        nxt, target = next_stage[stage]
        it["x"] += SPEED
        if it["x"] >= target:
            if stage == "to_final_qc" and it.get("defective"):
                counters["rejected"] += 1
                to_remove.append(it)
            elif nxt == "done":
                counters["shipped"] += 1
                idx = counters["shipped"] - 1
                col, row = idx % 2, idx // 2
                shipped_art.extend(draw_part("scissor", X_SHIPPED - 0.3 + col * 0.65,
                          LINE_Y - 2.4 + row * 0.6, size=0.6, z=4))
                to_remove.append(it)
            else:
                it["stage"] = nxt


def maybe_spawn_components():
    """Each maker emits a part on its own random schedule."""
    for ct in COMPONENT_TYPES:
        spawn_timers[ct] -= 1
        if spawn_timers[ct] <= 0:
            counters["made"][ct] += 1
            items.append({
                "type": ct, "kind": "component",
                "x": X_MAKER, "y": LANE_Y[ct],
                "defective": random.random() < 0.05,
                "stage": "to_qc",
            })
            spawn_timers[ct] = random.randint(22, 38)


def maybe_dispatch_assembly(frame):
    """If every bin has stock, send one of each toward Assembly."""
    in_flight = sum(1 for i in items
                    if i["kind"] == "component" and i["stage"] == "to_assembly")
    ready = all(bins[ct] >= 1 for ct in COMPONENT_TYPES)
    if in_flight == 0 and ready and frame % 12 == 0:
        for ct in COMPONENT_TYPES:
            bins[ct] -= 1
            items.append({
                "type": ct, "kind": "component",
                "x": X_BIN, "y": LANE_Y[ct],
                "defective": False,
                "stage": "to_assembly",
            })


def maybe_emit_scissor():
    """When 4 components have docked at Assembly, spit out a scissor."""
    global arrivals_at_assembly
    if arrivals_at_assembly >= 4:
        arrivals_at_assembly -= 4
        items.append({
            "type": "scissor", "kind": "scissor",
            "x": X_ASSEMBLY + 0.5, "y": LINE_Y,
            "defective": random.random() < 0.02,
            "stage": "to_final_qc",
        })


def render_dynamic():
    """Draw circles for everything currently in motion + bin stacks."""
    for it in items:
        # Parts sit just above the belt line so the shapes stay readable.
        size = 1.4 if it["kind"] == "scissor" else 1.1
        frame_artists.extend(draw_part(it["type"], it["x"], it["y"], size))

    for ct in COMPONENT_TYPES:
        for i in range(min(bins[ct], 4)):
            cx = X_BIN - 0.22 + (i % 2) * 0.45
            cy = LANE_Y[ct] - 0.2 + (i // 2) * 0.35
            frame_artists.extend(draw_part(ct, cx, cy, size=0.5, z=3))
        bin_labels[ct].set_text(f"x{bins[ct]}" if bins[ct] else "")


def update(frame):
    """One animation tick."""
    for a in frame_artists:
        a.remove()
    frame_artists.clear()

    maybe_spawn_components()
    to_remove: list = []
    step_components(to_remove)
    step_scissors(to_remove)
    for it in to_remove:
        if it in items:
            items.remove(it)

    maybe_dispatch_assembly(frame)
    maybe_emit_scissor()
    render_dynamic()

    m = counters["made"]
    counter_text.set_text(
        f"Made:  upper blades {m['upper_blade']}   lower blades {m['lower_blade']}   "
        f"pivot bolts {m['pivot_bolt']}   rubber grips {m['rubber_grip']}     "
        f"Rejected: {counters['rejected']}        Shipped: {counters['shipped']}"
    )
    return [counter_text] + list(bin_labels.values()) + frame_artists + shipped_art


# ---------------------------------------------------------------------------
# Build the animation and save as GIF.
# ---------------------------------------------------------------------------
ani = FuncAnimation(fig, update, frames=TOTAL_FRAMES, interval=50, blit=False)

if __name__ == "__main__":
    out = "scissor_production_line.gif"
    ani.save(out, writer=PillowWriter(fps=20))
    print(f"Saved animation to {out}")