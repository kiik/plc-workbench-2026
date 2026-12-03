"""Decode the object store of a TIA Portal V16 project (System/PEData.plf): the library
tia_inspect.py uses. Python 3, standard library only. The format is described in
tia-plf-format.md next to this file.

- load(): the raw store and the concatenated zlib streams ("decoded data")
- scl_bodies(): every stored SCL body, in store order, as source text
- members(), tags(): interface members and PLC tags
- search_index(): the objects of the project's search index (IM/SearchIndex): tag tables, tag
  comments, hardware names
"""
import os, re, sys, zlib, collections, xml.etree.ElementTree as ET

# ---------------------------------------------------------------- loading
def load(project):
    raw = open(os.path.join(project, "System", "PEData.plf"), "rb").read()
    parts, pos = [], 0
    for m in re.finditer(rb"\x78[\x01\x5e\x9c\xda]", raw):
        o = m.start()
        if o < pos:
            continue
        try:
            z = zlib.decompressobj()
            b = z.decompress(raw[o:o + 4_000_000])
        except zlib.error:
            continue
        if not z.eof or len(b) < 8:
            continue
        pos = o + len(raw[o:o + 4_000_000]) - len(z.unused_data)
        parts.append(b)
    return raw, b"".join(parts)

# ---------------------------------------------------------------- SCL tokens
OPS = {"OpAs": ":=", "OpAsOut": "=>", "OpAND": "AND", "OpOR": "OR", "OpXOR": "XOR",
       "OpNOT": "NOT", "OpE": "=", "OpU": "<>", "OpL": "<", "OpG": ">", "OpLE": "<=",
       "OpGE": ">=", "OpLT": "<", "OpGT": ">", "OpAdd": "+", "OpSub": "-", "OpMul": "*",
       "OpPl": "+", "OpDiv": "/", "OpMOD": "MOD", "OpMod": "MOD", "OpExp": "**", "OpNeg": "-",
       "FiSt": ";", "Dot": ".", "Comma": ",", "Colon": ":", "BracO": "(", "BracC": ")",
       "IdxO": "[", "IdxC": "]", "BrSqO": "[", "BrSqC": "]", "Range": "..",
       "BCE": "*)", "EToken": ""}
KW = {"KwENDIF": "END_IF", "KwENDC": "END_CASE", "KwENDFOR": "END_FOR",
      "KwENDWHILE": "END_WHILE", "KwENDREPEAT": "END_REPEAT"}
unknown = collections.Counter()

def emit(e, out):
    t = e.tag
    if t == "Symbols":
        return
    if len(e):
        if t == "Statement" and e.get("TE"):
            out.append(e.get("TE"))
        for c in e:
            emit(c, out)
        return
    if t == "BL":
        out.append(" " * int(e.get("NumBLs", "1")))
    elif t == "NL":
        out.append("\n")
    elif t == "LC":
        out.append("//" + e.get("TE", ""))
    elif t == "BCL":
        out.append("(*" + e.get("TE", ""))
    elif t in OPS:
        out.append(OPS[t])
    elif t in KW:
        out.append(KW[t])
    elif t.startswith("Kw"):
        out.append(t[2:])
    elif t in ("SymVa", "SymPa", "Sub", "Const", "Label"):
        v = e.get("TE") if t == "Const" and e.get("TE") else (e.get("ODN") or e.get("TE"))
        out.append(v if v is not None else f"<?{t}?>")
    else:
        unknown[t] += 1
        out.append(f"<?{t}?>")

def scl_bodies(dec):
    docs = []
    for m in re.finditer(rb"<SCLSource", dec):
        s = m.start()
        e = dec.find(b"</SCLSource>", s) + len(b"</SCLSource>")
        root = ET.fromstring(dec[s:e].decode("utf-8"))
        out = []
        emit(root.find("RootStatements"), out)
        docs.append("".join(out).strip("\n") + "\n")
    return docs  # file order == save order

# ---------------------------------------------------------------- interfaces
RID_TYPES = {"0x02000001": "Bool", "0x02000002": "Byte", "0x02000003": "Char",
             "0x02000004": "Word", "0x02000005": "Int", "0x02000006": "DWord",
             "0x02000007": "DInt", "0x02000008": "Real", "0x0200000B": "Time"}

def members(raw, dec):
    found = {}
    for buf in (raw, dec):
        for m in re.finditer(rb'<Member ID="(\d+)" Name="([^"]+)"([^>]*?)/?>', buf):
            a = m.group(3).decode("utf-8", "replace")
            rid = re.search(r'RID="([^"]+)"', a)
            typ = re.search(r'Type="([^"]+)"', a)
            if not rid:
                continue
            t = typ.group(1).replace("&quot;", '"') if typ else RID_TYPES.get(rid.group(1), rid.group(1))
            found[m.group(2).decode()] = (int(m.group(1)), t)
    return found

def tags(raw, dec):
    out = {}
    pat = rb'<SimpleAccess><ID N="([^"]+)".*?T="([^":]+):[^"]*".*?AO="(\d+)".*?<SAD R="(\w+)" MT="([^"]+)"'
    for buf in (raw, dec):
        for m in re.finditer(pat, buf):
            n, t, ao, r, mt = (x.decode() for x in m.groups())
            if n not in out or mt > out[n][3]:
                out[n] = (t, int(ao), r, mt)
    return out

# ---------------------------------------------------------------- LAD/FBD
# LAD/FBD networks are stored uncompressed in the .plf as <FlgNet> XML (the same
# schema TIA Openness exports). Parts reference blocks by RefId, which matches

# ---------------------------------------------------------------- search index
# IM/SearchIndex is a Lucene 2.x index of the project's objects (tags, tag tables, blocks,
# hardware), written by TIA Portal for its project search. Stored fields hold each object's ID
# and its parent's; the names, addresses and comments are only in the term vectors, as
# lowercased words. See tia-plf-format.md, "Search index".

def _vint(b, i):
    r = s = 0
    while True:
        c = b[i]; i += 1; r |= (c & 0x7F) << s; s += 7
        if c < 0x80:
            return r, i

def _vstr(b, i):
    n, i = _vint(b, i)
    return b[i:i + n].decode("utf-8", "replace"), i + n

def _segment_files(d, seg):
    """The files of one segment, by extension, from a compound .cfs or from separate files."""
    cfs = os.path.join(d, seg + ".cfs")
    if not os.path.exists(cfs):
        return {f.split(".")[-1]: open(os.path.join(d, f), "rb").read()
                for f in os.listdir(d) if f.startswith(seg + ".")}
    b = open(cfs, "rb").read()
    n, i = _vint(b, 0)
    ent = []
    for _ in range(n):
        off = int.from_bytes(b[i:i + 8], "big"); i += 8
        name, i = _vstr(b, i)
        ent.append((off, name))
    ent.sort()
    return {name.split(".")[-1]: b[off:(ent[k + 1][0] if k + 1 < len(ent) else len(b))]
            for k, (off, name) in enumerate(ent)}

def _deleted(d, seg):
    """Deleted document numbers of a segment, from its newest <seg>_<gen>.del bit vector."""
    dels = sorted((int(f[len(seg) + 1:-4], 36), f) for f in os.listdir(d)
                  if f.startswith(seg + "_") and f.endswith(".del"))
    if not dels:
        return set()
    b = open(os.path.join(d, dels[-1][1]), "rb").read()
    size = int.from_bytes(b[:4], "big", signed=True)
    if size < 0:
        raise ValueError("sparse .del format not handled: " + dels[-1][1])
    bits = b[8:]
    return {k for k in range(size) if bits[k >> 3] >> (k & 7) & 1}

def search_index(project):
    """Every live document of IM/SearchIndex: {field: [values]}; term vectors as "TV:<field>"."""
    d = os.path.join(project, "IM", "SearchIndex")
    segs = sorted({f.split(".")[0] for f in os.listdir(d)
                   if f.endswith((".fnm", ".cfs")) and not f.startswith("segments")})
    docs = []
    for seg in segs:
        F = _segment_files(d, seg)
        fnm = F["fnm"]
        _, i = _vint(fnm, 0)  # format
        n, i = _vint(fnm, i)
        names = []
        for _ in range(n):
            nm, i = _vstr(fnm, i); names.append(nm); i += 1
        fdx, fdt = F["fdx"], F["fdt"]
        count = (len(fdx) - 4) // 8
        segdocs = []
        for k in range(count):
            i = int.from_bytes(fdx[4 + 8 * k:12 + 8 * k], "big")
            nf, i = _vint(fdt, i)
            doc = {}
            for _ in range(nf):
                fn, i = _vint(fdt, i); i += 1  # field number, flags
                v, i = _vstr(fdt, i)
                doc.setdefault(names[fn], []).append(v)
            segdocs.append(doc)
        tvx, tvd, tvf = F.get("tvx"), F.get("tvd"), F.get("tvf")
        for k in range(count if tvx else 0):
            pd = int.from_bytes(tvx[4 + 16 * k:12 + 16 * k], "big")
            pf = int.from_bytes(tvx[12 + 16 * k:20 + 16 * k], "big")
            nf, i = _vint(tvd, pd)
            fns = []
            for _ in range(nf):
                x, i = _vint(tvd, i); fns.append(x)
            ptrs = [pf]
            for _ in range(nf - 1):
                x, i = _vint(tvd, i); ptrs.append(ptrs[-1] + x)
            for fn, j in zip(fns, ptrs):
                nt, j = _vint(tvf, j)
                bits = tvf[j]; j += 1
                prev, terms = b"", []
                for _ in range(nt):
                    start, j = _vint(tvf, j)
                    ln, j = _vint(tvf, j)
                    term = prev[:start] + tvf[j:j + ln]; j += ln; prev = term
                    freq, j = _vint(tvf, j)
                    for _ in range(freq * ((bits & 1) + 2 * (bits >> 1 & 1))):
                        _, j = _vint(tvf, j)
                    terms.append(term.decode("utf-8", "replace"))
                segdocs[k]["TV:" + names[fn]] = terms
        dead = _deleted(d, seg)
        docs += [doc for k, doc in enumerate(segdocs) if k not in dead]
    return docs
