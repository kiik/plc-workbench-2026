# TIA Portal V16 project store: format notes

What is known about `System/PEData.plf`, the object store of a TIA Portal V16 project (`.ap16`
folder), and `IM/SearchIndex`, its search index, as far as they are needed to read program
blocks, PLC tags and hardware without TIA Portal. Found by inspection of S7-1200 projects;
Siemens does not document them. Each statement was observed in every project inspected so far,
unless marked **[inferred]**: it fits the data but is not tested against TIA Portal.

The procedure that uses these notes is [SKILL.md](SKILL.md).

## Container

- The `.plf` is a binary file of records. Most payloads are zlib streams, starting
  with `78 01`, `78 5E`, `78 9C` or `78 DA`. Large objects are split into 4 KB chunks.
  Concatenating every stream that decompresses cleanly, in file order, gives XML documents
  that are whole again ("decoded data"). `tia_plf.load()` returns `(raw, dec)`.
- Some XML is stored uncompressed in `raw`: older interface records, `<Values>`
  start values, some LAD networks, and tag records. Always search both `raw` and `dec`.
- The store keeps old revisions. Every save or compile leaves earlier copies of a
  block's body, interface and ID tables behind, and 3 identical copies of the newest body are
  typical.
- **[inferred]** File order is save order, so the last copy is the current one. This held in
  every check so far: the last body matched the last interface, the last constants and the
  last ID table. Confirm it for each block, as in SKILL.md step 2; it is not guaranteed.
- A deleted or renamed object leaves its old records behind. A name that appears
  in the store is not proof that it exists in the project.

## SCL code: `<SCLSource>`

- Each SCL body is an `<SCLSource>` document containing a `<RootStatements>`
  token tree. Writing the leaf tokens out in document order reproduces the source text,
  comments and blank space included (`tia_plf.emit`):

  | Token | Meaning |
  |---|---|
  | `BL NumBLs=n` | n blanks |
  | `NL` | newline |
  | `LC TE=` | `//` comment |
  | `BCL TE=` | `(*` comment |
  | `Kw*` | keyword: `KwIF` → `IF`, `KwENDIF` → `END_IF`, … |
  | `Op*` | operator: `OpAs` `:=`, `OpAsOut` `=>`, `OpPl` `+`, `OpAdd` `+`, `OpL` `<`, … |
  | `SymVa`/`SymPa ODN=` | a variable or parameter as written: `#Local`, `"Global"` |
  | `Const TE=` | a literal |

  An unknown token comes out as `<?Name?>`. Add it to `OPS` or `KW` in the extractor.
- The body holds only what lies between `BEGIN` and `END_…`. The block header,
  the declarations and their comments are stored elsewhere (see Interfaces). Comments written
  before the block keyword in an external source are not stored at all.
- A body does not say which block it belongs to. The extractor assigns each body
  to the block whose declared names cover every `#name` the body uses. If two blocks
  declare overlapping names, assign by hand.

## Interfaces

A block's interface is stored in three forms, so read all three:

1. Member groups: a `<Member>` wrapper per section with no section name, holding
   `<Member ID= Name= RID= [Type=] StdO= LID= [Remanence="Retain"] />`.
   - Order: Input, Output, InOut, Static, Temp. An empty section has no group, so recognise
     a group by its members, not by its position.
   - Members are found in both `raw` and `dec`.
2. `<Root InterfaceGuid=…>` lists the sections the block has: `Input`, `Output`,
   `InOut`, `Static`, `Temp`, `Constant`. Constants appear inline under `Name="Constant"`,
   without values. Libraries used appear under `<Externals>`.
3. Parameter lists, as callers see them: under `<ID N="" S="BlockInterfaceInfo">`,
   one `<BPI N=name S=Input|Output|InOut …><TD T="Type:rid:Type">` per parameter. This is
   the most reliable source for the parameter types, `InOut` included.

Member `RID` codes of elementary types:

| RID | Type |
|---|---|
| `0x02000001` | Bool |
| `0x02000002` | Byte |
| `0x02000003` | Char |
| `0x02000004` | Word |
| `0x02000005` | Int |
| `0x02000006` | DWord |
| `0x02000007` | DInt |
| `0x02000008` | Real |
| `0x0200000B` | Time |

- A member of a block or library type has `Type="…"` instead, for example
  `TON_TIME`, `R_TRIG` or `&quot;MyBlock&quot;`.
- `MFlags`, `v` and `LID` are bookkeeping. `v` counts edits.
- Member IDs are unique only within a block.

## Constant values and start values

- Constants: `<CD CF=…><CB ST="Number" T=type SV=source V=value /></CD><LCD MID=member ID/>`
  (decoded data).
  - `SV` is the text as typed, with characters escaped as `_xHHHH_`: `T_x0023_5S` is `T#5S`.
  - `V` is the value in base units; Time is in ms.
  - The copies stored after the newest body are the current values.
- Older start values: `<Values><V p=member ID v=value/></Values>`, mostly uncompressed
  in `raw`. Defaults of inputs (such as a filter time) are found here.
- **[inferred]** Because member IDs are local to a block, map an `MID` or `p` to a name
  through that block's own interface, and through the nearest copy.

## Global data blocks

- The members of a global DB appear as a `<Root>` with members of their own, and
  `Remanence="Retain"` on retained members.
- An access to a DB member from another block is an `<ID N="" S="Global">` record
  followed by `<AO N=DB>` and `<AO N=member BO=bit offset BS=bit size>`.

## LAD/FBD networks: `<FlgNet>`

- Each network is a `<FlgNet>` document in the TIA Openness schema
  (`http://www.siemens.com/automation/2015/FunctionLadderDiagram`). Networks are stored both
  compressed and uncompressed.
  - Parts: `CRef`/`CodeBlock`/`Instance` for a call, `Part Gate=Contact|Coil` with an
    optional `<Negated>`, and `ORef RefId=` for an operand.
  - Wires: `OCon` (operand) → `PCon PinName=` (pin), and `Powerrail` → `en`.
- A `RefId` is local to its block. It matches the `RID` of an `<ID N=name
  S="Global" RID=>` record in that block's ID table. The same RID means something else in
  another block, for example RID 13 is a tag in one block and an FB call in another. A
  global RID → name map gives wrong names.
- An ID table record lists where the block uses the operand:
  `<CS><C NID=network UID= [AK="Write"]/></CS>`, so the newest ID table gives the block's
  networks, their operands and which ones each writes (SKILL.md step 4).
- A network does not record its position in the block. Order the networks by
  their `NID`.
- **[inferred]** Empty networks (`<Parts />` with a power-rail wire only) are left behind by
  editing.

## PLC tags

- These records are the tags as a block's ID table refers to them, so a tag no block
  uses has none. For every tag, its table and its comment, use the search index (below).
- `<SimpleAccess><ID N=name …>…T="Type:rid:Type"…AO=bit offset…<SAD R=Input|Output|Memory MT=modified time>`.
  - Address = area letter + `AO // 8` . `AO % 8`.
  - `MT` tells the copies of a tag apart; the newest `MT` wins (`tia_plf.tags`).
- A tag copied in TIA Portal gets the suffix `(1)`, for example `Start(1)`. It is a legal tag
  name when quoted.
- Tag tables are binary records: a length byte (length + 1), then the name, such as
  `Default tag table`, `I/O Table`, `Remote I/O Table`. Which tags each holds is not decoded from
  the store.

## Hardware

- The configured devices and modules are listed for system diagnostics: after
  `\x16SDiag_InnovationTarget` (decoded data) comes a run of length-prefixed names (one length
  byte, then the name) that ends at the key `Role`. It names the stations, then each device and
  module by its instance name, `<module type>_<n>`. Examples: `S7-1200 station_1`, `PLC_1`,
  `DI 14/DQ 10_1` (the CPU's own I/O), `PROFINET IO-System`, `ET 200SP station_1`,
  `IO device_1`, `IM 155-6 PN HF_1`, `DI 8x24VDC HF_1`. Take the last copy. Older copies show
  modules since replaced.
- The modules are listed in rack order: the CPU and its own I/O, its interfaces, then
  each IO device and its modules. Signal boards (`AQ 1x12BIT_1`) and the CPU's local signal and
  communication modules (`DI 8/DQ 8x24VDC_1`, `CM 1241 …_1`) come after
  `centralIOcontroller`. **[inferred]** The order within a device is slot order.
- Order numbers (`6ES7 …`) occur both as catalogue entries and next to configured
  modules. Map a module's type name to its order number through the text next to it, for
  example `ET200SP\SM_DI\MDD_6ES7131-6BF00-0CA0`.
- IP addresses occur as text (`192.168.0.1`), but which interface owns each has not
  been decoded.
- Module start addresses (`%I3`) are not decoded. Infer them from the PLC tags and
  mark them as inferred.

## Search index: `IM/SearchIndex`

- A Lucene 2.x index that TIA Portal keeps for its project search, one document per
  object: tag tables, tags, blocks and their interfaces, hardware objects, system constants.
  `tia_plf.search_index()` reads it; `tagtables` and `index` use it.
  - Files: `segments_N`, then per segment `<seg>.fnm` (field names), `.fdx`/`.fdt` (stored
    fields), `.tvx`/`.tvd`/`.tvf` (term vectors), or all of them in one compound `<seg>.cfs`.
    A `<seg>_<gen>.del` bit vector marks deleted documents.
  - Integers are big-endian; lengths are VInts. Field names start with a VInt format (`-2`).
- Stored fields are IDs only: `###id`, `###ImmediateParentId`, `###ParentIds`, as
  base64. A tag's immediate parent is its tag table.
- Names, values and comments are only in the term vectors, as analysed terms:
  lowercased and split into words, which come sorted (`Remote I/O Table` → `i/o remote table`).
  Recover the spelling from the store (`tia_inspect._cased`, `_phrase`).
- A tag document has `Name`, `Datatype`, `Address` (`%i3.4`) and, if set,
  `Comment`. Hardware objects have `Name` (`io_device_1~dq_8x24vdc_0_5a_hf_1`), `Datatype`
  (`hw_submodule`) and `Value`, the hardware identifier, not an address.
- Block documents can carry an `Author` field: a user name. Do not copy it.
- **[inferred]** The index is updated as the project is edited; it can lag the store. Compare
  the file dates of `IM/SearchIndex` and `System/PEData.plf`, and the tags in both.

## Not decoded yet

- Comments on declarations; tag comments as written (the index has them lowercased).
- Block `VERSION`, block titles in later revisions, and block numbers.
- I/O module start addresses, IP addresses per interface, PROFINET device names.
- FBD, STL and GRAPH blocks; only LAD and SCL are seen here.
