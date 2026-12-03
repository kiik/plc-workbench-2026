# magazine-swivel

PLC program for the magazine and swivel station ([spec](../magazine-swivel.spec.md)): a Siemens
S7 program kept as TIA Portal external sources. The folders mirror the PLC's tree in TIA Portal.
The sources are extracted from the station's final TIA Portal V16 project, as commissioned on
2026-12-01: the blocks' interfaces and code are the PLC's, except `Startup`, which the repo
finished (below) and which is not on the PLC yet.
Comments in the declarations and before a block are the repo's, since the extraction does not
recover them. Commissioning changed the program against the spec;
[Differences from the spec](#differences-from-the-spec) lists each change.

| Path | TIA Portal | Contents |
|---|---|---|
| [`PLCTags/IOTable.csv`](PLCTags/IOTable.csv) | PLC tags → I/O Table | Station 1's tags, one per I/O list row: `Name;DataType;Address;Comment`, the comment being the spec's tag and description |
| [`PLCTags/RemoteIOTable.csv`](PLCTags/RemoteIOTable.csv) | PLC tags → Remote I/O Table | Station 2's tags, on the ET 200SP: station 1's names with `(1)` |
| [`PLCTags/DefaultTagTable.csv`](PLCTags/DefaultTagTable.csv) | PLC tags → Default tag table | The clock memory tags TIA Portal creates, and `Tag_1` |
| [`ProgramBlocks/Devices/`](ProgramBlocks/Devices/) | Program blocks → Devices | One FB per kind of actuator, below |
| [`ProgramBlocks/Sequences/`](ProgramBlocks/Sequences/) | Program blocks → Sequences | [`CapsFeeder.scl`](ProgramBlocks/Sequences/CapsFeeder.scl): FB with the step table, its signals and counters as parameters; [`CapsFeeder_DB.db`](ProgramBlocks/Sequences/CapsFeeder_DB.db), [`CapsFeeder_DB_2.db`](ProgramBlocks/Sequences/CapsFeeder_DB_2.db): its instance DBs, station 1 and 2 |
| [`ProgramBlocks/Statistics/`](ProgramBlocks/Statistics/) | Program blocks → Statistics | [`Statistics_DB.db`](ProgramBlocks/Statistics/Statistics_DB.db): global DB with the spec's counters, passed to both `CapsFeeder` calls by `Main` |
| [`ProgramBlocks/OrganizationBlocks/`](ProgramBlocks/OrganizationBlocks/) | Program blocks → Organization blocks | [`Startup.scl`](ProgramBlocks/OrganizationBlocks/Startup.scl) (OB100); [`Main.scl`](ProgramBlocks/OrganizationBlocks/Main.scl) (OB1), which calls `CapsFeeder` once per station with its tags and the counters |

A new block goes in the group folder it has in TIA Portal, one block per file: `.scl` for code
blocks, `.db` for data blocks, `.udt` for PLC data types.

## Sequences

`CapsFeeder` reaches no global tag or DB, except one: it sets `"LNK_NextReady"`, station 1's
permit, to 1 in every call ([below](#differences-from-the-spec)). Each signal of the spec's I/O list is a parameter with
the spec's symbol as its name: inputs and `Clock_1Hz` in `VAR_INPUT`, lamps and coils in
`VAR_OUTPUT`, and the counters in `VAR_IN_OUT`, so the caller keeps them in its own retentive DB.
`Main` wires each parameter to the tag of the same name.

`Main` calls it twice. Station 1 is `"CapsFeeder_DB"` with the spec's tags. Station 2 is
`"CapsFeeder_DB_2"` with the `(1)` tags at `%I3.0`–`%I4.6` and `%Q3.0`–`%Q4.4`. Station 2 uses
station 1's emergency stop, Batch button and clock, and the same `Statistics_DB`, so each counter
is the sum of both stations. Station 2 has its own [spec](../magazine-swivel-2.spec.md); its I/O is
on an ET 200SP over PROFINET.

## Devices

A device block drives one actuator the way its valve works. It takes the actuator's commands,
interlocks and end sensors as parameters and returns its coils, position and diagnostics. The
interlock is ANDed onto the coil inside the block, so it holds in every step; the two coils of a
valve are never on together.

| Block | Valve | Coils off | Used for |
|---|---|---|---|
| [`CylSpringReturn`](ProgramBlocks/Devices/CylSpringReturn.scl) | 5/2 single solenoid, spring return | Drives to Rest; the PLC cannot stop it | `Mag`: 1A1, Work = retracted, Rest = extended |
| [`CylClosedCentre`](ProgramBlocks/Devices/CylClosedCentre.scl) | 5/3 closed centre | Stops where it is | `Swivel`: 3A1, A = pickup, B = dropdown |
| [`VacuumGripper`](ProgramBlocks/Devices/VacuumGripper.scl) | Vacuum-on and vacuum-off coils (spec ?3) | Vacuum not held (assumed) | `Grp`: 2A1 |

Diagnostics, for a watch table or an HMI: `AtWork`/`AtRest`, `AtA`/`AtB` (one end sensor on, the
other off), `SensorFault` (both end sensors on), `CmdFault` (both coils commanded), `Moving`, and
the last travel time in each direction (`TimeWork`, `TimeA`, …) for tuning timeouts and spotting a
slowing cylinder. `VacuumGripper.FilterTime` (50 ms) is how long the vacuum switch must hold a
state before `Gripped` follows it, so a flicker is not taken for a lost part; set it on test.

In the commissioned `CylClosedCentre`, no line sets `SensorFault`, so it stays 0 for the swivel. `CylSpringReturn` does set its `SensorFault`. `CapsFeeder` reads neither.

## Importing into TIA Portal

1. PLC properties → System and clock memory: clock memory byte at `MB0`. `Clock_1Hz` is `%M0.5`.
2. PLC tags: add the tag tables "I/O Table" and "Remote I/O Table", and create the tags of each
   file in its table, and `Tag_1` in the default tag table; its clock tags come with step 1. TIA Portal does
   not import CSV; paste the columns into the table, or convert the file to its `.xlsx` tag
   import format.
3. Program blocks → External source files → Add new external file, in this order, then Generate
   blocks from source on each: `CylSpringReturn.scl`, `CylClosedCentre.scl`, `VacuumGripper.scl`,
   `Statistics_DB.db`, `CapsFeeder.scl`, `CapsFeeder_DB.db`, `CapsFeeder_DB_2.db`,
   `Startup.scl`, `Main.scl`. A block must exist before a block that uses it.

`Statistics_DB` holds the spec's counters (section 5) for the customer to read. It is retentive, so
the counts survive a power loss, but a download that reinitialises it sets them to 0: read them
before every download.

`Main` is LAD in the project, three networks;
[`Main.lad.xml`](ProgramBlocks/OrganizationBlocks/Main.lad.xml) holds them in the TIA Openness
`FlgNet` schema, and `Main.scl` is their SCL equivalent. Generated from `Main.scl`, `Main` becomes an
SCL block.

`Startup` switches off every output of both stations, lamps and coils, before the first scan. On
the PLC it is still the project's unfinished block, which switches off only station 1's; the
repo's takes effect at the next download. Agents do not download to the PLC or set
`LNK_NextReady` on a running machine ([PLC guide rule 7](../../../../docs/plc-guide.md#rules)).

## Differences from the spec

`CapsFeeder` is the spec's step table (section 5): its steps, outputs, interlocks, timeouts, Stop
and pause, auto/manual, batch and counters. Where it goes further or falls short:

| Item | Spec | Program |
|---|---|---|
| Step numbers | `S0`, `S1`…`S10`, `S90`…`S92`, `S99` | Ten times the spec's, so a step can be inserted between two; the suffixes are the spec's. `S0_Ready` is `S00_Ready`, `S1_MagRetract` is `S10_MagRetract`, `S10_WaitPart` is `S100_WaitPart`. So `S90_MagEmpty` is the spec's `S9_MagEmpty`, and the spec's `S90_HomingRequired` is `S900_HomingRequired`. Below, a step given by number alone is the spec's |
| Key switch | `PNL_Manual` | `PNL_ManualMode`: tag and parameter |
| `S0_Ready`, not Home | → `S90_HomingRequired` | → `S990_Alarm`: Reset, then homing |
| `S5_WaitNextReady` and `LNK_NextReady` | Waits for the permit 4S1, `virtual`, default 0 (?4) | Does not wait: the test is commented out, so S5 goes on to S6 at once. The permit is memory bit `%M10.1`, and `CapsFeeder` sets it to 1 in every call, both stations' |
| Timeouts | 3 s | 5 s (`MoveTimeout`) |
| Vacuum off, S7 and S92 | 50 ms | 100 ms (`SettleTime`) |
| `CyclesTotal`, `CyclesSuccTransported`, `CyclesDetailsLost` | `DInt`; every counter stops at its type's maximum | `Int`. `CyclesDetailsLost` is checked against the `DInt` maximum, so after 32 767 it wraps to −32 768; the others stop at 32 767 |
| `CyclesSuccTransported` | S7 → S8 | Never counted |
| Station 2 emergency stop and Batch | Its own: `PN2_EStopOk`, `PN2_BatchSelected` ([station 2 spec](../magazine-swivel-2.spec.md)) | Station 1's `PNL_EStopOk` and `PNL_BatchSelected`. Station 2's `PNL_EStopOk(1)` (`%I3.4`) and `PNL_BatchSelected(1)` (`%I3.5`) are not read: its emergency stop stops nothing. Station 2's permit `LNK_NextReady(1)` (`%M10.2`) is passed in but not read either |
| Station 2 symbols | `PN2_StartButton`, `MA2_CylExtended`, … ([station 2 spec](../magazine-swivel-2.spec.md)) | Station 1's names with `(1)`: `PNL_StartButton(1)`, `MAG_CylExtended(1)`, … |
| Interlocks | `MAG_CylRetract` only while `SWV_AtDropdown`; `SWV_ToPickup` only while `MAG_CylExtended` | The same, and only while the opposite end sensor is off: a sensor stuck on blocks the move instead of letting it collide |
| `GRP_PartGripped` | Read directly | Filtered by `VacuumGripper.FilterTime` (50 ms) in S4, S5, S6 |
| `Tag_1` | — | Memory bit `%M11.0`, set by `Main` network 3 while the emergency stop is pressed; nothing reads it |
