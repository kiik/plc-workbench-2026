# Magazine and swivel stations 1 and 2: electrical

Status: draft

Machine specs: [station 1](magazine-swivel.spec.md), [station 2](magazine-swivel-2.spec.md). Designations per the
[electrical guide](../../../docs/electrical-guide.md).

## 1. Locations

| Location | Name | Notes |
|---|---|---|
| `+CAB1` | Control cabinet: PLC, supply, protection | ?1 |
| `+OP1` | Operator panel: buttons, key switch, lamps; holds PNL2 | |
| `+OP2` | Button box: emergency stop and Batch button, added in front of `+OP1`, on 4 mm banana leads to its PNL2 | |
| `+ST1` | Station plate: magazine, swivel, gripper, valve island, XMA2 | |
| `+OP4` | Operator panel of station 2: buttons, key switch, lamps; holds its PNL2 | |
| `+OP5` | Button box of station 2: emergency stop and Batch button, added in front of `+OP4`, on 4 mm banana leads to its PNL2 | |
| `+ST2` | Station 2 plate: magazine, swivel, gripper, valve island, XMA2, ET 200SP | ?9 |

## 2. Devices

| Designation | Label | Tag | Name | Part |
|---|---|---|---|---|
| `+CAB1-KE1` | ? | | PLC: CPU 1214C DC/DC/DC with SM 1223 DI 8/DQ 8 (station 1 spec, Components) | Siemens 6ES7 214-1AG40-0XB0 |
| `+CAB1-TC1` | ? | | 24 V DC power supply | ? |
| `+CAB1-FC1` | ? | | Supply protection | ? |
| `+CAB1-XD1` | ? | | Terminal strip: 24 V and 0 V distribution | ? |
| `+OP1-XG1` | PNL2 | | Control panel I/O: 8 I, 8 O | ? |
| `+ST1-XG2` | XMA2 | | I/O terminal block: 8 I, 8 O | ? |
| `+ST1-QM1` | 0V1 | | Valve island | ? |
| `=PNL+OP1-SJ1` | ? | 0S1 | Start button | ? |
| `=PNL+OP1-SJ2` | ? | 0S2 | Stop button, NC | ? |
| `=PNL+OP1-SJ3` | ? | 0S3 | Key switch auto / manual | ? |
| `=PNL+OP1-SJ4` | ? | 0S4 | Reset button | ? |
| `=PNL+OP2-SJ5` | ? | 0S5 | Emergency stop, NC | ? |
| `=PNL+OP2-SJ6` | ? | 0S6 | Batch button, NO | ? |
| `=PNL+OP1-PF1` | ? | 0H1 | Start button lamp | ? |
| `=PNL+OP1-PF2` | ? | 0H2 | Reset button lamp | ? |
| `=PNL+OP1-PF3` | `Q1` | 0H3 | Indicator lamp `Q1` | ? |
| `=PNL+OP1-PF4` | `Q2` | 0H4 | Indicator lamp `Q2` | ? |
| `=PNL+OP1-PF5` | ? | 0H5 | No-part LED 1 (?8) | ? |
| `=PNL+OP1-PF6` | ? | 0H6 | No-part LED 2 (?8) | ? |
| `=MAG+ST1-BG1` | ? | 1S1 | Magazine cylinder extended | ? |
| `=MAG+ST1-BG2` | ? | 1S2 | Magazine cylinder retracted | ? |
| `=MAG+ST1-BG3` | ? | 1S3 | Magazine empty | ? |
| `=MAG+ST1-MB1` | ? | 1Y1A | Magazine cylinder valve coil | ? |
| `=GRP+ST1-BP1` | ? | 2S1 | Gripper vacuum switch | ? |
| `=GRP+ST1-MB1` | ? | 2Y1A | Gripper valve coil: vacuum on | ? |
| `=GRP+ST1-MB2` | ? | 2Y1B | Gripper valve coil: vacuum off | ? |
| `=SWV+ST1-BG1` | ? | 3S1 | Swivel at pickup | ? |
| `=SWV+ST1-BG2` | ? | 3S2 | Swivel at dropdown | ? |
| `=SWV+ST1-MB1` | ? | 3Y1A | Swivel valve coil: to pickup | ? |
| `=SWV+ST1-MB2` | ? | 3Y1B | Swivel valve coil: to dropdown | ? |
| `=LNK+ST1-BG1` | ? | 4S1 | IR receiver from the colour sorter; not fitted while 4S1 is `virtual` (spec ?4) | ? |
| `+ST2-KF1` | ? |  | ET 200SP IO device: IM 155-6 PN HF and its modules (station 2 spec, Components) | Siemens 6ES7 155-6AU01-0CN0 |
| `+OP4-XG1` | PNL2 |  | Control panel I/O, station 2: 8 I, 8 O | ? |
| `+ST2-XG2` | XMA2 |  | I/O terminal block, station 2: 8 I, 8 O | ? |
| `+ST2-QM1` | 0V1 |  | Valve island, station 2 | ? |
| `=PN2+OP4-SJ1` | ? | 0S1 | Start button, station 2 | ? |
| `=PN2+OP4-SJ2` | ? | 0S2 | Stop button, NC, station 2 | ? |
| `=PN2+OP4-SJ3` | ? | 0S3 | Key switch auto / manual, station 2 | ? |
| `=PN2+OP4-SJ4` | ? | 0S4 | Reset button, station 2 | ? |
| `=PN2+OP5-SJ5` | ? | 0S5 | Emergency stop, NC, station 2 | ? |
| `=PN2+OP5-SJ6` | ? | 0S6 | Batch button, NO, station 2 | ? |
| `=PN2+OP4-PF1` | ? | 0H1 | Start button lamp, station 2 | ? |
| `=PN2+OP4-PF2` | ? | 0H2 | Reset button lamp, station 2 | ? |
| `=PN2+OP4-PF3` | ? | 0H3 | Indicator lamp `Q1`, station 2 | ? |
| `=PN2+OP4-PF4` | ? | 0H4 | Indicator lamp `Q2`, station 2 | ? |
| `=PN2+OP4-PF5` | ? | 0H5 | No-part LED 1, station 2 | ? |
| `=PN2+OP4-PF6` | ? | 0H6 | No-part LED 2, station 2 | ? |
| `=MA2+ST2-BG1` | ? | 1S1 | Magazine cylinder extended, station 2 | ? |
| `=MA2+ST2-BG2` | ? | 1S2 | Magazine cylinder retracted, station 2 | ? |
| `=MA2+ST2-BG3` | ? | 1S3 | Magazine empty, station 2 | ? |
| `=MA2+ST2-MB1` | ? | 1Y1A | Magazine cylinder valve coil, station 2 | ? |
| `=GR2+ST2-BP1` | ? | 2S1 | Gripper vacuum switch, station 2 | ? |
| `=GR2+ST2-MB1` | ? | 2Y1A | Gripper valve coil: vacuum on, station 2 | ? |
| `=GR2+ST2-MB2` | ? | 2Y1B | Gripper valve coil: vacuum off, station 2 | ? |
| `=SW2+ST2-BG1` | ? | 3S1 | Swivel at pickup, station 2 | ? |
| `=SW2+ST2-BG2` | ? | 3S2 | Swivel at dropdown, station 2 | ? |
| `=SW2+ST2-MB1` | ? | 3Y1A | Swivel valve coil: to pickup, station 2 | ? |
| `=SW2+ST2-MB2` | ? | 3Y1B | Swivel valve coil: to dropdown, station 2 | ? |

## 3. Supply and protection

| Designation | Feeds | Rating |
|---|---|---|
| ? | Incoming supply to `+CAB1` | ? (?2) |
| `+CAB1-FC1` | `+CAB1-TC1` | ? |
| `+CAB1-TC1` | 24 V DC: `+CAB1-KE1`, `+OP1-XG1`, `+ST1-XG2`, `+ST1-QM1`, `=PNL+OP2-SJ5`, `=PNL+OP2-SJ6` | ? |
| ? | 24 V DC: `+ST2-KF1`, `+OP4-XG1`, `+ST2-XG2`, `+ST2-QM1`, `=PN2+OP5-SJ5`, `=PN2+OP5-SJ6` | ? (?9) |

## 4. Safety circuit

| Safety function | Devices | Cuts | Stop category |
|---|---|---|---|
| Emergency stop | `=PNL+OP2-SJ5`, `=PN2+OP5-SJ5` | Nothing in hardware: PLC inputs only, so a stop function each ([spec guide safety rule 8](../../../docs/spec-guide.md#safety-and-reliability-rules)). The commissioned program reads only `=PNL+OP2-SJ5`, for both stations ([program](plc/README.md#differences-from-the-spec)) | — |

## 5. Cables

| Cable | Type | From | To | Cores |
|---|---|---|---|---|
| `+CAB1-WG1` | ? | `+CAB1-KE1`, its own I/O | `+OP1-XG1` | ? |
| `+CAB1-WG2` | ? | `+CAB1-KE1`, SM 1223 | `+ST1-XG2` | ? |
| `+CAB1-WG3` | PROFINET, ? | `+CAB1-KE1`, PROFINET interface | `+ST2-KF1`, interface module | ? |
| `+ST2-WG1` | ? | `+ST2-KF1`, first DI and DQ module | `+OP4-XG1` | ? |
| `+ST2-WG2` | ? | `+ST2-KF1`, second DI and DQ module | `+ST2-XG2` | ? |
| ? | ? | Each sensor and coil | `+ST1-XG2` or `+ST1-QM1` | ? (?4) |
| ? | ? | Each sensor and coil of station 2 | `+ST2-XG2` or `+ST2-QM1` | ? (?4) |
| ? | 4 mm banana leads | `+OP2` | `+OP1-XG1` | ? (?6) |
| ? | 4 mm banana leads | `+OP5` | `+OP4-XG1` | ? (?6) |

## 6. Connections

One row per signal conductor so far; supply and 0 V conductors are added with section 3.

| From | To | Via | Size | Colour |
|---|---|---|---|---|
| `=PNL+OP1-SJ1:?` | `+OP1-XG1:O0` | ? | ? | ? |
| `=PNL+OP1-SJ2:?` | `+OP1-XG1:O1` | ? | ? | ? |
| `=PNL+OP1-SJ3:?` | `+OP1-XG1:O2` | ? | ? | ? |
| `=PNL+OP1-SJ4:?` | `+OP1-XG1:O3` | ? | ? | ? |
| `=PNL+OP2-SJ5:?` | `+OP1-XG1:O4` | banana lead | ? | ? |
| `=PNL+OP2-SJ6:?` | `+OP1-XG1:O5` | banana lead | ? | ? |
| `+OP1-XG1:I0` | `=PNL+OP1-PF1:?` | ? | ? | ? |
| `+OP1-XG1:I1` | `=PNL+OP1-PF2:?` | ? | ? | ? |
| `+OP1-XG1:I2` | `=PNL+OP1-PF3:?` | ? | ? | ? |
| `+OP1-XG1:I3` | `=PNL+OP1-PF4:?` | ? | ? | ? |
| `+OP1-XG1:I4` | `=PNL+OP1-PF5:?` | ? | ? | ? |
| `+OP1-XG1:I5` | `=PNL+OP1-PF6:?` | ? | ? | ? |
| `=MAG+ST1-BG1:?` | `+ST1-XG2:I1` | ? | ? | ? |
| `=MAG+ST1-BG2:?` | `+ST1-XG2:I2` | ? | ? | ? |
| `=GRP+ST1-BP1:?` | `+ST1-XG2:I3` | ? | ? | ? |
| `=SWV+ST1-BG1:?` | `+ST1-XG2:I4` | ? | ? | ? |
| `=SWV+ST1-BG2:?` | `+ST1-XG2:I5` | ? | ? | ? |
| `=MAG+ST1-BG3:?` | `+ST1-XG2:I6` | ? | ? | ? |
| `=LNK+ST1-BG1:?` | ? | ? | ? | ? |
| `+ST1-XG2:O0` | `=MAG+ST1-MB1:?` | ? | ? | ? |
| `+ST1-XG2:O1` | `=GRP+ST1-MB1:?` | ? | ? | ? |
| `+ST1-XG2:O2` | `=GRP+ST1-MB2:?` | ? | ? | ? |
| `+ST1-XG2:O3` | `=SWV+ST1-MB1:?` | ? | ? | ? |
| `+ST1-XG2:O4` | `=SWV+ST1-MB2:?` | ? | ? | ? |
| `=PN2+OP4-SJ1:?` | `+OP4-XG1:O0` | ? | ? | ? |
| `=PN2+OP4-SJ2:?` | `+OP4-XG1:O1` | ? | ? | ? |
| `=PN2+OP4-SJ3:?` | `+OP4-XG1:O2` | ? | ? | ? |
| `=PN2+OP4-SJ4:?` | `+OP4-XG1:O3` | ? | ? | ? |
| `=PN2+OP5-SJ5:?` | `+OP4-XG1:O4` | banana lead | ? | ? |
| `=PN2+OP5-SJ6:?` | `+OP4-XG1:O5` | banana lead | ? | ? |
| `+OP4-XG1:I0` | `=PN2+OP4-PF1:?` | ? | ? | ? |
| `+OP4-XG1:I1` | `=PN2+OP4-PF2:?` | ? | ? | ? |
| `+OP4-XG1:I2` | `=PN2+OP4-PF3:?` | ? | ? | ? |
| `+OP4-XG1:I3` | `=PN2+OP4-PF4:?` | ? | ? | ? |
| `+OP4-XG1:I4` | `=PN2+OP4-PF5:?` | ? | ? | ? |
| `+OP4-XG1:I5` | `=PN2+OP4-PF6:?` | ? | ? | ? |
| `=MA2+ST2-BG1:?` | `+ST2-XG2:I1` | ? | ? | ? |
| `=MA2+ST2-BG2:?` | `+ST2-XG2:I2` | ? | ? | ? |
| `=GR2+ST2-BP1:?` | `+ST2-XG2:I3` | ? | ? | ? |
| `=SW2+ST2-BG1:?` | `+ST2-XG2:I4` | ? | ? | ? |
| `=SW2+ST2-BG2:?` | `+ST2-XG2:I5` | ? | ? | ? |
| `=MA2+ST2-BG3:?` | `+ST2-XG2:I6` | ? | ? | ? |
| `+ST2-XG2:O0` | `=MA2+ST2-MB1:?` | ? | ? | ? |
| `+ST2-XG2:O1` | `=GR2+ST2-MB1:?` | ? | ? | ? |
| `+ST2-XG2:O2` | `=GR2+ST2-MB2:?` | ? | ? | ? |
| `+ST2-XG2:O3` | `=SW2+ST2-MB1:?` | ? | ? | ? |
| `+ST2-XG2:O4` | `=SW2+ST2-MB2:?` | ? | ? | ? |

## 7. Open questions

- [ ] **?1** Is there a control cabinet, or is the PLC mounted on the station plate? Locations,
  `+CAB1`. No source. Assumed: a cabinet `+CAB1`.
- [ ] **?2** What feeds the station: mains to the cabinet, or 24 V DC from the customer? Supply,
  rating `?`. No source.
- [ ] **?4** Which connector and pin does each sensor and coil use, and through which cable?
  Connections, terminals `:?`. No source.
- [ ] **?5** Are `BG`, `BP`, `MB` and `QM`, `SJ` for the emergency stop, and `KF` for the
  ET 200SP, the right IEC 81346-2:2019 codes? Devices; marked "verify" in the guide's letter
  codes.
- [ ] **?6** How many banana leads does each button box take, and where does it get its 24 V:
  from PNL2's sockets or from the supply? Cables. Source: the box is wired to the front of the
  panel; the final TIA project (2026-12-01) has both buttons of each box as inputs, station 1's
  at `%I0.4`, `%I0.5` and station 2's at `%I3.4`, `%I3.5`. Assumed: PNL2 `O4` and `O5`.
- [ ] **?8** Does the panel show its spare outputs `I4` and `I5` on LEDs of its own, or are LEDs
  plugged into their sockets? Devices `=PNL+OP1-PF5`, `-PF6`. Request: "LED-idena võib kasutada
  reservväljundeid esipaneelil". Assumed: the panel has an LED on each spare output.
- [ ] **?9** Where is the ET 200SP mounted, and what feeds station 2 with 24 V? Locations
  `+ST2`, Supply. Source: the final TIA project (2026-12-01) has the ET 200SP but says nothing of
  where it sits. Assumed: on the station 2 plate.
