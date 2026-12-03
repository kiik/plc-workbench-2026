# Magazine and swivel station (Detailimagasin ja pöördsilinder)

Status: draft

## 1. Modules

| Module | Name | Local name | Groups |
|---|---|---|---|
| PNL | Control panel | Juhtpaneel | 0 |
| MAG | Magazine | Detailimagasin | 1 |
| GRP | Vacuum gripper | | 2 |
| SWV | Swivel cylinder | Pöördsilinder | 3 |
| LNK | Line link to the colour sorter | | 4 |

## 2. Components

| Tag | Name | Local name | Notes |
|---|---|---|---|
| ? | PLC | | Siemens S7-1200 CPU 1214C DC/DC/DC (6ES7 214-1AG40-0XB0), `PLC_1` in TIA Portal V16 ([`plc/`](plc/)): its own DI 14/DQ 10, `%I0`–`%I1`, `%Q0`–`%Q1`; SM 1223 DI 8/DQ 8 (6ES7 223-1BH32-0XB0), `%I2`, `%Q2`; also an AQ signal board and a CM 1241 RS422/485, with no signals in this spec. PROFINET IO controller of station 2's ET 200SP ([station 2](magazine-swivel-2.spec.md)); IP address ? |
| PNL2 | Control panel (Festo I/O) | Juhtpaneel | 8 I, 8 O, labeled from the panel side: buttons on `O`, lamps on `I`; PLC connection: the CPU's own I/O, `%I0`, `%Q0` |
| XMA2 | Terminal block | Klemmiplokk | 8 I, 8 O, labeled from the PLC side: sensors on `I`, coils on `O`; PLC connection: the SM 1223, `%I2`, `%Q2` (?1) |
| 0V1 | Valve island | Ventiilisaar | Air is always on |
| 0P1 | Pressure gauge | Manomeeter | |

## 3. Pneumatics

| Actuator | Name | Valve | Valve type | Coils | Coils off |
|---|---|---|---|---|---|
| 1A1 | Magazine cylinder: pushes the next part to pickup | 1V1 | 5/2 single solenoid, spring return | 1Y1A | extends |
| 2A1 | Vacuum gripper | 2V1 | ? | 2Y1A, 2Y1B | vacuum not held |
| 3A1 | Swivel cylinder | 3V1 | 5/3 closed centre | 3Y1A, 3Y1B | stops where it is |

## 4. I/O list

| Tag | Address | Direction | Symbol | Description |
|---|---|---|---|---|
| 0S1 | PNL2.O0 | input | `PNL_StartButton` | Start button: 1 = pressed |
| 0S2 | PNL2.O1 | input | `PNL_StopReleased` | Stop button, NC: 1 = released |
| 0S3 | PNL2.O2 | input | `PNL_Manual` | Key switch: 1 = manual, 0 = auto |
| 0S4 | PNL2.O3 | input | `PNL_ResetButton` | Reset button: 1 = pressed |
| 0S5 | PNL2.O4 | input | `PNL_EStopOk` | Emergency stop in the button box, NC, read by the PLC only; cuts nothing in hardware: 1 = released |
| 0S6 | PNL2.O5 | input | `PNL_BatchSelected` | Batch button in the button box, NO: 1 = pressed, a run started now is a batch |
| 0H1 | PNL2.I0 | output | `PNL_StartLamp` | Start button lamp: 1 = on |
| 0H2 | PNL2.I1 | output | `PNL_ResetLamp` | Reset button lamp: 1 = on |
| 0H3 | PNL2.I2 | output | `PNL_LampQ1` | Indicator lamp `Q1`: 1 = on |
| 0H4 | PNL2.I3 | output | `PNL_LampQ2` | Indicator lamp `Q2`: 1 = on |
| 0H5 | PNL2.I4 | output | `PNL_NoPartLed1` | No-part LED 1: 1 = on |
| 0H6 | PNL2.I5 | output | `PNL_NoPartLed2` | No-part LED 2: 1 = on |
| 1S1 | XMA2.I1 | input | `MAG_CylExtended` | Magazine cylinder: 1 = extended |
| 1S2 | XMA2.I2 | input | `MAG_CylRetracted` | Magazine cylinder: 1 = retracted |
| 2S1 | XMA2.I3 | input | `GRP_PartGripped` | Gripper low pressure sensor: 1 = vacuum reached, part gripped |
| 3S1 | XMA2.I4 | input | `SWV_AtPickup` | Swivel: 1 = at pickup |
| 3S2 | XMA2.I5 | input | `SWV_AtDropdown` | Swivel: 1 = at dropdown |
| 1S3 | XMA2.I6 | input | `MAG_MagazineEmpty` | Magazine: 1 = no parts left |
| 1Y1A | XMA2.O0 | output | `MAG_CylRetract` | Magazine cylinder valve: 1 = retract |
| 2Y1A | XMA2.O1 | output | `GRP_Grip` | Gripper valve: 1 = vacuum on |
| 2Y1B | XMA2.O2 | output | `GRP_Release` | Gripper valve: 1 = vacuum off |
| 3Y1A | XMA2.O3 | output | `SWV_ToPickup` | Swivel valve: 1 = turn to pickup |
| 3Y1B | XMA2.O4 | output | `SWV_ToDropdown` | Swivel valve: 1 = turn to dropdown |
| 4S1 | virtual | input | `LNK_NextReady` | Permit from the colour sorter, a PLC variable: 1 = sorter can take a part; default 0 |

## 5. Control

- Home = `MAG_CylExtended` and `SWV_AtDropdown`.
- Power-up: Home → S0, else S90.
- Emergency stop (`PNL_EStopOk` = 0), from any step → S90: the PLC switches all coils off.
- Stop (`PNL_StopReleased` = 0) sets StopReq; in S1–S7 it also sets Paused. S0 and S9 clear
  StopReq.
- Paused: the step does not advance and its timeout does not run; only emergency stop and the
  part-lost exits apply. `SWV_ToPickup` and `SWV_ToDropdown` are off, so the swivel stops where it
  is; the other outputs stay as the step sets them, so the gripper holds its part.
  `PNL_StartLamp` blinks. Start↑ and `PNL_StopReleased` clear Paused, and the step's timeout starts
  again. Any step outside S1–S7 clears Paused.
- Auto (`PNL_Manual` = 0) repeats the cycle; manual runs one cycle per Start.
- Batch: the Start↑ that leaves S0 or S9 for S1 sets Batch to `PNL_BatchSelected` and not
  `PNL_Manual`, and BatchCount to 0. Each S7 → S8 adds 1 to BatchCount. A batch is 4 cycles.

| Output | Only while | Prevents |
|---|---|---|
| `MAG_CylRetract` | `SWV_AtDropdown` | Magazine cylinder hitting the swivel at pickup |
| `SWV_ToPickup` | `MAG_CylExtended` | Magazine cylinder hitting the swivel at pickup |

| Step | Outputs on | Next when | Timeout → S99 |
|---|---|---|---|
| `S90_HomingRequired` | `PNL_LampQ1` (blink if `PNL_EStopOk`), `PNL_LampQ2` (blink if `PNL_EStopOk`), `PNL_ResetLamp` (blink if `PNL_EStopOk`) | Reset↑ and `PNL_EStopOk` → S91 | — |
| `S91_HomeSwivel` | `SWV_ToDropdown`, `PNL_LampQ1`, `PNL_LampQ2`, `PNL_ResetLamp` | `SWV_AtDropdown` → S92 | 3 s |
| `S92_HomeVacuumOff` | `GRP_Release`, `SWV_ToDropdown`, `PNL_LampQ1`, `PNL_LampQ2`, `PNL_ResetLamp` | 50 ms and Home → S0 | 3 s |
| `S0_Ready` | `PNL_StartLamp` (blink) | not Home → S90; Start↑ and `PNL_StopReleased` → S9 if `MAG_MagazineEmpty`, else S1 | — |
| `S1_MagRetract` | `MAG_CylRetract`, `PNL_StartLamp` | `MAG_CylRetracted` → S2 | 3 s |
| `S2_MagPushOut` | `PNL_StartLamp` | `MAG_CylExtended` → S3 | 3 s |
| `S3_SwvToPickup` | `SWV_ToPickup`, `PNL_StartLamp` | `SWV_AtPickup` → S4 | 3 s |
| `S4_VacuumOn` | `GRP_Grip`, `SWV_ToPickup`, `PNL_StartLamp` | `GRP_PartGripped` → S5 | 3 s (part not gripped) |
| `S5_WaitNextReady` | `GRP_Grip`, `SWV_ToPickup`, `PNL_StartLamp` | not `GRP_PartGripped` → S99 (part lost); `LNK_NextReady` → S6 | — |
| `S6_SwvToDropdown` | `GRP_Grip`, `SWV_ToDropdown`, `PNL_StartLamp` | not `GRP_PartGripped` → S99 (part lost); `SWV_AtDropdown` → S7 | 3 s |
| `S7_VacuumOff` | `GRP_Release`, `SWV_ToDropdown`, `PNL_StartLamp` | 50 ms → S8 | — |
| `S8_CycleEnd` | `PNL_StartLamp` | StopReq or `PNL_Manual` → S0; Batch and BatchCount = 4 → S0; `MAG_MagazineEmpty` → S10 if Batch, else S9; else S1 | — |
| `S9_MagEmpty` | `PNL_NoPartLed1` (blink), `PNL_NoPartLed2` (alternate), `PNL_StartLamp` (blink) | not Home → S90; Start↑ and `PNL_StopReleased` and not `MAG_MagazineEmpty` → S1 | — |
| `S10_WaitPart` | `PNL_LampQ2` (blink), `PNL_StartLamp` | not Home → S90; StopReq → S0; not `MAG_MagazineEmpty` → S1 | — |
| `S99_Alarm` | `PNL_LampQ1` (blink), `PNL_LampQ2` (blink), `PNL_ResetLamp` (blink) | Reset↑ and `PNL_EStopOk` → S91 | — |

| Counter | Type | +1 when |
|---|---|---|
| `CyclesTotal` | DInt | S5 → S6 |
| `CyclesInManual` | Int | S5 → S6 with `PNL_Manual` |
| `CyclesInAuto` | Int | S5 → S6 without `PNL_Manual` |
| `CyclesDetailsFed` | Int | S2 → S3 |
| `CyclesSuccTransported` | DInt | S7 → S8 |
| `CyclesDetailsLost` | DInt | S5 or S6 → S99, part lost |
| `AmountOfESTOP` | Int | `PNL_EStopOk` 1 → 0 |

## 6. Open questions

- [ ] **?1** What tag does the PLC carry, and is XMA2 wired to the SM 1223? Components. The final
  TIA project (2026-12-01) gives the CPU and its modules; the SM 1223 is the only module with
  8 inputs and 8 outputs, and XMA2's tags are at `%I2` and `%Q2`. Assumed: yes.
- [ ] **?3** Which valve type is the gripper valve 2V1? Pneumatics, `?`. Assumed: with its coils off
  the vacuum is not held.
- [ ] **?4** When does the sorter's permit 4S1 get a terminal, and does the IR receiver then read 1
  with the beam received? I/O list, address `virtual`. Requests: "the sorter returns availability
  signal, when it can take in new parts"; "Tee süsteemi sisene muutuja tööloa jaoks ning kasuta
  seda programmis, ära seo seda füüsilise sisendiga." Assumed: a PLC variable, 0 at power-up, set
  from a watch table; with 0 the station waits in `S5_WaitNextReady`.
- [ ] **?5** Does the station also send the sorter a signal over the IR link, such as "part
  placed", or only receive? Request as ?4. Assumed: receive only.
- [ ] **?6** Can the empty swivel stand at dropdown (Home) while the sorter's infeed is busy? No
  source. Assumed: yes; only a swivel carrying a part waits for `LNK_NextReady`.
- [ ] **?8** Is the batch button 0S6 latching or momentary? I/O list, Batch. Request: "Kui NO nupp
  on vajutatud, aktiveeritakse lisarežiim, kus süsteem teeb 4 tsüklit". Assumed: read at the
  Start↑ that starts a run; a momentary button is held down while Start is pressed.

## 7. Diagrams

### 7.1 Displacement-step diagram

Actuator positions and part location at the end of each step of a normal cycle. Bold marks a change.

| | S0 | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 |
|---|---|---|---|---|---|---|---|---|---|
| 1A1 Magazine cylinder | extended | **retracted** | **extended** | extended | extended | extended | extended | extended | extended |
| 3A1 Swivel | dropdown | dropdown | dropdown | **pickup** | pickup | pickup | **dropdown** | dropdown | dropdown |
| 2A1 Gripper vacuum | off | off | off | off | **on** | on | on | **off** | off |
| Part | in magazine | in magazine | **at pickup** | at pickup | **gripped** | gripped | gripped | **dropped** | dropped |
| Step ends on | Start↑ | `MAG_CylRetracted` | `MAG_CylExtended` | `SWV_AtPickup` | `GRP_PartGripped` | `LNK_NextReady` | `SWV_AtDropdown` | 50 ms | StopReq, `PNL_Manual`, batch done, `MAG_MagazineEmpty` or auto |

### 7.2 Normal cycle sequence

One cycle in auto mode: each PLC command and the sensor that confirms it. `break` blocks are faults that end the cycle in S99. Stop in S1–S7 pauses the step until Start↑ (section 5, Paused).

```mermaid
sequenceDiagram
    actor OP as Operator
    participant PLC
    participant MAG as Magazine 1A1
    participant SWV as Swivel 3A1
    participant GRP as Gripper 2A1
    participant SRT as Colour sorter

    Note over PLC: S0_Ready (Home)
    OP->>PLC: PNL_StartButton ↑
    MAG-->>PLC: not MAG_MagazineEmpty (else S9_MagEmpty)
    Note over PLC: S1_MagRetract
    PLC->>MAG: MAG_CylRetract = 1 (only while SWV_AtDropdown)
    MAG-->>PLC: MAG_CylRetracted
    Note over PLC: S2_MagPushOut
    PLC->>MAG: MAG_CylRetract = 0, spring pushes the part to pickup
    MAG-->>PLC: MAG_CylExtended
    Note over PLC: S3_SwvToPickup
    PLC->>SWV: SWV_ToPickup (only while MAG_CylExtended)
    SWV-->>PLC: SWV_AtPickup
    Note over PLC: S4_VacuumOn
    PLC->>GRP: GRP_Grip
    break No GRP_PartGripped within 3 s
        PLC->>PLC: S99_Alarm (part not gripped)
    end
    GRP-->>PLC: GRP_PartGripped
    Note over PLC: S5_WaitNextReady (holds the part at pickup)
    SRT-->>PLC: LNK_NextReady (permit)
    Note over PLC: S6_SwvToDropdown
    PLC->>SWV: SWV_ToDropdown
    break GRP_PartGripped drops in S5 or S6
        PLC->>PLC: S99_Alarm (part lost)
    end
    SWV-->>PLC: SWV_AtDropdown
    Note over PLC: S7_VacuumOff
    PLC->>GRP: GRP_Release
    Note over PLC: 50 ms, part dropped onto the sorter
    Note over PLC: S8_CycleEnd
    alt StopReq, PNL_Manual or a batch of 4 done
        PLC->>PLC: S0_Ready
    else MAG_MagazineEmpty in a batch
        PLC->>PLC: S10_WaitPart, then S1 when a part is in
    else MAG_MagazineEmpty
        PLC->>PLC: S9_MagEmpty
    else Auto
        PLC->>PLC: next cycle from S1
    end
```

### 7.3 Step flowchart

Every step and transition from section 5. Dashed arrows are step timeouts (3 s). Emergency stop from any step goes to S90. Stop in S1–S7 holds the step (Paused) until Start↑; meanwhile only the part-lost exits apply.

```mermaid
flowchart TD
    PowerUp([Power-up]) -->|"Home"| S0
    PowerUp -->|"not Home"| S90
    EStop([Any step]) -->|"PNL_EStopOk = 0"| S90

    S90[S90_HomingRequired] -->|"Reset↑ and PNL_EStopOk"| S91[S91_HomeSwivel]
    S91 -->|"SWV_AtDropdown"| S92[S92_HomeVacuumOff]
    S92 -->|"50 ms and Home"| S0[S0_Ready]

    S0 -->|"not Home"| S90
    S0 -->|"Start↑ and PNL_StopReleased,<br>not MAG_MagazineEmpty"| S1
    S0 -->|"Start↑ and PNL_StopReleased,<br>MAG_MagazineEmpty"| S9[S9_MagEmpty]
    S1[S1_MagRetract] -->|"MAG_CylRetracted"| S2[S2_MagPushOut]
    S2 -->|"MAG_CylExtended"| S3[S3_SwvToPickup]
    S3 -->|"SWV_AtPickup"| S4[S4_VacuumOn]
    S4 -->|"GRP_PartGripped"| S5[S5_WaitNextReady]
    S5 -->|"LNK_NextReady"| S6[S6_SwvToDropdown]
    S5 -->|"not GRP_PartGripped (part lost)"| S99
    S6 -->|"SWV_AtDropdown"| S7[S7_VacuumOff]
    S6 -->|"not GRP_PartGripped (part lost)"| S99
    S7 -->|"50 ms"| S8[S8_CycleEnd]
    S8 -->|"StopReq or PNL_Manual"| S0
    S8 -->|"Batch and BatchCount = 4"| S0
    S8 -->|"MAG_MagazineEmpty, Batch"| S10[S10_WaitPart]
    S8 -->|"MAG_MagazineEmpty, not Batch"| S9
    S8 -->|"else (auto)"| S1
    S9 -->|"not Home"| S90
    S9 -->|"Start↑ and PNL_StopReleased,<br>not MAG_MagazineEmpty"| S1
    S10 -->|"not Home"| S90
    S10 -->|"StopReq"| S0
    S10 -->|"not MAG_MagazineEmpty"| S1
    S99[S99_Alarm] -->|"Reset↑ and PNL_EStopOk"| S91

    S91 & S92 & S1 & S2 & S3 & S4 & S6 -.->|"timeout"| S99
```

### 7.4 Operating modes

The steps grouped into modes, with what the panel shows in each. Conditions are short here; 7.3
has them in full.

```mermaid
stateDiagram-v2
    Homing : Homing, S90–S92 · Q1, Q2 and Reset lamp
    Cycle : Cycle, S1–S8 · Start lamp on
    S0_Ready : Start lamp blinks
    S9_MagEmpty : no-part LEDs blink in turn, Start lamp blinks
    S10_WaitPart : Q2 blinks, Start lamp on
    S99_Alarm : Q1, Q2 and Reset lamp blink

    [*] --> S0_Ready : Home
    [*] --> Homing : not Home
    Homing --> S0_Ready : Home
    S0_Ready --> Cycle : Start↑, parts in
    S0_Ready --> S9_MagEmpty : Start↑, magazine empty
    Cycle --> Cycle : auto
    Cycle --> S0_Ready : Stop, manual or batch done
    Cycle --> S9_MagEmpty : magazine empty
    Cycle --> S10_WaitPart : magazine empty in a batch
    S9_MagEmpty --> Cycle : Start↑, parts in
    S10_WaitPart --> Cycle : parts in
    S10_WaitPart --> S0_Ready : Stop
    S0_Ready --> Homing : not Home
    S9_MagEmpty --> Homing : not Home
    S10_WaitPart --> Homing : not Home
    Cycle --> S99_Alarm : timeout, part lost
    Homing --> S99_Alarm : timeout
    S99_Alarm --> Homing : Reset↑

    note left of Homing : Emergency stop from any step goes to S90
    note right of Cycle : Stop pauses the step until Start↑
```
