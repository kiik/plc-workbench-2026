# plc-workbench

How an industrial automation project is built, from the customer's request to a commissioned
machine, as documents kept in git. A machine has a spec (what it does), an electrical spec (how it
is wired), a PLC program (Siemens TIA Portal sources) and a plan per project. The guides in
`docs/` say how to write each one, precisely enough for a student or an AI agent to follow, and
the machine here is their worked example.

```
customers/<customer>/<machine>/          a machine: what one PLC controls
  <machine>.spec.md                      what it does: I/O list, step table   (spec guide)
  <machine>-<n>.spec.md                  a further station on the same PLC    (spec guide)
  <machine>.electrical.md                devices, cables, connections         (electrical guide)
  sources/                               drawings, labels, notes the specs are taken from
  plc/                                   the program, as TIA Portal sources   (PLC guide)
  projects/<YYYY-MM-DD>-<project>/       one folder per project on the machine (plan guide)
    plan.md                              request, people, dates, risks, retrospective
docs/                                    the guides
skills/                                  agent skills, such as reading a TIA Portal project
```

The specs and the program belong to the machine and change with it. A plan belongs to one
project and is closed when the project ends.

| Guide | Covers |
|---|---|
| [Spec guide](docs/spec-guide.md) | Modules, components, I/O list, step table, safety rules |
| [Electrical guide](docs/electrical-guide.md) | IEC 81346 designations, devices, supply, cables, connections |
| [PLC guide](docs/plc-guide.md) | Laying out `plc/` as TIA Portal sources; rules for blocks and tags |
| [Plan guide](docs/plan-guide.md) | Brief, team, activities, risks, retrospective |

The example is the demo customer `naidis-metall`, machine
[`magazine-swivel`](customers/naidis-metall/magazine-swivel/): a magazine and swivel station on an
S7-1200, with a second station on an ET 200SP over PROFINET.

| Document | |
|---|---|
| [Station 1 spec](customers/naidis-metall/magazine-swivel/magazine-swivel.spec.md) | The station, its I/O and its step table |
| [Station 2 spec](customers/naidis-metall/magazine-swivel/magazine-swivel-2.spec.md) | The second station: its own I/O, station 1's step table |
| [Electrical spec](customers/naidis-metall/magazine-swivel/magazine-swivel.electrical.md) | Both stations' devices and wiring |
| [Program](customers/naidis-metall/magazine-swivel/plc/) | As commissioned, with its differences from the spec |
| Plans | [First install](customers/naidis-metall/magazine-swivel/projects/2026-10-29-first-install/plan.md), [change requests](customers/naidis-metall/magazine-swivel/projects/2026-11-26-change-requests/plan.md) |

Read them in that order: spec, electrical spec, program, then a plan to see how the work was
organised.

## License

Copyright 2026 Meelik Kiik. Licensed under [Apache-2.0](LICENSE).
