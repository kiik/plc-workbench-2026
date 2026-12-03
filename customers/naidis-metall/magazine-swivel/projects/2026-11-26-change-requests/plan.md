# Magazine and swivel station: project plan

Status: planning

Demo scenario: the customer, its parts, people and dates are fictional. The station is the one in
the [spec](../../magazine-swivel.spec.md) and its [electrical spec](../../magazine-swivel.electrical.md);
the program is [`plc/`](../../plc/). This is the station's second project, after the
[first install](../2026-10-29-first-install/plan.md).

## 1. Brief

After the first install the customer sent five change requests, numbered 2.1–2.5 as in their
list. Today Stop ends an auto run at the end of the cycle, a Start with an empty magazine shows
only the `Q2` lamp, the emergency stop 0S5 is not wired, the sorter's permit has no terminal, and
the station keeps no counts.

| Customer asked for | Answered by |
|---|---|
| 2.1 "Start neither cycle without a part in the magazine. A Start with none shows two LEDs blinking in turn, like a level crossing, until Start is pressed with a part there." | `S0_Ready` → `S9_MagEmpty` on `MAG_MagazineEmpty`; 0H5 `PNL_NoPartLed1` (blink) and 0H6 `PNL_NoPartLed2` (alternate) in S9; S9 is left only by Start↑ with a part |
| 2.2 "Stop halts the transport where it is, without dropping the part; Start continues. In auto, Stop ends the run after the current cycle." | Stop sets Paused and StopReq (spec section 5); S8 → S0 on StopReq |
| 2.2 "An emergency stop in a separate box, NC, on a free panel input, fed 24 V over banana leads; reset as before." | 0S5 `PNL_EStopOk` on PNL2, box `+OP2`; any step → S90, Reset↑ homes |
| 2.3 "A NO button in a separate box selects a batch of 4 cycles in auto. If the fourth part is missing and Stop was not pressed, wait for it, transport it, then stop." | 0S6 `PNL_BatchSelected` in the same box `+OP2`, Batch and BatchCount; `S10_WaitPart` |
| 2.4 "Transport only with the next station's permit, an internal variable, not a physical input; decide where the manipulator waits for it." | `LNK_NextReady`, address `virtual`; the station waits in `S5_WaitNextReady` |
| 2.5 "Reliable counts to pay the operator by, in a new DB `StatisticsDB`: at least three of `CyclesTotal`, `CyclesInManual`, `CyclesInAuto`, `CyclesDetailsFed`, `CyclesSuccTransported`, `CyclesDetailsLost`, `AmountOfESTOP`." | All seven, spec section 5 counters, in the retentive `Statistics_DB` |

The waiting position for 2.4 is at pickup with the part gripped. The swivel's dropdown position is
the sorter's infeed, so the turn to dropdown is
the handover and must not start without the permit. At pickup the part is held under vacuum,
which `GRP_PartGripped` checks while the station waits, and the magazine cylinder is interlocked
against the swivel there.

## 2. Team

| Role | Who | Responsible for |
|---|---|---|
| Project lead | Integrator | This plan, the customer contact, the trial day |
| Controls engineer | Integrator | Spec, PLC program, bench test, downloading on site |
| Production manager | Näidis Metall | Approving the spec changes and the counts, the emergency stop decision |
| Setter | Näidis Metall | The sorter's test program, accepting the station at the sorter |
| Electrician | Näidis Metall | The button box with the emergency stop and the batch button, and its leads |

## 3. Goal

The operator can stop the station in the middle of a cycle without losing a cap and carry on with
Start, run it in batches of four, and sees at once when Start finds the magazine empty. An
emergency stop box stops it from any step. The customer reads, from the PLC, counts of the
station's work that they trust enough to pay the operator by.

## 4. Result

In priority order:

1. The production manager has decided whether 0S5 may stay a stop function read by the PLC only,
   or a hardware emergency stop is added before the station runs with it.
2. 0S5 pressed in each step S1–S8 ends in `S90_HomingRequired`; Reset↑ homes only once it is
   released.
3. Stop in each step S1–S7, in auto and in manual, holds the station with no cap dropped; Start
   resumes; an auto run then ends in `S0_Ready`.
4. Start with an empty magazine blinks 0H5 and 0H6 in turn until Start is pressed with a cap.
5. A batch ends in `S0_Ready` after the spec's batch size; one cap short, it waits in
   `S10_WaitPart` and finishes when the last cap is loaded.
6. With `LNK_NextReady` at 0 the station holds the cap at pickup; at 1 it hands it on.
7. Every counter matches a hand count over a bench run and keeps its value over a power cycle.
8. The spec has no open question from this project (?7, ?8; electrical ?8), and TIA Portal
   compiles the sources.

## 5. Constraints

- The sorter runs two shifts on weekdays; the station is changed on a Saturday, with Sunday in
  reserve, and the sorter runs on Monday with or without the changes.
- The emergency stop and the batch button come in one button box in front of the panel, on 4 mm
  banana leads; nothing is wired inside the panel or the cabinet.
- The sorter's permit stays a PLC variable (2.4); the IR receiver is not fitted in this project.
- The counter names and types are the customer's (2.5).
- Trials run only on the sorter's test program, as in the first install.

## 6. Activities

### 6.1 Preparation

| Activity | Owner | NLT |
|---|---|---|
| Review the spec changes with the production manager: pause, batch, the no-part LEDs and when each counter counts; record it in the status line | Controls engineer, production manager | 2026-11-30 |
| Decide whether 0S5 stays a stop function read by the PLC only | Production manager | 2026-11-30 |
| Agree that the `Int` counters stop at 32 767 (weeks of two-shift running for `CyclesInAuto`), or change them to `DInt` | Project lead, production manager | 2026-11-30 |
| At the panel and the button box: answer spec ?7 and ?8 and electrical ?8; apply the answers, the commit naming the evidence | Electrician, controls engineer | 2026-12-01 |

Prerequisites: the customer's requests are in the spec, with the open questions above.

End result: the spec is reviewed, the emergency stop is decided, and the counter types are agreed.

### 6.2 Program and bench test

| Activity | Owner | NLT |
|---|---|---|
| Import the sources into a copy of the station's TIA Portal project, in the order of the [program README](../../plc/README.md#importing-into-tia-portal), and compile | Controls engineer | 2026-12-02 |
| Run the [bench test record](bench-test.md) on PLCSIM or the workshop PLC | Controls engineer | 2026-12-03 |
| Update the operating card: Stop pauses and Start resumes; the batch button; the no-part LEDs; `Q2` blinking in a batch | Controls engineer | 2026-12-03 |

Prerequisites: preparation is done.

End result: the program compiles and passes every bench scenario; the operating card is ready.

### 6.3 On the station

Saturday 2026-12-05, reserve Sunday 2026-12-06.

| Activity | Owner | NLT |
|---|---|---|
| Archive the running TIA Portal project, so the first-install program can be put back | Controls engineer | 2026-12-05 |
| Connect the button box on its banana leads; I/O check of 0S5, 0S6, 0H5 and 0H6 ([record](bench-test.md#1-io-check)) | Electrician, controls engineer | 2026-12-05 |
| Download the program (by the controls engineer, never by an agent) | Controls engineer | 2026-12-05 |
| Repeat the bench scenarios on the station, the sorter on its test program ([record](bench-test.md#2-scenarios)) | Controls engineer, setter | 2026-12-05 |
| Counted run: count caps by hand, compare with `Statistics_DB`, switch the PLC off and on, compare again ([record](bench-test.md#3-counters)) | Controls engineer, setter | 2026-12-06 |
| Empty the sorter's bins and switch it back to production; the setter checks it | Setter | 2026-12-06 |

Prerequisites: the bench test passed. The electrician and setter are confirmed two days before.

End result: result lines 2–7 are true on the station; the sorter is back in production.

### 6.4 Handover

| Activity | Owner | NLT |
|---|---|---|
| Train each shift's operators with the operating card | Project lead | 2026-12-07 |
| Show the production manager how to read `Statistics_DB`, and that a download which reinitialises it sets the counts to 0 | Controls engineer | 2026-12-07 |
| Write the retrospective (section 8) | Project lead | 2026-12-11 |

End result: the operators use pause and batch; the customer reads the counts; the plan is closed.

## 7. Risks

### The emergency stop cuts nothing in hardware

0S5 is a PLC input only, as requested. If the PLC hangs, or a coil sticks, pressing it does
nothing.

- Likelihood: certain, as specified. Impact: high; it is a stop function, not an emergency stop.
- Mitigable: fully, by a hardware circuit that cuts the coils or the air.
- Countermeasures: the production manager decides before the trial day (result line 1); the
  operating card calls it a stop function until a hardware circuit exists.

### A batch starts moving when a cap is loaded

In `S10_WaitPart` the station runs on as soon as the magazine sees a cap, without Start.

- Likelihood: medium. Impact: medium; the operator's hand is at the magazine as the pusher moves.
- Mitigable: partly.
- Countermeasures: check on the station that the pusher cannot be reached while loading from the
  top; `Q2` blinks and the Start lamp is on while it waits; train operators on it.

### Counts are lost or disputed

The operator's pay depends on them. A download that reinitialises `Statistics_DB` sets them to 0,
and the `Int` counters stop at 32 767.

- Likelihood: medium. Impact: high.
- Mitigable: fully.
- Countermeasures: agree the types (6.1); read and record the counts before every download; the
  counted run checks each counter against a hand count (6.3).

### A paused cap drops

During a long pause the vacuum may leak away.

- Likelihood: low. Impact: medium; `S99_Alarm` from S5 or S6, counted as lost.
- Mitigable: partly.
- Countermeasures: hold a pause for ten minutes in S5 and in S6 on the bench.

### The station seems stuck with a cap at pickup

`LNK_NextReady` is 0 after every start-up until someone sets it.

- Likelihood: high in the first days. Impact: low; no cap is lost.
- Mitigable: fully.
- Countermeasures: the operating card says how to set it from the watch table; spec ?4 tracks
  fitting the IR receiver.

## 8. Retrospective

Not written yet: due 2026-12-11, by the project lead (6.4), from the
[bench test record](bench-test.md) and the team's notes. The questions are the
[plan guide's](../../../../../docs/plan-guide.md#retrospective).
