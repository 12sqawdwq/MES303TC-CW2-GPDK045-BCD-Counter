# GPDK045 Full-Custom CMOS Design: Standard Cells to a 4-Row Bit-Slice Synchronous BCD Counter

> **MES303TC Integrated Circuits: Concepts and Design (Assignment 2)** · XJTLU School of CHIPS · Semester 1, 2026/27  
> **Author:** Ziyu Zhao (`2362409`) · **Upstream Course Repository:** [MES303-Integrated-Circuits-Concepts-and-Design](https://github.com/12sqawdwq/MES303-Integrated-Circuits-Concepts-and-Design)

[![Process](https://img.shields.io/badge/Process-GPDK045%2045nm-blue)](#3-environment--pdk-setup)
[![EDA](https://img.shields.io/badge/EDA-Cadence%20Virtuoso%20IC23.1-informational)](#3-environment--pdk-setup)
[![DRC/LVS](https://img.shields.io/badge/PVS%20DRC%2FLVS-0%20Errors%20%7C%20MATCH-brightgreen)](#2-key-experimental-results)
[![Report](https://img.shields.io/badge/Final%20Report-40%20pp.%20GPDK045%20PDF-orange)](deliverables/ZiyuZhao_2362409_MES303TC_Assignment2_GPDK045.pdf)

A complete, reproducible full-custom digital IC design project in the **45 nm GPDK045** technology—taking a symmetric CMOS inverter and buffer, a two-input NAND gate, a five-stage pulse transition detector (PTD), a race-free JK flip-flop, and a **synchronous BCD counter** through the full **Schematic → Layout → PVS DRC/LVS → Quantus RC Extraction → Spectre Post-Layout Verification** flow, culminating in a **4-row mirrored bit-slice floorplan** that eliminates `Q0`–clock crosstalk (`147 → 1.3 mV`, **−99%**) and improves post-layout speed by **+10%** (`445 → 404 ps`, `2.47 GHz`).

📄 **Compiled Final Report (Pure GPDK045, 24 main pages + 16 appendix pages):** [ZiyuZhao_2362409_MES303TC_Assignment2_GPDK045.pdf](deliverables/ZiyuZhao_2362409_MES303TC_Assignment2_GPDK045.pdf)

---

## 1. Engineering Scope & Design Hierarchy

Every higher-level block strictly reuses the verified leaf cells of earlier tasks without modifying any transistor or schematic across layout iterations:

| Stage | Circuit Blocks | Key Design & Verification Goals |
|---|---|---|
| **Task 1** | Unit CMOS Inverter (`Wn=240 nm`, `Wp=450 nm`) & 2-Stage Buffer (`1×–4×`) | Equal-delay sizing (`52.1 / 51.7 ps` schematic), post-layout symmetry sweep (`Wp=360 nm` cuts skew from `11.05 → 0.61 ps`), VTC & noise margins, full DRC/LVS/PEX |
| **Task 2** | `NAND2` (`Wn=480 nm`, `Wp=450 nm`), 5-Stage `PTD`, Pulse-Triggered `JKFF` | Logical effort sizing (`g=4/3`), 3/5/7-stage pulse width selection, ideal-pulse race-around window sweep (`113 ps` pre / `207 ps` post), 10-edge functional & toggle verification |
| **Task 3** | Synchronous BCD Counter (`0000 → 1001 → 0000`) | Gray-ordered K-map synthesis (`3× NAND2 + 3× INV`), exhaustive 16-state & ≤2-clock illegal-state recovery (`1010–1111`), **Single-row Baseline vs. 4-Row Bit-Slice** post-layout comparison |

![4-Row Bit-Slice BCD Counter Layout in Cadence Virtuoso](figures/task3/bcd_4row_layout.png)
*Figure: Final 4-row mirrored bit-slice synchronous BCD counter (`20.4 × 12.8 µm`, aspect ratio `1.59:1`, PVS DRC = 0 errors, LVS = MATCH, Quantus `qrc/typical`).*

---

## 2. Key Experimental Results

### 2.1 System-Level Hierarchy Summary (`tt`, `1.1 V`, `25 °C`, `10 fF` load)

| Block | Area (µm²) | Theory (ps) | Schematic (ps) | Post-layout (ps) | Power @ 100 MHz (µW, Sch → Post) |
|---|---:|---:|---:|---:|---:|
| Unit Inverter ($t_{pd}$, $W_p=450\text{ nm}$) | 5.12 *(2.56 compact)* | 46.0 | 51.9 | 55.1 | 1.28 → 1.32 (+3.0%) |
| NAND2 (worst-case $t_{pd}$, pin B) | 3.84 | 47.6 | 55.2 | 59.2 | 1.39 → 1.44 (+4.1%) |
| Buffer (`1×–4×`, $t_{pd}$) | 5.76 | 24.7 | 38.8 | 48.7 | 1.77 → 2.02 (+13.7%) |
| JK Flip-Flop ($t_{cq}$, $Q$ rising) | 52.5 | 92.3 | 138 | 241 | 3.57 → 5.87 (+64.4%) |
| BCD Counter — **Single-row baseline** ($T_{\min}$) | 229.1 (`22.4:1`) | 131.3 | 206 | 445 (`2.25 GHz`) | 8.41 → 16.35 (+94.4%) |
| BCD Counter — **4-Row bit-slice** ($T_{\min}$) | 261.1 (`1.59:1`) | 131.3 | 206 | **404 (`2.47 GHz`)** | 8.41 → **15.96** (−2.4% vs. 1-row) |

### 2.2 Floorplan Optimisation: Single-Row Baseline vs. 4-Row Bit-Slice

Holding the `BCD` schematic and every leaf-cell layout (`JKFF`, `NAND2`, compact `INV`) completely unchanged:

| Metric | Single-Row Baseline | 4-Row Bit-Slice | Improvement |
|---|---:|---:|---:|
| Footprint / Aspect Ratio | `71.6 × 3.2 µm` (`22.4 : 1`) | `20.4 × 12.8 µm` (`1.59 : 1`) | Compact rectangular macro |
| New top-level `CLK` wire | `55.2 µm` (M3 bus) | **`1.2 µm`** (M2 vertical bridges) | **−98%** |
| Top-level signal wire total | `183.4 µm` | **`116.0 µm`** | **−37%** |
| `Q0` total capacitance / `Q0`–`CLK` coupling | `12.03 fF` / `3.87 fF` | **`6.34 fF` / `0.00 fF`** | **−47% / Eliminated** |
| `Q0` clock-edge crosstalk spike | `147 mV` | **`1.3 mV`** | **−99%** |
| 4-FF clock skew | `0.26 ps` | **`0.03 ps`** | **−88%** |
| Minimum passing period / $f_{\max}$ | `445 ps` / `2.25 GHz` | **`404 ps` / `2.47 GHz`** | **−9.2% / +10%** |
| 100 MHz power / Energy per count | `16.35 µW` / `163.6 fJ` | **`15.96 µW` / `159.6 fJ`** | **−2.4%** |

### 2.3 Multi-Panel Analytical & Waveform Comparisons

![Hierarchy Timing and Power Decomposition](figures/showcase/nature_summary.png)
*System-level delay/period scaling across theory, schematic, 1-row and 4-row post-layout (left), and 100 MHz power decomposition into external load switching ($P_{\mathrm{load}}$) vs. internal/parasitic dissipation (right; DC static leakage `< 3.3 nW`, `< 0.05%`).*

![Cross-Hierarchy Pre-Layout vs Post-Layout Transients](figures/showcase/nature_waveforms.png)
*Cross-hierarchy schematic vs. post-layout waveforms: (a) Task 1 buffer rising edge, (b) Task 2 JKFF clock-to-$Q$, (c) Task 3 BCD $Q_0$ transition (1-row vs. 4-row), and (d) zoomed `Q0` clock-edge crosstalk suppression (`147 mV → 1.3 mV`).*

![Energy-Delay Pareto Frontier](figures/showcase/nature_pareto.png)
*Energy–delay Pareto trade-off space: (a) two-stage buffer taper sweep showing the analytical Pareto frontier ($k \le 4.13$) and EDP knee ($1\times\text{–}3\times$), and (b) BCD counter operating points showing strict $E$–$D$ Pareto dominance of the 4-row bit-slice over the single-row layout.*

---

## 3. Environment & PDK Setup

### 3.1 Cadence Server Toolchain (Verified Versions)
Full setup instructions and extracted device parameters are documented in **[gpdk045.md](gpdk045.md)**:
- **Cadence Virtuoso**: `IC23.1-64b.ISR17.40` (OA schematics, symbols, batch SKILL layouts)
- **Spectre**: `23.1.0.802.isr17` (DC, VTC, transient, and operating-point leakage)
- **PVS**: `23.1` (DRC `pvlDRC.rul` & LVS `pvlLVS.rul`)
- **Quantus**: `23.1` (`qrc/typical`, coupled RC extraction)
- **PDK**: `GPDK045 v6.0` (`nmos1v` / `pmos1v`, `L_min = 45 nm`, `W_min = 120 nm`, `VDD = 1.1 V`)

To verify OA library and PCell access in a private Cadence working directory (`cds.lib` pointing to your shared `gpdk045_v_6_0/cds.lib`, with `CDS_Netlisting_Mode=Analog`):
```sh
virtuoso -nograph -cdslib ./cds.lib -replay ./check_gpdk045.il -log ./probe.log
```
Confirm exit code `0` and `CW2 OA PASS` in `probe.log`.

### 3.2 Local Python & LaTeX Environment
- **Python 3.9+** with `numpy` and `matplotlib` (for theory scripts, verification assertions, and figure generation)
- **pdfLaTeX** (`TeX Live` or `MiKTeX`) with `geometry`, `amsmath`, `booktabs`, `graphicx`, `caption`, `placeins`, `tikz`, `hyperref`

---

## 4. Design & Measurement Conventions

All design rules, pin definitions, testbench parameters, and power integration formulas are strictly specified in **[conventions.md](conventions.md)**:
- **Standard-Cell Grid**: `3.20 µm` row height, `0.20 µm` horizontal site pitch, `0.40 µm` M1 `GND` (`y=0..0.4`) and `VDD` (`y=2.8..3.2`) rails, N-well boundary at `y=1.60 µm`, vertical M2 pins inset from edges, M3 inter-cell routing.
- **Common Testbench**: Typical corner (`tt`), `VDD = 1.1 V`, `T = 25 °C`, `20 ps` linear 0–100% input ramps, `10 ns` period (`100 MHz`), `10 fF` capacitive load on every measured external output.
- **Timing Metrics**: 50%–50% propagation delays (`t_pHL`, `t_pLH`, `t_cq`), 10%–90% / 90%–10% slews, 5 ps bisection for BCD $T_{\min}$ sampled 10 ps before each rising edge across two full decades.
- **Power Decomposition**: Dedicated DUT supply integrated over integer cycles ($P_{\mathrm{avg}} = P_{\mathrm{load}} + P_{\mathrm{int}} + P_{\mathrm{leak}}$), excluding ideal stimulus/clock sources; DC operating-point leakage weighted by state occupancy.

---

## 5. Repository Structure & Complete Reproducibility

This repository contains the **entire Assignment 2 codebase** across all tasks—both the **Cadence Virtuoso/Spectre/PVS/Quantus server-side flow** ([cadence/](cadence/README.md)) and the **local analytical, verification, plotting, and LaTeX report pipeline**:

```text
MES303TC-CW2-GPDK045-BCD-Counter/
├── README.md                  # Project showcase, setup, conventions & reproducibility guide
├── gpdk045.md                 # GPDK045 v6.0 kit parameters, threshold voltages & baseline probe
├── conventions.md             # Standard-cell geometry, pinout & simulation bench specification
├── check_gpdk045.il           # Virtuoso OA/PDK verification SKILL script
├── cadence/                   # Complete Cadence server-side EDA codebase (73 files; see cadence/README.md)
│   ├── env/                   #   Environment, CDL netlist, PVS DRC/LVS, Quantus PEX & Wp sweep runners
│   ├── schematics/            #   Virtuoso SKILL schematic & symbol builders (INV..BCD + testbenches)
│   ├── layouts/               #   Parametric Python layout engine (genlay.py, lay6/9/12/28.py) + generated/*.il
│   ├── simulation/            #   Spectre characterization & pre/post-layout drivers (Task 0, 1, 2, 3)
│   ├── verification/          #   13 deep electrical/physical Spectre checks (leakage, window, caps, VTC)
│   └── viva/                  #   ViVA waveform plotting & Virtuoso capture SKILL scripts
├── task1_theory.py            # Task 1 sizing, RC delay, slew, power & buffer taper model
├── task2_theory.py            # Task 2 NAND2, PTD & JKFF logical-effort timing model
├── task3_bcd.py               # Task 3 16-state BCD verification, recovery & critical path
├── extract_native.py          # Native Spectre raw-waveform extraction helper
├── power_breakdown.py         # Three-part power decomposition & plotting script
├── compare.py                 # Generic Theory / Schematic / Post-layout bar-chart utility
├── spectre27.py / verify27.py # Deep verification sweep & assertion/plotting scripts
├── make_nature_figs.py        # Multi-panel summary & cross-hierarchy waveform figures
├── make_pareto_fig.py         # Energy-delay Pareto frontier figure generator
├── report.tex                 # Main LaTeX report source (24 main pages, <= 30 A4 limit)
├── extended.tex               # Section 4.3 extended analytical models
├── verification.tex           # Appendix E additional electrical & physical checks
├── data/                      # All reproducible CSV datasets & generated vector PDF plots
├── figures/                   # Virtuoso schematics, layouts, DRC/LVS & ViVA screenshots + showcase PNGs
└── deliverables/
    └── ZiyuZhao_2362409_MES303TC_Assignment2_GPDK045.pdf   # Final compiled 40-page GPDK045 report
```

### Reproduce All Analytical Calculations, Assertions & Figures Locally
Run from the repository root:
```sh
# 1. Analytical models (standard library only)
python task1_theory.py
python task2_theory.py
python task3_bcd.py

# 2. Power decomposition, verification assertions & journal figures (requires numpy, matplotlib)
python power_breakdown.py
python verify27.py
python make_nature_figs.py
python make_pareto_fig.py

# 3. Rebuild the final 40-page GPDK045 PDF report (enforces <= 30 main-text pages)
pdflatex -interaction=nonstopmode -halt-on-error report.tex
pdflatex -interaction=nonstopmode -halt-on-error report.tex
```

---

## Disclaimer & Academic Integrity
This repository contains only generic GPDK045 educational measurements, scripts, figures, and compiled reports—no proprietary foundry PDK files, installation paths, or NDA-restricted data are included.
