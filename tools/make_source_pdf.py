"""Make the source-code PDFs for copyright registration.

Run from the repo root:  python3 tools/make_source_pdf.py
Writes ip/Trinetra_Source_Code_FULL.pdf and ip/Trinetra_Source_Code_First10_Last10.pdf
(the Copyright Office needs the first 10 and last 10 pages, nothing redacted).
Needs: reportlab, pypdf, and the DejaVu Sans Mono font (falls back to Courier).
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader, PdfWriter
MONO, MONO_B = "Courier", "Courier-Bold"
for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "/Library/Fonts/DejaVuSansMono.ttf"):
    if os.path.exists(path):
        pdfmetrics.registerFont(TTFont("Mono", path))
        pdfmetrics.registerFont(TTFont("MonoB", path.replace(".ttf", "-Bold.ttf")))
        MONO, MONO_B = "Mono", "MonoB"
        break
os.makedirs("ip", exist_ok=True)
order=["trinetra/cli.py","trinetra/core/astra.py","trinetra/core/loader.py","trinetra/core/orchestrator.py","trinetra/core/sast.py",
"trinetra/core/fingerprint.py","trinetra/core/memory.py","trinetra/core/report.py","trinetra/core/dashboard.py","trinetra/core/server.py",
"trinetra/studio/paths.py","trinetra/studio/history.py","trinetra/studio/server.py","trinetra/studio/page.py",
"trinetra/brain/base.py","trinetra/brain/registry.py","trinetra/brain/template_brain.py","trinetra/brain/ollama_brain.py","trinetra/brain/claude_brain.py",
"trinetra/feed/watcher.py"]
order+=sorted("trinetra/astras/"+f for f in os.listdir("trinetra/astras") if f.endswith(".py") and not f.startswith("_"))
lines=[]
for f in order:
    lines.append(("H",f))
    for i,l in enumerate(open(f,encoding="utf-8").read().expandtabs(4).splitlines(),1):
        first=True
        while len(l)>112:
            lines.append(("L",(i if first else None,l[:112]))); l="    "+l[112:]; first=False
        lines.append(("L",(i if first else None,l)))
    lines.append(("L",(None,"")))
W,H=A4; per=80
pages=[lines[k:k+per] for k in range(0,len(lines),per)]; N=len(pages)
c=canvas.Canvas("ip/Trinetra_Source_Code_FULL.pdf",pagesize=A4)
c.setTitle("Trinetra v1.0 — source code"); c.setAuthor("Sarthak J Patil")
for n,pg in enumerate(pages,1):
    c.setFont("Helvetica",7.5); c.setFillGray(.35)
    c.drawString(14*mm,H-10*mm,"TRINETRA v1.0 — a self-updating security scanner for source code and web applications — source code listing")
    c.drawRightString(W-14*mm,H-10*mm,f"page {n} of {N}")
    y=H-16*mm
    for kind,val in pg:
        if kind=="H":
            c.setFont(MONO_B,7.4); c.setFillGray(0); c.drawString(14*mm,y,f"FILE: {val}")
        else:
            i,l=val; c.setFont(MONO,6.5); c.setFillGray(.5); c.drawRightString(22*mm,y,str(i) if i else "")
            c.setFillGray(0); c.drawString(24*mm,y,l)
        y-=3.35*mm
    c.showPage()
c.save()
r=PdfReader("ip/Trinetra_Source_Code_FULL.pdf"); w=PdfWriter()
for i in list(range(10))+list(range(N-10,N)): w.add_page(r.pages[i])
w.add_metadata({"/Title":"Trinetra v1.0 — source code (first 10 and last 10 pages)"})
w.write("ip/Trinetra_Source_Code_First10_Last10.pdf")
print(f"{N} pages -> ip/Trinetra_Source_Code_FULL.pdf and ip/Trinetra_Source_Code_First10_Last10.pdf")
