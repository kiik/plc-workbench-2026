# PLC guide

How to lay out a PLC program: one per machine, `customers/<customer>/<machine>/plc/`, next to the
spec it implements. The program is a Siemens S7 program kept as TIA Portal external sources, so
it can be read, diffed and reviewed in git; TIA Portal compiles it and downloads it. Example:
[`magazine-swivel`](../customers/naidis-metall/magazine-swivel/plc/).

## Layout

The folders mirror the PLC's tree in TIA Portal, so a block is found where it is in the project.
One machine is one PLC, so there is no folder for the PLC itself.

| Path | Contents |
|---|---|
| `README.md` | The blocks, the order to import them in, PLC settings they rely on (clock memory), and where the program differs from the spec |
| `PLCTags/<table>.csv` | One file per tag table, named as the table without spaces and `/` (`I/O Table` → `IOTable.csv`): `Name;DataType;Address;Comment`. The only place with addresses |
| `ProgramBlocks/<group>/` | One block per file, in the group it has in TIA Portal: `.scl` code blocks (FB, FC, OB), `.db` data blocks, `.udt` PLC data types; an instance DB next to its FB |

Group the tags by where their signals are wired: `I/O Table` for the CPU and its modules,
`Remote I/O Table` for an IO device on PROFINET (one table per device if there are several). The
default tag table keeps what TIA Portal creates there, such as the clock memory tags.

Group the blocks by what they do: `Devices` for reusable blocks of one actuator or sensor,
`Sequences` for step sequences, `OrganizationBlocks` for OBs. A block written in LAD or FBD in TIA
Portal is kept as its SCL equivalent, with the original networks next to it as `<block>.lad.xml`.

## Rules

1. The logic is the spec's step table, implemented as in
   [Implementing](spec-guide.md#implementing). Step and symbol names are the spec's. Where the
   program differs, its README lists each difference.
2. Blocks reach I/O only through global tags; only `PLCTags/` has addresses.
3. Every I/O row of the spec is a tag in `PLCTags/` with the spec's symbol as its name, and its
   tag and description as its comment (`0S1 Start button: 1 = pressed`).
4. Blocks take their signals as parameters, so one block serves every machine, station or
   actuator of its kind. A sequence block's parameters are named as the spec's symbols: inputs
   in `VAR_INPUT`, outputs in `VAR_OUTPUT`, and anything kept in a global DB, such as counters,
   in `VAR_IN_OUT`. A `Devices` block applies the interlocks to its coils; the sequence writes
   its outputs per step through these blocks
   ([With device blocks](spec-guide.md#with-device-blocks)). OB1 calls each sequence once per
   station, wiring each parameter to the tag of the same name, and does nothing else.
5. Steps are local `Int` constants valued like the step (`S90_HomingRequired` = 90), so the step
   variable holds the step itself.
6. The repo mirrors the PLC. After commissioning, the program is taken back from the final TIA
   project, and the README lists where it differs from the spec. A change to the spec's control
   section changes the program in the same commit.
7. Agents do not download to a PLC, go online or force signals
   ([spec rule 4](spec-guide.md#rules)). A person downloads from TIA Portal and tests on the bench
   or the machine, as the project plan says.
