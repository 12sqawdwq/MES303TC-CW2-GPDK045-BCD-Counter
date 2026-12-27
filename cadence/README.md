# Complete Cadence GPDK045 Design & Verification Codebase

This directory contains the complete server-side EDA codebase for **MES303TC Assignment 2** in `GPDK045 v6.0` (Cadence Virtuoso `IC23.1`, Spectre `23.1`, PVS `23.1`, Quantus `23.1`), covering **every stage** from Task 0 device parameter extraction through Task 1 (Inverter & Buffer), Task 2 (NAND2, PTD, JKFF), Task 3 (Single-Row & 4-Row Bit-Slice Synchronous BCD Counter), and deep electrical/physical verification.

## Environment Variables

All site-specific server paths have been parameterized so the scripts run cleanly on any Cadence Linux server:

```sh
export MES303_WORK="$HOME/MES303/work_gpdk045"       # Working directory with cds.lib & MES303_INV OA library
export GPDK045_HOME="/path/to/gpdk045_v_6_0"         # GPDK045 v6.0 PDK root (models/, pvs/, qrc/, gpdk045/)
export PVS_HOME="/path/to/PVS231"                    # Cadence PVS installation root
export QRC_HOME="/path/to/QUANTUS231"                # Cadence Quantus QRC installation root
export CADENCE_ENV_SH="/path/to/ic231.sh"            # Optional Cadence toolchain environment script
```

---

## Directory Map & Execution Order

### 1. `env/` — Environment, Netlisting, PVS DRC/LVS & Quantus RC Extraction
| File | Purpose |
|---|---|
| `mes-env.sh` | Sets working directory, PDK/Quantus paths, and `vsk` helper for scripted Virtuoso GUI sessions |
| `verify.sh` | Unified physical sign-off pipeline: `si` CDL netlist → `strmout` GDSII → `pvs -drc` → `pvs -lvs -rc_data` → Quantus `qrc` coupled RC extraction (`*.pex.sp`) |
| `mes303-verify.sh` | Standalone PVS DRC/LVS runner for the initial Task 1 `INV` (`5.12 µm²`) cell |
| `netl.sh` | Batch Spectre netlister (`si -batch`) for schematic cells |
| `sweep.sh` | Runs the full post-layout inverter PMOS width sweep (`Wp = 340–450 nm`) through PVS + Quantus + Spectre |
| `mespex.py` | Shared helper wrapping Quantus extracted `*.pex.sp` subcircuits for Spectre post-layout benches |

### 2. `schematics/` — Virtuoso OA Schematic & Symbol Builders (SKILL)
| File | Stage | Cells Built |
|---|---|---|
| `mes303-schematic.il` | Task 1 | Standalone unit inverter (`INV`) schematic |
| `mes-lib.il` | Task 1 | `INV`, `INV_STD`, `INVX4`, `BUF` schematics & symbols |
| `mes-gates.il` | Task 2 | `NAND2`, `PTD3`, `PTD5`, `PTD7`, `JKFF` schematics & symbols |
| `mes-bcd.il` | Task 3 | Synchronous `BCD` counter schematic & symbol |
| `mes-tb.il` | All | Simulation testbench schematics (`TB_INV`, `TB_BUF`, `TB_JKFF`, `TB_BCD`, etc.) |
| `mes-cdf.il` | Shared | CDF / PCell parameter helper utilities |

### 3. `layouts/` — Parametric Python Layout Generators & Generated SKILL (`layouts/generated/`)
| File | Stage | Description |
|---|---|---|
| `genlay.py` | Core | GPDK045 standard-cell & routing layout generator (3.20 µm row height, 0.20 µm pitch, M1 rails, M2 pins, M3 routing, via stacks) |
| `mes303-layout-final.il` | Task 1 | Standalone `5.12 µm²` `INV` layout (SKILL) |
| `lay6.py` | Task 1 | Generates `INV_STD`, `INVX4`, and `BUF` layouts |
| `lay9.py` | Task 2 | Generates `NAND2`, `PTD5`, and `JKFF` layouts |
| `lay12.py` | Task 3 | Generates the single-row `BCD` baseline layout (`71.6 × 3.2 µm`) |
| `lay28.py` | Task 3 | Generates the 4-row mirrored bit-slice `BCD_4ROW` layout (`20.4 × 12.8 µm`) |
| `generated/*.il`, `*.json` | All | Generated Virtuoso SKILL layout scripts and placement/pin metadata for all 8 cells (`INV_STD`, `INVX4`, `BUF`, `NAND2`, `PTD5`, `JKFF`, `BCD`, `BCD_4ROW`) |

### 4. `simulation/` — Spectre Characterization, Pre-Layout & Post-Layout Drivers
| File | Stage | Description |
|---|---|---|
| `mes303-params.py` | Task 0 | Extracts `R_n`, `R_p`, `C_g`, `C_d`, `V_th` from GPDK045 `nmos1v`/`pmos1v` Spectre decks |
| `mes303-bench.py`, `mes303-compare.py`, `mes303-pack.py` | Task 1 | Standalone `INV` pre/post-layout testbench, comparison, and data packer |
| `mesim.py` | Task 1 | Core Spectre netlist sanitizer, transient runner, and 50%/10–90% delay/slew/power extractor |
| `sim5.py` / `sim6.py` | Task 1 | Pre-layout (`sim5.py`) and post-layout (`sim6.py`) `INV` & `BUF` VTC + transient runs |
| `wsim.py` | Task 1 | Post-layout inverter PMOS width sweep (`340–450 nm`, identifying `Wp = 360 nm` symmetry) |
| `mesjk.py` | Task 2 | Core Spectre driver for `NAND2`, `PTD`, and `JKFF` |
| `sim8.py`, `sim8b.py`, `sim9.py` | Task 2 | Pre-layout (`sim8*`) and post-layout (`sim9`) `NAND2`, `PTD3/5/7`, and `JKFF` verification |
| `mesbcd.py` | Task 3 | Core Spectre driver for the synchronous BCD counter (2-decade check, illegal states, `T_min` bisection) |
| `sim11.py`, `sim11b.py` | Task 3 | Pre-layout `BCD` functional, illegal-state recovery, and `f_max` bisection |
| `sim12.py`, `clkq12.py`, `glitch12.py` | Task 3 | Post-layout single-row `BCD` timing, clock-to-`Q`, and `Q0` crosstalk spike analysis |
| `sim28.py` | Task 3 | Post-layout 4-row bit-slice `BCD_4ROW` full verification and 1-row vs. 4-row comparison |

### 5. `verification/` — Deep Electrical & Physical Verification Suite (13 Spectre Scripts)
| Script | Check |
|---|---|
| `dc.py` | Static DC operating-point leakage across all 5 blocks (`< 3.3 nW`) |
| `vt.py` | Post-layout inverter & buffer VTC / noise-margin verification |
| `nand00.py`, `tight.py`, `short.py` | `NAND2` input-order (`A` vs. `B`) stack-charge & tight-edge checks |
| `ptd.py`, `pulse.py`, `sens.py` | `PTD` pulse-width, ideal-pulse JKFF capture/race-around window (`113 ps` pre / `207 ps` post), and coupling checks |
| `arch.py`, `sh.py`, `freq.py`, `postpath.py`, `batch.py` | BCD critical-path failure waveforms (`201 ps` pre / `440 ps` post), setup/hold margins, and Quantus parasitic capacitance breakdown |

### 6. `viva/` — ViVA Waveform Plotting & Capture Scripts (SKILL)
- `mes-viva.il`: Shared ViVA plotting utilities
- `m5plot.il`, `m6plot.il`, `m8plot.il`, `m9plot.il`, `m12plot.il`, `m28plot.il`: Task 1–3 ViVA waveform figure exporters for pre-layout and post-layout runs
