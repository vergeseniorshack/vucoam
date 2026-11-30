# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "outputs"
FIG = BASE / "figures"
FIG.mkdir(exist_ok=True)

# ১. ডেটা লোড
disp = np.loadtxt(OUT / "MgO.freq.gp")              # col 0: q-path, col 1-6: freq (cm^-1)
dos = np.loadtxt(OUT / "MgO.phdos", comments="#")   # col 0: freq (cm^-1), col 1: Total, col 2: Mg, col 3: O

# ২. MgO_matdyn_disp.in অনুযায়ী হাই-সিমেট্রি পয়েন্টের ইনডেক্স
tick_indices = [0, 40, 60, 75, 115, 150, 175, 190, 220, 245]
tick_labels = [r"$\Gamma$", "X", "W", "K", r"$\Gamma$", "L", "U", "W", "L", "K"]

if tick_indices[-1] >= len(disp):
    raise ValueError(
        f"MgO.freq.gp-এ {len(disp)}টি রো আছে, কিন্তু {tick_indices[-1] + 1}টি প্রত্যাশিত।"
    )

q_dist = disp[:, 0]
freqs_cm = disp[:, 1:]
tick_pos = [q_dist[i] for i in tick_indices]

# ৩. প্লট সেটআপ
cm_to_thz = 1.0 / 33.35641
y_max_cm = max(np.max(freqs_cm), 700.0) * 1.06
y_min_cm = min(np.min(freqs_cm), 0.0) - 20.0

fig, (ax1, ax2) = plt.subplots(
    1, 2, figsize=(10.5, 5.2),
    gridspec_kw={"width_ratios": [3.2, 1.1]},
    sharey=True,
)
fig.subplots_adjust(wspace=0.08)

# বাম প্যানেল: ফনন ডিসপারশন
for band in range(freqs_cm.shape[1]):
    ax1.plot(q_dist, freqs_cm[:, band], color="#1f4e79", lw=1.6)

ax1.axhline(0.0, color="gray", ls="--", lw=0.8)
for x in tick_pos[1:-1]:
    ax1.axvline(x, color="lightgray", ls="-", lw=0.8, zorder=0)

ax1.set_xlim(q_dist[0], q_dist[-1])
ax1.set_ylim(y_min_cm, y_max_cm)
ax1.set_xticks(tick_pos)
ax1.set_xticklabels(tick_labels, fontsize=11)
ax1.set_ylabel(r"Frequency ($\mathrm{cm}^{-1}$)", fontsize=12)
ax1.set_title("MgO Phonon Dispersion (4×4×4 q-grid, PBE)", fontsize=12, pad=10)
ax1.tick_params(axis="both", direction="in", top=True, right=False)

# ডান প্যানেল: Total DOS ও Mg/O PDOS
w_cm = dos[:, 0]
ax2.plot(dos[:, 1], w_cm, color="black", lw=1.5, label="Total")
ax2.fill_betweenx(w_cm, 0.0, dos[:, 1], color="lightgray", alpha=0.35)
if dos.shape[1] >= 4:
    ax2.plot(dos[:, 2], w_cm, color="#d95f02", lw=1.2, ls="--", label="Mg")
    ax2.plot(dos[:, 3], w_cm, color="#1b9e77", lw=1.2, ls="-.", label="O")

ax2.axhline(0.0, color="gray", ls="--", lw=0.8)
ax2.set_xlim(left=0.0)
ax2.set_xlabel(r"DOS (states / $\mathrm{cm}^{-1}$)", fontsize=11)
ax2.set_title("DOS & PDOS", fontsize=12, pad=10)
ax2.legend(frameon=False, fontsize=9, loc="upper right")
ax2.tick_params(axis="both", direction="in", top=True, right=False)

# ডান পাশে THz অক্ষ
secax = ax2.secondary_yaxis(
    "right",
    functions=(lambda c: c * cm_to_thz, lambda t: t / cm_to_thz),
)
secax.set_ylabel("Frequency (THz)", fontsize=12)
secax.tick_params(direction="in")

plt.savefig(FIG / "MgO_phonon_dispersion_dos.png", dpi=300, bbox_inches="tight")
