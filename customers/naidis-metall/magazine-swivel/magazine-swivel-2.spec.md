# Magazine and swivel station 2 (Detailimagasin ja pöördsilinder 2)

Status: draft

A second magazine and swivel station on the PLC of [station 1](magazine-swivel.spec.md), with
its I/O on an ET 200SP over PROFINET ([Stations on one PLC](../../../docs/spec-guide.md#stations-on-one-plc)).

## 1. Modules

| Module | Name | Local name | Groups |
|---|---|---|---|
| PN2 | Control panel, station 2 | Juhtpaneel | 0 |
| MA2 | Magazine, station 2 | Detailimagasin | 1 |
| GR2 | Vacuum gripper, station 2 | | 2 |
| SW2 | Swivel cylinder, station 2 | Pöördsilinder | 3 |
| LN2 | Line link, station 2 | | 4 |

## 2. Components

| Tag | Name | Local name | Notes |
|---|---|---|---|
| ? | ET 200SP | | IO device on PROFINET of station 1's PLC, named `IO device_1` in its hardware configuration; IP address ? (?2). IM 155-6 PN HF (6ES7 155-6AU01-0CN0); 2 × DI 8x24VDC HF (6ES7 131-6BF00-0CA0), `%I3` and `%I4`; 2 × DQ 8x24VDC/0.5A HF (6ES7 132-6BF00-0CA0), `%Q3` and `%Q4`; slots ? (?2). Also 2 × AI 2xU/I HS, 1 × AQ 2xU/I HS, CM 4xIO-Link and the server module, with no signals in this spec |
| PNL2 | Control panel (Festo I/O) | Juhtpaneel | 8 I, 8 O, labeled from the panel side: buttons on `O`, lamps on `I`; PLC connection: ET 200SP, first DI and DQ module, `%I3`, `%Q3` (?1, ?2) |
| XMA2 | Terminal block | Klemmiplokk | 8 I, 8 O, labeled from the PLC side: sensors on `I`, coils on `O`; PLC connection: ET 200SP, second DI and DQ module, `%I4`, `%Q4` (?1, ?2) |
| 0V1 | Valve island | Ventiilisaar | Air is always on (?1) |

## 3. Pneumatics

| Actuator | Name | Valve | Valve type | Coils | Coils off |
|---|---|---|---|---|---|
| 1A1 | Magazine cylinder: pushes the next part to pickup | 1V1 | 5/2 single solenoid, spring return | 1Y1A | extends |
| 2A1 | Vacuum gripper | 2V1 | ? | 2Y1A, 2Y1B | vacuum not held |
| 3A1 | Swivel cylinder | 3V1 | 5/3 closed centre | 3Y1A, 3Y1B | stops where it is |

## 4. I/O list

| Tag | Address | Direction | Symbol | Description |
|---|---|---|---|---|
| 0S1 | PNL2.O0 | input | `PN2_StartButton` | Start button: 1 = pressed |
| 0S2 | PNL2.O1 | input | `PN2_StopReleased` | Stop button, NC: 1 = released |
| 0S3 | PNL2.O2 | input | `PN2_Manual` | Key switch: 1 = manual, 0 = auto |
| 0S4 | PNL2.O3 | input | `PN2_ResetButton` | Reset button: 1 = pressed |
| 0S5 | PNL2.O4 | input | `PN2_EStopOk` | Emergency stop in the button box, NC, read by the PLC only; cuts nothing in hardware: 1 = released |
| 0S6 | PNL2.O5 | input | `PN2_BatchSelected` | Batch button in the button box, NO: 1 = pressed, a run started now is a batch |
| 0H1 | PNL2.I0 | output | `PN2_StartLamp` | Start button lamp: 1 = on |
| 0H2 | PNL2.I1 | output | `PN2_ResetLamp` | Reset button lamp: 1 = on |
| 0H3 | PNL2.I2 | output | `PN2_LampQ1` | Indicator lamp `Q1`: 1 = on |
| 0H4 | PNL2.I3 | output | `PN2_LampQ2` | Indicator lamp `Q2`: 1 = on |
| 0H5 | PNL2.I4 | output | `PN2_NoPartLed1` | No-part LED 1: 1 = on |
| 0H6 | PNL2.I5 | output | `PN2_NoPartLed2` | No-part LED 2: 1 = on |
| 1S1 | XMA2.I1 | input | `MA2_CylExtended` | Magazine cylinder: 1 = extended |
| 1S2 | XMA2.I2 | input | `MA2_CylRetracted` | Magazine cylinder: 1 = retracted |
| 2S1 | XMA2.I3 | input | `GR2_PartGripped` | Gripper low pressure sensor: 1 = vacuum reached, part gripped |
| 3S1 | XMA2.I4 | input | `SW2_AtPickup` | Swivel: 1 = at pickup |
| 3S2 | XMA2.I5 | input | `SW2_AtDropdown` | Swivel: 1 = at dropdown |
| 1S3 | XMA2.I6 | input | `MA2_MagazineEmpty` | Magazine: 1 = no parts left |
| 1Y1A | XMA2.O0 | output | `MA2_CylRetract` | Magazine cylinder valve: 1 = retract |
| 2Y1A | XMA2.O1 | output | `GR2_Grip` | Gripper valve: 1 = vacuum on |
| 2Y1B | XMA2.O2 | output | `GR2_Release` | Gripper valve: 1 = vacuum off |
| 3Y1A | XMA2.O3 | output | `SW2_ToPickup` | Swivel valve: 1 = turn to pickup |
| 3Y1B | XMA2.O4 | output | `SW2_ToDropdown` | Swivel valve: 1 = turn to dropdown |
| 4S1 | virtual | input | `LN2_NextReady` | Permit from the next station, a PLC variable: 1 = it can take a part; default 0 (?5) |

## 5. Control

As [station 1](magazine-swivel.spec.md#5-control), section 5, with `PN2`, `MA2`, `GR2`, `SW2` and
`LN2` in place of `PNL`, `MAG`, `GRP`, `SWV` and `LNK`, except:

- Counters: station 1's, so each counts both stations (?4).

## 6. Open questions

- [ ] **?1** Is station 2 the same equipment as station 1: a PNL2 panel and an XMA2 terminal
  block labeled as station 1's, the same valves, sensors and valve island? Components,
  Pneumatics, I/O list. Source: the final TIA project (2026-12-01), where station 2 runs
  station 1's sequence block and its tags take the same bits as station 1's (`%I3.0`–`%I3.5`,
  `%I4.1`–`%I4.6`, `%Q3.0`–`%Q3.5`, `%Q4.0`–`%Q4.4`). Assumed: yes.
- [ ] **?2** In which slots are the ET 200SP's modules, which DI and DQ module has which byte,
  and what are its IP address and PROFINET device name? Components. The hardware configuration
  lists the modules; their addresses, the IP addresses and the device name are not read from it
  yet. Assumed: the first DI and DQ module are `%I3`, `%Q3` (the panel), the second `%I4`, `%Q4`
  (XMA2).
- [ ] **?4** Should station 2 count into station 1's counters, so a counter can no longer tell
  the stations apart, or keep counters of its own? Section 5. Program: one `Statistics_DB` for
  both.
- [ ] **?5** Where does station 2 hand its parts on, and what sets its permit 4S1? I/O list,
  `virtual`. Program: `LNK_NextReady(1)`, which nothing sets; the sequence does not wait for it.
