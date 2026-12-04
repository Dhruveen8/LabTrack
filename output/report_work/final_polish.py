from pathlib import Path
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
P=Path(r'D:/PROJECTS/LABTRACK/output/LABTRACK_Project_Report.docx')
d=Document(P)
for name,size in [('LT Heading 1',16),('LT Heading 2',14),('LT Heading 3',12)]:
    d.styles[name].font.name='Times New Roman';d.styles[name].font.size=Pt(size);d.styles[name].font.bold=True
for t in d.tables:
    is_body=any(q.style.name.startswith('LT ') for row in t.rows for c in row.cells for q in c.paragraphs)
    if not is_body:continue
    for row in t.rows:
        for c in row.cells:
            mar=c._tc.get_or_add_tcPr().find(qn('w:tcMar'))
            if mar is not None:
                for side in ['top','bottom']:
                    e=mar.find(qn('w:'+side))
                    if e is not None:e.set(qn('w:w'),'70')
            for q in c.paragraphs:
                q.paragraph_format.space_before=Pt(2);q.paragraph_format.space_after=Pt(2)
                if q.text.strip()=='________________':
                    for i,r in enumerate(q.runs):r.text='________' if i==0 else ''
    if len(t.rows)==3 and t.rows[1].cells[0].text=='transfer_id' and t.rows[2].cells[0].text=='unit_asset_id':
        for row in t.rows[1:]:
            q=row.cells[2].paragraphs[0]
            q.runs[0].text='PK; '+q.runs[0].text
paras=list(d.paragraphs)
for i,q in enumerate(paras):
    if q.style.name.startswith('LT Heading'):
        prev=q._p.getprevious()
        if prev is not None and prev.tag==qn('w:p'):
            breaks=prev.xpath('.//w:br[@w:type="page"]')
            text=''.join(prev.xpath('.//w:t/text()'))
            if breaks and not text.strip():
                q.paragraph_format.page_break_before=True;prev.getparent().remove(prev)
    if q.text.startswith('TC') and q.style.name=='LT Heading 3':
        for item in paras[i:i+4]:item.paragraph_format.keep_with_next=True
for s in d.sections:
    for el in s.header._element.xpath('.//w:r'):
        rp=el.find(qn('w:rPr'))
        if rp is None:rp=OxmlElement('w:rPr');el.insert(0,rp)
        sz=rp.find(qn('w:sz'))
        if sz is None:sz=OxmlElement('w:sz');rp.append(sz)
        sz.set(qn('w:val'),'16')
d.save(P)
print('Applied final table, heading and test-case pagination polish')
