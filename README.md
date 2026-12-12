# 🚦 Synchronous Traffic Light Controller (Moore FSM)

A cycle-accurate Python simulation of a synchronous **Moore Finite State Machine (FSM)** controlling a road intersection with a pedestrian push-button request.

Instead of relying on high-level conditional logic, this project models the actual hardware behavior of sequential digital circuits using **D Flip-Flops** synchronized on rising clock edges (`CLK`).

---

## ⚙️ Hardware Architecture & State Encoding

The controller is built around a 2-bit state register (`Q1`, `Q0`) and a synchronous timer:

* **`S0` (`00`) — Idle / Normal Traffic:** Cars `GREEN`, Pedestrians `RED`.
* **`S1` (`01`) — Car Transition:** Cars `YELLOW` (`2s`), Pedestrians `RED`.
* **`S2` (`10`) — Pedestrian Crossing:** Cars `RED`, Pedestrians `GREEN` (`5s`).
* **`S3` (`11`) — Safety Clearance:** All `RED` (`1s`) before returning to `S0`.

---

## ✨ Key Features

* **Hardware-Accurate Modeling:** Custom `DFlipFlop` class separating combinational next-state logic (`compute_next_state`) from sequential clock-edge updates (`tick`).
* **Transition Logger:** Records state changes and register binary values (`Q1Q0`) at each clock cycle.
* **Timing Diagrams (Chronograms):** Dual-axis `Matplotlib` plots correlating internal FSM states with the physical pedestrian green signal (`P_vert`).
* **Interactive Dashboard:** Real-time step-by-step control (`ipywidgets`) to trigger pedestrian requests and observe latch behavior.

---

## 📊 Simulation Results

*(Tip: Export your dual-axis Matplotlib chart as `chronogram.png`, upload it to a `docs/` folder in your repo, and uncomment the line below)*
<!-- ![FSM Timing Diagram](docs/chronogram.png) -->

---

## 🚀 Getting Started

### Prerequisites
```bash
pip install matplotlib ipywidgets
