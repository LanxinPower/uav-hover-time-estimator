# UAV Hover Time Estimator & Pouch Cell Sizing Reference

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An open-source, zero-dependency Python CLI and engineering reference for estimating industrial UAV hover time, comparing A/B payload and current scenarios, and calculating nominal 6S / 12S / 14S bare-cell battery stack figures.

Maintained by **[Lanxin Power](https://www.lanxinpower.com/)** (Beijing, China), a B2B cell-level supplier of semi-solid-state and anode-free lithium-ion pouch cells for industrial UAVs, robotics, and battery pack integrators.

- **Web Interactive Version**: [UAV Hover Time Calculator](https://www.lanxinpower.com/tools/uav-hover-time-calculator/)
- **Complete Technical Guide**: [What Is a Semi-Solid-State Battery Cell? (UAV Guide)](https://www.lanxinpower.com/resources/what-is-a-semi-solid-state-battery-cell/)
- **Full Cell Catalog (27 Models)**: [Lanxin Power Battery Cell Catalog](https://www.lanxinpower.com/battery-cells/)

---

## Why This Tool Exists

Early-stage drone battery sizing often breaks down for two reasons:
1. Comparing **bare-cell Wh/kg** directly against a **finished battery pack** (ignoring BMS, busbars, connectors, enclosure mass, and landing reserve);
2. Selecting a cell by capacity or energy density alone without checking whether sustained hover/climb current (in Amperes) fits within the cell's **continuous C-rate** and thermal window.

This repository mirrors the exact calculation logic used in Lanxin Power's online [UAV Hover Time Calculator](https://www.lanxinpower.com/tools/uav-hover-time-calculator/) and spreadsheet estimator, so propulsion and pack engineers can run reproducible local comparisons and document their engineering assumptions cleanly.

---

## Core Formulas

For a given battery capacity $C$ (Ah), landing reserve percentage $R$ (%), average hover current $I_{\text{avg}}$ (A), and target flight time $T_{\text{target}}$ (min):

$$\text{Net Usable Capacity (Ah)} = C \times \left(1 - \frac{R}{100}\right)$$

$$\text{Estimated Hover Time (min)} = \frac{\text{Net Usable Capacity}}{I_{\text{avg}}} \times 60$$

$$\text{Time Margin (min)} = \text{Estimated Hover Time} - T_{\text{target}}$$

$$\text{Max Average Current for Target (A)} = \frac{\text{Net Usable Capacity} \times 60}{T_{\text{target}}}$$

For nominal $S$-series 1P bare-cell stack screening:

- **Nominal Stack Voltage**: $S \times V_{\text{nom}}$
- **Nominal Stack Energy**: $S \times V_{\text{nom}} \times C \div 1000\text{ (kWh)}$
- **Nominal Bare-Cell Stack Mass**: $S \times (m_{\text{cell}} \pm \Delta m_{\text{cell}})$ (linear tolerance stacking; excludes BMS, busbars, wiring, housing, and cooling structure)

---

## Quickstart (Python 3.9+, Zero External Dependencies)

### 1. Run the Default A/B Hover Scenario (39 Ah pack at 60 A vs. 80 A, 20% reserve)

```bash
python3 hover_estimator.py
```

Example output:
```text
Condition A: target 30 min at 60 A average; estimated hover 31.2 min (1.2 min to spare). Payload: 2 kg.
  Net usable capacity : 31.2 Ah
  Max avg current     : 62.4 A
Condition B: target 30 min at 80 A average; estimated hover 23.4 min (6.6 min short). Payload: 5 kg.
  Net usable capacity : 31.2 Ah
  Max avg current     : 62.4 A
```

### 2. Evaluate a Custom UAV Hover Condition

```bash
python3 hover_estimator.py --capacity 40 --reserve 20 --current 65 --target 30 --payload 3.5
```

### 3. Compare Nominal 12S1P or 14S1P Bare-Cell Stacks Across Reference Models

```bash
python3 hover_estimator.py --stack 12S --models ER087187H040A ER087187H039B ER087187H031A
```

### 4. Run Built-in Unit Tests

```bash
python3 -m unittest discover -s tests -v
```

---

## Reference Pouch Cell Dataset (`data/sample_cells.csv`)

Lanxin Power separates its two pouch-cell architectures clearly by product series:
- **Semi-Solid-State Pouch Cells** ([RANGE, APEX, POWER, HUB](https://www.lanxinpower.com/semi-solid-battery-cells/)): 19 models, 8.8–50 Ah, 285–380 Wh/kg at cell level across cataloged models, engineered for regular industrial UAV and robotics service.
- **Anode-Free Lithium-Metal Pouch Cells** ([FRONTIER Series](https://www.lanxinpower.com/anode-free-battery-cells/)): 8 models, 16–40 Ah, 500–630 Wh/kg at cell level, engineered for weight-critical, low-cycle special-mission UAV projects.

| Model (MPN) | Series | Architecture | Capacity / Voltage | Cell Specific Energy | Max. Continuous / Pulse | Cell Weight | Dimensions (T × W × H) | Discharge Temp. |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [`ER087187H040A`](https://www.lanxinpower.com/battery-cells/er087187h040a/) | APEX | Semi-Solid-State | 40 Ah / 3.5 V | 380 Wh/kg | 3C (120 A) / 7C (10 s, 90% SOC) | 367 ± 10 g | 10.1 × 87 × 187 mm | −40 to +60 °C |
| [`ER074172H025B`](https://www.lanxinpower.com/battery-cells/er074172h025b/) | APEX | Semi-Solid-State | 25 Ah / 3.48 V | 372 Wh/kg | 3C (75 A) / 10C (confirm duration) | Confirm via datasheet | 8 × 74 × 172 mm | −40 to +60 °C |
| [`ER087187H039B`](https://www.lanxinpower.com/battery-cells/er087187h039b/) | RANGE | Semi-Solid-State | 39 Ah / 3.6 V | 349 Wh/kg | 5C (195 A) / 10C (10 s) | 394 ± 10 g | 11 × 87 × 187 mm | −40 to +60 °C |
| [`ER087187H039A`](https://www.lanxinpower.com/battery-cells/er087187h039a/) | RANGE | Semi-Solid-State | 39 Ah / 3.6 V | 329 Wh/kg | 5C (195 A) / 10C (≤10 s) | 422 ± 10 g | 11 × 87 × 187 mm | −40 to +60 °C |
| [`ER087187H031A`](https://www.lanxinpower.com/battery-cells/er087187h031a/) | RANGE | Semi-Solid-State | 31 Ah / 3.6 V | 310 Wh/kg | 6C (186 A) / 10C (10 s, 90% SOC) | 365 ± 10 g | 9.5 × 87 × 187 mm | −40 to +60 °C |
| [`ER104229H050B`](https://www.lanxinpower.com/battery-cells/er104229h050b/) | POWER | Semi-Solid-State | 50 Ah / 3.63 V | 285 Wh/kg | 8C (400 A) / 10C (90 s) | 636 ± 10 g | 11.8 × 104 × 229 mm | −40 to +60 °C |
| [`ER104229H030A`](https://www.lanxinpower.com/battery-cells/er104229h030a/) | POWER | Semi-Solid-State | 30 Ah / 3.75 V | Confirm via datasheet | 12C (360 A) / 20C (10 s) | 545 ± 10 g | 10.3 × 104 × 229 mm | −30 to +60 °C |
| [`HR74172L028A`](https://www.lanxinpower.com/battery-cells/hr74172l028a/) | FRONTIER | Anode-Free | 28 Ah / 3.84 V | 550 Wh/kg | 3C (84 A) / 4C (10 s, 90% SOC) | 202 ± 10 g | 6 × 74 × 172 mm | −30 to +60 °C |

---

## Engineering & Citation Boundaries

- **Scenario estimator, not an endurance promise**: Hover time estimates are arithmetic approximations based on user-supplied average current and reserve assumptions. Actual flight time depends on propulsion efficiency, air density, wind, voltage sag under load, discharge cutoff voltage, and complete pack mass.
- **Cell-level vs. pack-level Wh/kg**: Published Wh/kg figures are bare-cell catalog values. Finished-pack specific energy is lower once BMS electronics, busbars, interconnects, and mechanical housing are included.
- **Sub-zero discharge vs. charging limits**: Wide discharge temperature ratings (such as −40 °C to +60 °C on selected semi-solid-state models) do not imply full room-temperature capacity, maximum C-rate, or sub-zero charging permission at extreme cold. Confirm the approved charging profile and low-temperature limits in the current model datasheet.
- **Anode-free operating boundaries**: FRONTIER anode-free cells have model-specific cycle-life ratings, charging limits, and mechanical fixture conditions (for example, the 1 MPa fixture pressure published for HR74172L028A is a cycle-test condition, not a universal pack mounting specification).

---

## Further Engineering Resources

- [What Is a Semi-Solid-State Battery Cell? (Complete UAV Guide)](https://www.lanxinpower.com/resources/what-is-a-semi-solid-state-battery-cell/)
- [Cell vs. Pack Energy Density](https://www.lanxinpower.com/resources/cell-vs-pack-energy-density/)
- [Continuous vs. Pulse Discharge Rate](https://www.lanxinpower.com/resources/continuous-vs-pulse-discharge-rate/)
- [6S, 12S, and 14S UAV Battery Pack Cell Selection](https://www.lanxinpower.com/resources/6s-12s-14s-uav-battery-pack-cell-selection/)
- [Semi-Solid-State vs. LiPo Drone Battery Cells](https://www.lanxinpower.com/resources/semi-solid-state-vs-lipo-drone-battery/)
- [Semi-Solid-State vs. Anode-Free Battery Cells](https://www.lanxinpower.com/resources/semi-solid-state-vs-anode-free-battery-cells/)
- [31 Ah 12S UAV Flight-Test Case Study](https://www.lanxinpower.com/case-studies/31ah-uav-battery-cells/)
- [Pouch Cell Manufacturing & OQC Cell Matching](https://www.lanxinpower.com/manufacturing/)
- [Shipping & Compliance Documents (UN38.3 / MSDS / Class 9)](https://www.lanxinpower.com/compliance-shipping/)
- [Request Official Datasheets or Evaluation Samples](https://www.lanxinpower.com/contact/)

---

## License

Released under the [MIT License](LICENSE).
