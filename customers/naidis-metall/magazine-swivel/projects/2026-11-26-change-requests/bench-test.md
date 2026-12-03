# Magazine and swivel station: bench test record

Status: blank, filled in on the bench by 2026-12-03 and on the station from 2026-12-05
([plan](plan.md), 6.2 and 6.3).

Each check is written down when it is done: `ok`, or what was found and what was done about it,
with the role and date. A value changed on test goes into the [spec](../../magazine-swivel.spec.md)
in a commit that names the row here as its evidence.

## 1. I/O check

Air off. Each input operated by hand and seen in the PLC; each LED switched from the PLC and seen.

| Tag | Result | By |
|---|---|---|
| 0S5: released reads 1; pressed and lead unplugged read 0 | | |
| 0S6: pressed reads 1; released and lead unplugged read 0 | | |
| 0H5 | | |
| 0H6 | | |

## 2. Scenarios

| Scenario | Bench | Station | By |
|---|---|---|---|
| Start with an empty magazine, auto and manual: S9, 0H5 and 0H6 blink in turn | | | |
| A cap loaded in S9: the LEDs keep blinking; Start↑ starts S1 and they stop | | | |
| Stop in S1, S2, S3, S4, S5, S6 and S7 in auto: the step holds, the swivel stops where it is, no cap drops, the Start lamp blinks | | | |
| Start after each of those: the cycle finishes, then S0 | | | |
| Stop in the turn in manual: holds; Start finishes the cycle, then S0 | | | |
| Stop held down and Start pressed: nothing moves | | | |
| Ten-minute pause in S5 and in S6: the cap is still held | | | |
| Emergency stop in each of S1–S8: all coils off, S90 | | | |
| Emergency stop while paused: S90 | | | |
| Reset with the emergency stop still pressed does nothing; released, Reset↑ homes to S0 | | | |
| Auto without batch, full magazine: runs until empty, then S9 | | | |
| Batch, full magazine: four cycles, then S0 | | | |
| Batch with three caps: S10 after the third, `Q2` blinks; a fourth cap loaded is handed on, then S0 | | | |
| Batch with three caps, Stop in S10: S0 | | | |
| Batch button pressed with the key switch on manual: one cycle | | | |
| `LNK_NextReady` at 0: the cap is held at pickup in S5; set to 1, it is handed on | | | |
| Cap pulled off the gripper in S5 and in S6: S99 | | | |

## 3. Counters

Clear `Statistics_DB` from a watch table, run the scenarios below, count by hand, then compare.
Then switch the PLC off and on and compare again.

| Run | Counted by hand |
|---|---|
| Manual cycles | |
| Auto cycles, plain and batch | |
| Caps pulled off the gripper in S5 or S6 | |
| Emergency stop presses | |

| Counter | Expected | Read | After power cycle | By |
|---|---|---|---|---|
| `CyclesTotal` | | | | |
| `CyclesInManual` | | | | |
| `CyclesInAuto` | | | | |
| `CyclesDetailsFed` | | | | |
| `CyclesSuccTransported` | | | | |
| `CyclesDetailsLost` | | | | |
| `AmountOfESTOP` | | | | |
