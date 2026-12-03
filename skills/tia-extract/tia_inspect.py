"""Inspect a TIA Portal V16 project (System/PEData.plf, IM/SearchIndex) without TIA Portal.

Usage: python3 -I tia_inspect.py <project folder> <command> [args]

Commands
  bodies [outdir]   SCL bodies in store order; writes body_NNN.scl when outdir is given
  interfaces        Block interfaces: parameter lists (BPI), member groups, sections
  constants         Last stored value per constant member ID (<CD>/<LCD MID=>)
  networks          LAD/FBD networks (raw and compressed), each pin resolved to its operand
  tags              PLC tags with address and last-modified time
  hardware          Configured devices and modules (newest station list), order numbers
  tagtables         PLC tags by tag table, with address and comment (from the search index)
  index             Every object in the search index: names, values, parent
  find <text>       Offsets of <text> in raw and decoded data, with context

Reads only; prints to stdout. The format is described in tia-plf-format.md next to this file.
Needs tia_plf.py, next to this file.
"""
import collections, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tia_plf as t  # noqa: E402

SECTION_ORDER = ["Input", "Output", "InOut", "Static", "Temp", "Constant"]


def load(project):
    raw, dec = t.load(project)
    return raw, dec, raw.decode("latin-1"), dec.decode("latin-1")


def cmd_bodies(raw, dec, rs, ds, outdir=None):
    bodies = t.scl_bodies(dec)
    for i, b in enumerate(bodies):
        first = next((ln for ln in b.splitlines() if ln.strip()), "")
        print("%3d %6d chars  %s" % (i, len(b), first[:70]))
        if outdir:
            os.makedirs(outdir, exist_ok=True)
            with open(os.path.join(outdir, "body_%03d.scl" % i), "w", encoding="utf-8", newline="\n") as f:
                f.write(b)
    if t.unknown:
        print("unhandled tokens:", dict(t.unknown))


def cmd_interfaces(raw, dec, rs, ds):
    # 1. Parameter lists, as callers see them: <BPI N= S=Input|Output|InOut T=type>
    last = {}
    for m in re.finditer(r'<ID N="" S="BlockInterfaceInfo" RID="\d+"', ds):
        nxt = ds.find("<ID ", m.end())
        seg = ds[m.end():nxt if nxt > 0 else m.end() + 40000]
        bpis = re.findall(r'<BPI N="([^"]+)" GN="[^"]*" S="(\w+)"[^>]*><TD TDF="[^"]*" T="([^:"]+)', seg)
        if bpis:
            last[tuple(n for n, _, _ in bpis)] = (m.start(), bpis)
    print("== parameter lists (BPI), last copy of each")
    for key, (off, bpis) in sorted(last.items(), key=lambda kv: kv[1][0]):
        print("@%d" % off)
        for sec in ("Input", "Output", "InOut"):
            ps = ["%s:%s" % (n, ty) for n, s, ty in bpis if s == sec]
            if ps:
                print("   %-6s %s" % (sec, " ".join(ps)))
    # 2. Member groups: one <Member> wrapper per section, in section order, no section name
    print("== member groups (raw and decoded); sections are unnamed, in order", SECTION_ORDER)
    for name, buf in (("raw", rs), ("dec", ds)):
        for m in re.finditer(r"<Member>\s*((?:<Member [^>]*/>\s*)+)", buf):
            ms = re.findall(r'<Member ID="(\d+)" Name="([^"]+)"([^>]*)/>', m.group(1))
            desc = []
            for _id, n, a in ms:
                ty = re.search(r'Type="([^"]+)"', a) or re.search(r'RID="([^"]+)"', a)
                ty = ty.group(1).replace("&quot;", '"') if ty else "?"
                ty = t.RID_TYPES.get(ty, ty)
                rem = " retain" if 'Remanence="Retain"' in a else ""
                desc.append("%s(%s):%s%s" % (n, _id, ty, rem))
            print("%s@%d  %s" % (name, m.start(), " ".join(desc)))
    # 3. Roots: section list and constants of a block
    print("== interface roots")
    for m in re.finditer(r'<Root InterfaceGuid="([^"]+)".*?</Root>', ds, re.S):
        secs = re.findall(r'<Member ID="\d+" Name="(%s)"' % "|".join(SECTION_ORDER), m.group(0))
        cons = re.search(r'Name="Constant"[^>]*>(.*?)</Member>', m.group(0), re.S)
        cn = re.findall(r'<Member ID="(\d+)" Name="(\w+)"', cons.group(1)) if cons else []
        print("dec@%d guid=%s sections=%s constants=%s" % (
            m.start(), m.group(1)[:8], secs, " ".join("%s(%s)" % (n, i) for i, n in cn)))


def cmd_constants(raw, dec, rs, ds):
    last = {}
    for m in re.finditer(r'<CD [^>]*><CB [^>]*?\sT="(\w+)"[^>]*?SV="([^"]*)"[^>]*?\sV="([^"]*)"[^>]*/></CD><LCD MID="(\d+)"', ds):
        ty, sv, v, mid = m.groups()
        sv = re.sub(r"_x([0-9A-Fa-f]{4})_", lambda x: chr(int(x.group(1), 16)), sv)
        last[mid] = (m.start(), ty, sv, v)
    for mid, (off, ty, sv, v) in sorted(last.items(), key=lambda kv: kv[1][0]):
        print("MID %-4s %-5s %-14s (V=%s)  @%d" % (mid, ty, sv, v, off))
    print("== older start values <V p=member v=value> (raw)")
    for m in re.finditer(r'<Values>(.*?)</Values>', rs, re.S):
        print("raw@%d %s" % (m.start(), " ".join("%s=%s" % x for x in re.findall(r'<V p="(\d+)" v="([^"]*)"', m.group(1)))))


def id_table_before(buf, off, span=60000):
    """The <ID N= S=Global RID=> records nearest before a network: its block's RefId -> name."""
    ids = {}
    for m in re.finditer(r'<ID N="([^"]*)" S="Global" RID="(\d+)"[^>]*>(.*?)</ID>', buf[max(0, off - span):off], re.S):
        n = m.group(1)
        if not n:
            aos = re.findall(r'<AO N="([^"]+)"', buf[max(0, off - span) + m.end():max(0, off - span) + m.end() + 600])
            n = '"%s".%s' % (aos[0], ".".join(aos[1:])) if aos else "?"
        else:
            n = '"%s"' % n
        ids[m.group(2)] = n
    return ids


def cmd_networks(raw, dec, rs, ds):
    for name, buf in (("raw", rs), ("dec", ds)):
        for m in re.finditer(r"<FlgNet .*?</FlgNet>", buf, re.S):
            x = m.group(0)
            ids = id_table_before(buf, m.start())
            refs = dict(re.findall(r'<(?:ORef|Instance|CodeBlock) UId="(\d+)" RefId="(\d+)"', x))
            inst = re.search(r'<Instance UId="\d+" RefId="(\d+)"', x)
            gates = re.findall(r'<Part UId="\d+" Gate="(\w+)"', x)
            print("== %s@%d %d chars, instance RefId %s, gates %s" % (
                name, m.start(), len(x), inst.group(1) if inst else "-", gates))
            for w in re.findall(r'<Wire UId="\d+">(.*?)</Wire>', x, re.S):
                o = re.search(r'<OCon UId="(\d+)"', w)
                p = re.search(r'<PCon UId="(\d+)" PinName="([^"]+)"', w)
                if o and p:
                    r = refs.get(o.group(1))
                    print("   %-22s %s" % (p.group(2), ids.get(r, "RefId %s" % r)))
                else:
                    print("   " + re.sub(r"\s+", " ", w.strip())[:100])
    print("NOTE: RefIds are local to a block; names come from the ID records just before each")
    print("network and may belong to another block. Confirm with the per-network access lists")
    print("(<C NID=network ...> inside each <ID>): `find '<ID N=\"<tag>\"'`.")


def cmd_tags(raw, dec, rs, ds):
    area = {"Input": "I", "Output": "Q", "Memory": "M"}
    for n, (ty, ao, r, mt) in sorted(t.tags(raw, dec).items(), key=lambda kv: (kv[1][2], kv[1][1])):
        print("%-24s %-5s %%%s%d.%d  %s" % (n, ty, area.get(r, r), ao // 8, ao % 8, mt))


def cmd_hardware(raw, dec, rs, ds):
    """Configured devices and modules: the newest station list, a run of length-prefixed names
    after `SDiag_InnovationTarget` (system diagnostics), then the order numbers in the store."""
    lists = []
    for m in re.finditer(rb"SDiag_InnovationTarget", dec):
        i, names = m.end(), []
        while i < len(dec) and 2 <= dec[i] < 0x80:
            n = dec[i + 1:i + 1 + dec[i]]
            if n == b"Role" or not re.fullmatch(rb"[ -~]+", n):
                break
            names.append(n.decode())
            i += 1 + dec[i]
        lists.append((m.start(), names))
    if not lists:
        print("no station list found")
        return
    off, names = lists[-1]
    print("== newest station list, dec@%d, last of %d copies" % (off, len(lists)))
    for n in names:
        print("  ", n)
    print("== order numbers in the store (catalogue entries included; match them by module name)")
    for n in sorted(set(re.findall(r"6ES7 ?\d{3}-\d[A-Z0-9]{4}-\d[A-Z0-9]{3}", ds))):
        print("  ", n)
    print("NOTE: module start addresses are not decoded. Infer them from the PLC tags and say so.")


def _index(project):
    docs = t.search_index(project)
    names = {}
    for d in docs:
        if "TV:Name" in d:
            for i in d.get("###id", []):
                names[i] = " ".join(d["TV:Name"])
    return docs, names


def _cased(raw, dec, lower):
    """The index lowercases names; take the spelling the store uses most often."""
    hits = collections.Counter(m.group().decode("latin-1") for buf in (raw, dec)
                               for m in re.finditer(re.escape(lower.encode()) + rb"(?![\w(])", buf, re.I))
    return hits.most_common(1)[0][0] if hits else lower


def _phrase(raw, words):
    """A name the index split into sorted lowercase words, as written in the store: a
    length-prefixed string (length + 1, then the text) with the same words."""
    want = sorted(words.split())
    for m in re.finditer(rb"([-`])([ -~]{2,95})", raw):
        n = m.group(1)[0] - 1
        text = m.group(2)[:n].decode("latin-1")
        if len(text) == n and sorted(re.findall(r"[^\s]+", text.lower())) == want:
            return text
    return words


def cmd_tagtables(raw, dec, rs, ds, project):
    docs, names = _index(project)
    tables = collections.defaultdict(list)
    for d in docs:
        if "TV:Address" in d:
            parent = names.get((d.get("###ImmediateParentId") or [""])[0], "?")
            tables[parent].append(d)
    for table, ds_ in tables.items():
        print("== %s (%d tags)" % (_phrase(raw, table), len(ds_)))
        for d in ds_:
            n = _cased(raw, dec, "".join(d["TV:Name"]) if len(d["TV:Name"]) == 1 else " ".join(d["TV:Name"]))
            print("   %-24s %-8s %-7s %s" % (n, " ".join(d.get("TV:Datatype", [])),
                                           " ".join(d["TV:Address"]).upper(), " ".join(d.get("TV:Comment", []))))
    print("NOTE: comments are lowercased words in index order, not the text as written. Tags of")
    print("one table are in index order; check names against `tags` and `find`.")


def cmd_index(raw, dec, rs, ds, project):
    docs, names = _index(project)
    for k, d in enumerate(docs):
        tv = {f[3:]: " ".join(v) for f, v in d.items() if f.startswith("TV:")}
        if tv:
            parent = names.get((d.get("###ImmediateParentId") or [""])[0], "")
            print("%3d %s%s" % (k, "; ".join("%s=%s" % kv for kv in tv.items())[:300],
                                "  <- " + parent if parent else ""))


def cmd_find(raw, dec, rs, ds, text):
    for name, buf in (("raw", rs), ("dec", ds)):
        for m in re.finditer(re.escape(text), buf):
            ctx = re.sub(r"[^\x20-\x7e]", ".", buf[max(0, m.start() - 120):m.end() + 200])
            print("%s@%d  %s" % (name, m.start(), ctx))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    project, cmd, args = sys.argv[1], sys.argv[2], sys.argv[3:]
    if cmd in ("tagtables", "index"):
        args = [project] + args
    globals()["cmd_" + cmd](*load(project), *args)
