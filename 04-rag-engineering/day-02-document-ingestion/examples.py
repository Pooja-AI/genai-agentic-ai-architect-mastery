"""Local, synthetic ingestion lab; not a hardened upload service.
No credentials, external sources, embeddings or vector DB. All metadata is
trusted fixture registry metadata. Reconcile models an authoritative complete listing.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict, replace
from pathlib import Path
from io import BytesIO, StringIO
import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import unicodedata
import zipfile
from pypdf import PdfReader
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
from lxml import html
from reportlab.pdfgen import canvas
from PIL import Image, ImageDraw, ImageFont

MAX_BYTES=5_000_000
MAX_EXPANDED=20_000_000
MAX_PAGES=50
PARSER_CONFIG="day02-v1"
FORMATS={".pdf",".docx",".html",".htm",".json",".csv",".md",".txt"}
JSON_FIELDS=("artifact","current_version","target_version","branch")

class IngestionError(Exception):
    pass
class NeedsOCR(IngestionError):
    pass

@dataclass(frozen=True)
class Source:
    path: str
    tenant: str
    roles: tuple[str,...]
    @property
    def source_id(self):
        return digest([self.tenant,self.path])

@dataclass(frozen=True)
class Block:
    locator: str
    kind: str
    text: str
    section: str=""
    method: str="native"

@dataclass(frozen=True)
class Record:
    record_id: str
    source_id: str
    source_path: str
    source_revision: str
    content_sha256: str
    tenant: str
    roles: tuple[str,...]
    parser: str
    parser_config: str
    locator: str
    kind: str
    section: str
    method: str
    text: str

@dataclass(frozen=True)
class Entry:
    source: Source
    fingerprint: str
    content_sha256: str
    records: tuple[Record,...]

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()

def clean(text):
    # Conservative cleanup, retain line breaks and technical symbols.
    text=unicodedata.normalize("NFC",str(text)).replace("\r\n","\n").replace("\r","\n")
    return "\n".join(re.sub(r"[ \t]+"," ",line).strip() for line in text.split("\n")).strip()

def read_scoped(root,source):
    base=Path(root).resolve()
    p=Path(source.path)
    if p.is_absolute() or not p.parts or ".." in p.parts:
        raise IngestionError("unsafe logical path")
    candidate=base
    for part in p.parts:
        candidate=candidate/part
        if candidate.is_symlink(): raise IngestionError("symlink not permitted")
    if not candidate.resolve().is_relative_to(base):
        raise IngestionError("path outside scope")
    if candidate.suffix.lower() not in FORMATS: raise IngestionError("unsupported extension")
    if not candidate.is_file(): raise IngestionError("listed source missing or unreadable")
    if candidate.stat().st_size>MAX_BYTES: raise IngestionError("input too large")
    with candidate.open("rb") as f: data=f.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES: raise IngestionError("input too large")
    return candidate.suffix.lower(),data

def row_text(headers,values):
    if len(headers)!=len(values) or not headers or any(not h for h in headers) or len(set(headers))!=len(headers):
        raise IngestionError("invalid/ambiguous table headers or row")
    return " | ".join(f"{h}: {v}" for h,v in zip(headers,values))

def ocr_page(pdf_bytes,index):
    """Optional real local OCR, only use synthetic trusted fixture here."""
    if not shutil.which("tesseract"): raise NeedsOCR("Tesseract not installed")
    import fitz
    with fitz.open(stream=pdf_bytes,filetype="pdf") as doc:
        page=doc[index]
        pix=page.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
        with tempfile.TemporaryDirectory() as tmp:
            png=Path(tmp)/"page.png"; pix.save(str(png))
            result=subprocess.run(["tesseract",str(png),"stdout","-l","eng","--psm","6"],
                                  capture_output=True,text=True,timeout=30,check=True)
            return clean(result.stdout)

def parse_pdf(data,enable_ocr=False):
    if not data.startswith(b"%PDF-"): raise IngestionError("invalid PDF signature")
    reader=PdfReader(BytesIO(data),strict=False)
    if reader.is_encrypted: raise IngestionError("encrypted PDF")
    if len(reader.pages)>MAX_PAGES: raise IngestionError("too many pages")
    out=[]
    for i,page in enumerate(reader.pages):
        text=clean(page.extract_text() or "")
        method="native"
        if not text:
            if not enable_ocr: raise NeedsOCR(f"page {i+1} has no extracted text")
            text=ocr_page(data,i); method="ocr"
            if not text: raise NeedsOCR(f"empty OCR page {i+1}")
        out.append(Block(f"page:{i+1}","page",text,method=method))
    return out

def parse_docx(data):
    if not data.startswith(b"PK"): raise IngestionError("invalid DOCX signature")
    with zipfile.ZipFile(BytesIO(data)) as z:
        if sum(x.file_size for x in z.infolist())>MAX_EXPANDED: raise IngestionError("expanded ZIP size too large")
        if "word/document.xml" not in z.namelist(): raise IngestionError("not a DOCX package")
    doc=Document(BytesIO(data))
    out=[]; section=""
    for i,item in enumerate(doc.iter_inner_content(),1):
        if isinstance(item,Paragraph):
            text=clean(item.text)
            if not text: continue
            style=item.style.name if item.style else ""
            kind="heading" if style.startswith("Heading") else "paragraph"
            if kind=="heading": section=text
            out.append(Block(f"block:{i}",kind,text,section))
        elif isinstance(item,Table):
            rows=[[clean(cell.text) for cell in row.cells] for row in item.rows]
            if not rows: continue
            for j,row in enumerate(rows[1:],2):
                out.append(Block(f"block:{i}/table-row:{j}","table_row",row_text(rows[0],row),section))
    return out

def parse_html(data):
    doc=html.fromstring(data,parser=html.HTMLParser(no_network=True))
    # Static sample; no JavaScript execution or CSS visibility evaluation.
    for el in doc.xpath("//script|//style|//nav|//header|//footer"):
        el.drop_tree()
    roots=doc.xpath("//main|//article")
    root=roots[0] if roots else doc
    tree=doc.getroottree(); out=[]; section=""
    for el in root.xpath(".//h1|.//h2|.//h3|.//p[not(ancestor::table)]|.//li[not(ancestor::table)]|.//table"):
        loc=tree.getpath(el)
        if el.tag=="table":
            rows=el.xpath("./tr|./thead/tr|./tbody/tr|./tfoot/tr")
            if not rows: continue
            headers=[clean(c.text_content()) for c in rows[0].xpath("./th|./td")]
            for j,row in enumerate(rows[1:],2):
                vals=[clean(c.text_content()) for c in row.xpath("./th|./td")]
                out.append(Block(f"{loc}/row:{j}","table_row",row_text(headers,vals),section))
        else:
            txt=clean(el.text_content())
            if not txt: continue
            kind="heading" if el.tag.startswith("h") else "paragraph"
            if kind=="heading": section=txt
            out.append(Block(loc,kind,txt,section))
    return out

def parse_json(data):
    obj=json.loads(data.decode("utf-8-sig"))
    if not isinstance(obj,dict) or not isinstance(obj.get("dependencies"),list):
        raise IngestionError("unexpected JSON schema")
    out=[]
    for i,row in enumerate(obj["dependencies"]):
        if not isinstance(row,dict) or any(not isinstance(row.get(f),str) or not row.get(f) for f in JSON_FIELDS):
            raise IngestionError("invalid dependency record")
        # Explicit trusted allowlist, no serialization of unrelated fields.
        out.append(Block(f"/dependencies/{i}","json_record",row_text(list(JSON_FIELDS),[row[f] for f in JSON_FIELDS])))
    return out

def parse_csv(data):
    reader=csv.DictReader(StringIO(data.decode("utf-8-sig"),newline=""))
    headers=reader.fieldnames
    if headers is None or any(not x for x in headers) or len(headers)!=len(set(headers)):
        raise IngestionError("invalid CSV headers")
    out=[]
    for i,row in enumerate(reader,2):
        if None in row or any(row[h] is None for h in headers): raise IngestionError("CSV shape mismatch")
        # Fixture CSV schema only, not arbitrary production fields.
        if set(headers)!={"artifact","status","notes"}: raise IngestionError("unexpected CSV schema")
        out.append(Block(f"row:{i}","csv_record",row_text(headers,[row[h] for h in headers])))
    return out

def parse_markdown(data):
    """Lightweight structure/line tracking; not full Markdown AST."""
    lines=data.decode("utf-8-sig").splitlines()
    out=[]; section=""; pending=[]; start=1; in_fence=False
    def flush(end):
        nonlocal pending
        if pending:
            txt=clean("\n".join(pending))
            if txt: out.append(Block(f"lines:{start}-{end}","text",txt,section))
            pending=[]
    for i,line in enumerate(lines,1):
        if line.strip().startswith("```"):
            if not pending: start=i
            pending.append(line); in_fence=not in_fence; continue
        if not in_fence and re.match(r"^#{1,6}\s+",line):
            flush(i-1)
            section=re.sub(r"^#{1,6}\s+","",line).strip()
            out.append(Block(f"line:{i}","heading",section,section))
        elif not in_fence and not line.strip():
            flush(i-1)
        else:
            if not pending: start=i
            pending.append(line)
    flush(len(lines))
    return out

def parse_bytes(ext,data,enable_ocr=False):
    if ext==".pdf": result=parse_pdf(data,enable_ocr)
    elif ext==".docx": result=parse_docx(data)
    elif ext in (".html",".htm"): result=parse_html(data)
    elif ext==".json": result=parse_json(data)
    elif ext==".csv": result=parse_csv(data)
    elif ext in (".md",".txt"): result=parse_markdown(data)
    else: raise IngestionError("unsupported format")
    if not result or not any(b.text for b in result): raise IngestionError("no usable content")
    return result

def revision(source,raw,ext,enable_ocr):
    fp=digest([raw,source.tenant,sorted(source.roles),ext,PARSER_CONFIG,enable_ocr])
    return fp

def records_for(source,raw,ext,fp,blocks,ocr_mode):
    return tuple(Record(digest([source.source_id,fp,b.locator]),source.source_id,
                        source.path,fp,raw,source.tenant,tuple(sorted(source.roles)),
                        ext[1:],PARSER_CONFIG+("+ocr" if ocr_mode else ""),b.locator,
                        b.kind,b.section,b.method,b.text)
                 for b in blocks)

def reconcile(root,sources,previous=None,complete=True,enable_ocr=False):
    """Return new active parsed snapshot and events; no real index operations.
    Only complete authoritative listing here (delta handling discussed in notes).
    Fail closed on failed source: retract old active records, quarantine error.
    Keyed by source tenant/path; update checks actor/role metadata from registry.
    """
    if not complete: raise IngestionError("incomplete listing; keep previous state")
    previous=previous or {}
    identities=[s.source_id for s in sources]
    if len(set(identities))!=len(identities): raise IngestionError("duplicate source IDs")
    new={}; events=[]
    for source in sources:
        sid=source.source_id
        old=previous.get(sid)
        try:
            ext,data=read_scoped(root,source)
            raw=hashlib.sha256(data).hexdigest()
            fp=revision(source,raw,ext,enable_ocr)
            if old and old.fingerprint==fp:
                new[sid]=old
                events.append({"source":source.path,"action":"unchanged","retract":0,"publish":0})
                continue
            blocks=parse_bytes(ext,data,enable_ocr)
            recs=records_for(source,raw,ext,fp,blocks,enable_ocr)
            new[sid]=Entry(source,fp,raw,recs)
            events.append({"source":source.path,"action":"update" if old else "create",
                           "retract":len(old.records) if old else 0,"publish":len(recs)})
        except Exception as exc:
            # Teaching boundary: production distinguish permanent/transient,
            # redact detailed diagnostic logs, alert/retry safely.
            events.append({"source":source.path,"action":"quarantine",
                           "error":type(exc).__name__,"retract":len(old.records) if old else 0,
                           "publish":0})
    for sid in sorted(set(previous)-set(identities)):
        old=previous[sid]
        events.append({"source":old.source.path,"action":"delete","retract":len(old.records),"publish":0})
    return new,events

def export_jsonl(snapshot,path):
    with Path(path).open("w",encoding="utf-8") as f:
        for sid,entry in sorted(snapshot.items()):
            for r in entry.records: f.write(json.dumps(asdict(r),ensure_ascii=False)+"\n")

def build_fixtures(root):
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    c=canvas.Canvas(str(root/"policy.pdf"),pagesize=(612,792),invariant=1)
    c.drawString(72,740,"Remediation policy - synthetic example")
    c.drawString(72,715,"Run Maven verify and review automated tests.")
    c.showPage()
    c.drawString(72,740,"Approval applies to repository, branch and exact diff.")
    c.save()
    doc=Document()
    doc.add_heading("Compatibility notes",1)
    doc.add_paragraph("Validate a proposed upgrade with Java 21.")
    tab=doc.add_table(rows=1,cols=3)
    for cell,v in zip(tab.rows[0].cells,["Artifact","Current","Target"]): cell.text=v
    for cell,v in zip(tab.add_row().cells,["demo:widget","1.2.0","1.2.1"]): cell.text=v
    doc.add_paragraph("This is a fabricated compatibility example.")
    doc.save(root/"compatibility.docx")
    (root/"runbook.html").write_text("<html><body><nav>IGNORE NAVIGATION</nav><main><h1>Build validation</h1><p>Run tests before opening a PR.</p><script>IGNORE_SCRIPT</script><table><tr><th>Step</th><th>Owner</th></tr><tr><td>Review</td><td>Engineering</td></tr></table><p>Keep audit evidence.</p></main></body></html>",encoding="utf-8")
    (root/"inventory.json").write_text(json.dumps({"dependencies":[{"artifact":"demo:widget","current_version":"1.2.0","target_version":"1.2.1","branch":"main","internal_debug":"DO_NOT_INDEX_SYNTHETIC_DEBUG"}]},indent=2),encoding="utf-8")
    (root/"jobs.csv").write_text('artifact,status,notes\ndemo:widget,PASS,"build, tests complete"\n',encoding="utf-8")
    (root/"README.md").write_text("# Maven remediation\n\nUse the approved branch.\n\n## Verification\n```bash\nmvn verify\n```\n",encoding="utf-8")
    img=Image.new("RGB",(1200,400),"white")
    draw=ImageDraw.Draw(img)
    try: font=ImageFont.truetype("DejaVuSans.ttf",44)
    except OSError: font=ImageFont.load_default(size=44)
    draw.text((55,70),"SYNTHETIC SCANNED PAGE",fill="black",font=font)
    draw.text((55,165),"Maven verify before approval.",fill="black",font=font)
    img.save(root/"scan.pdf",resolution=144)
    return [Source(p,"A",("engineering",)) for p in
            ["policy.pdf","compatibility.docx","runbook.html","inventory.json","jobs.csv","README.md","scan.pdf"]]

def demo(enable_ocr=False):
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp); sources=build_fixtures(root)
        first,events=reconcile(root,sources,enable_ocr=enable_ocr)
        print("INITIAL:",events)
        for entry in first.values():
            for r in entry.records:
                print(r.source_path,r.locator,r.kind,r.method,repr(r.text[:130]))
        # Delete jobs from complete listing, edit README, change HTML ACL, add txt.
        changed=[replace(s,roles=("security",)) if s.path=="runbook.html" else s
                 for s in sources if s.path!="jobs.csv"]
        (root/"README.md").write_text("# Maven remediation\n\nReview Java 21 test evidence.\n",encoding="utf-8")
        (root/"new.txt").write_text("New synthetic approval evidence.",encoding="utf-8")
        changed.append(Source("new.txt","A",("engineering",)))
        second,events2=reconcile(root,changed,first,enable_ocr=enable_ocr)
        print("INCREMENTAL:",events2)
        print("Active source count:",len(second))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--ocr",action="store_true")
    demo(parser.parse_args().ocr)
