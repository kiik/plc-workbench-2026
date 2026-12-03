---
name: tia-extract
description: Bring a PLC program kept as source files up to date from a TIA Portal V16 project (.ap16 folder) without TIA Portal. Use when given a TIA project from site and asked to extract its blocks, tags, tag tables, networks or hardware, or to make the sources match what was commissioned.
---

# Extracting a TIA Portal project

The procedure and the rules. The file format is in [tia-plf-format.md](tia-plf-format.md); the
probes are [tia_inspect.py](tia_inspect.py), on the decoding library [tia_plf.py](tia_plf.py).
Python 3, standard library only; no TIA Portal or Windows needed. Where the sources go is the
target repo's layout; in this repo, the [PLC guide](../../docs/plc-guide.md).

## Rules

1. **Mirror, don't fix.** The sources record what runs on the PLC. Take the site's code as it
   is, even where it looks wrong: a bypassed wait, a test coil, an overflow, an input nothing
   reads. List each difference from the spec in the program's README and tell the user which
   ones look unintended. Change the spec only on evidence, or if the user asks.
2. **Say what is verified.** Each statement in the sources and in your report rests on the
   project or is marked as unverified. What the project does not give is listed in the format
   notes, "Not decoded yet".
3. **The project stays private.** Work in a scratch folder outside the repo. Never commit the
   project, your dumps or text quoted from them. Names of people or user accounts in the project
   (`Logs/`, comments, block authors, the search index) go nowhere: not in files, commit messages
   or reports.
4. **Read only.** Do not open the project in TIA Portal and save it, download to a PLC, go
   online, force or set signals.
5. **Change and commit only when asked.** The commit message names the project and its date as
   the evidence for each changed value.

## Procedure

### 1. Run the probes

The project folder is the one that holds `System/PEData.plf`. Run each command once into the
scratch folder and work from the files. Use `-I`, since the input is foreign data; any Python 3
will do (`python3`, `python`, `py -3`, `uv run python`):

```sh
python3 -I <this folder>/tia_inspect.py <project folder> <command> > <scratch>/<command>.txt
```

| Command | Gives |
|---|---|
| `bodies <dir>` | Every stored SCL body, `body_NNN.scl`, in store order |
| `interfaces` | Parameter lists, member groups and section roots |
| `constants` | The last value of each constant, and older start values |
| `networks` | Every LAD network with its pins and operands (names unconfirmed, step 4) |
| `tags` | Tags the blocks use: type, address, last-modified time |
| `tagtables` | Every tag by tag table, with address and comment |
| `hardware` | The CPU, IO devices and modules of the newest station list; order numbers |
| `index` | Every object in the project's search index, with its parent |
| `find <text>` | Where a name or value occurs, with context |

If `bodies` prints `unhandled tokens`, add them to `OPS` or `KW` in `tia_plf.py` and run it
again.

### 2. Find the current copy of each block

The store keeps old revisions, so each block appears several times.

1. Group the bodies by block: the `#names` each body uses against each block's declared names.
2. Take the last body in store order, and check it:
   - the copies just before it are identical to it (a save usually leaves 2–3);
   - each `#name` it uses is in the last interface of that block;
   - each constant it uses has a value among the last `constants`;
   - for a LAD block, the last ID table lists every operand its networks use.
3. If a check fails, compare it with the next-to-last copy and report which one you took and
   why. Do not merge copies.

### 3. Compare with the sources

Make a list of every difference before editing anything; it becomes the README's table and the
report.

- **Blocks:** diff each current body against the source's, the body only (`BEGIN` to
  `END_FUNCTION_BLOCK` or `END_ORGANIZATION_BLOCK`; a pattern ending at `END_` stops at the first
  `END_IF`). Compare the interface the same way: names, sections, types, constant values.
- **Tags:** compare `tagtables` with the tag files: each tag in its table, address, type. A tag
  in `tagtables` but not in `tags` is one no block uses.
- **Hardware:** compare `hardware` with the spec's components: the CPU, and each IO device with
  its modules. A module's start byte comes from the tags wired to it, marked as inferred.

### 4. LAD networks

A `RefId` means something only in its own block. For each LAD block:

1. Find the block's newest ID table: the `<ID N= S="Global" RID=>` records that name its
   operands.
2. Collect `<C NID=network [AK="Write"]>` from those records: the networks, the operands of
   each, and which ones it writes.
3. Resolve each network's `ORef RefId` through that table and check it against step 2.
4. Order the networks by `NID`.

The `networks` command guesses names from the records just before each network; treat them as
unconfirmed until steps 1–3 agree.

### 5. Write the sources

- **Code blocks:** the existing header and declaration comments, edited to the site's
  interface; the site's body verbatim, comments included. A comment before the block keyword
  says it was extracted, from which project and date, and that the body is unedited. Raise the
  `VERSION` of each changed block.
- **LAD blocks:** the stored networks as `<block>.lad.xml`, and their SCL equivalent as
  `<block>.scl`.
- **Data blocks:** members and start values from the store; a new instance DB follows its
  sibling's layout. Rename a file with `git mv` when the block was renamed.
- **Tags:** one file per tag table, named as the table without spaces and `/`, rows as in
  `tagtables`. The index gives comments as lowercased words; write them as the spec spells them.

### 6. README and report

Update the program's README: what was extracted and when, the block and tag table lists, the
import order, and one row in "Differences from the spec" per difference from step 3. Then tell
the user:

- what changed in the sources;
- the differences that look unintended (test code, bypassed checks, unread inputs, overflows),
  safety-related ones first;
- what could not be verified;
- that nothing was compiled in TIA Portal.
