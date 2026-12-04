from pathlib import Path
from copy import deepcopy
import ast, hashlib, json, re, zipfile
from lxml import etree
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(r'D:/PROJECTS/LABTRACK'); W=ROOT/'output/report_work'; W.mkdir(exist_ok=True)
SKILL=Path(r'C:/Users/LENOVO/.codex/plugins/cache/openai-primary-runtime/documents/26.1025.11240/skills/documents')
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
TITLE='LABTRACK'

def evidence():
    records=[]
    for f in W.glob('*.docx'):
        if not f.name[0].isdigit(): continue
        d=Document(f)
        with zipfile.ZipFile(f) as z:
            inventory=[{'part':n,'size':len(z.read(n)),'sha256':hashlib.sha256(z.read(n)).hexdigest()} for n in z.namelist()]
        records.append({'reference':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'sections':[{'width':s.page_width,'height':s.page_height,'left':s.left_margin,'right':s.right_margin,'top':s.top_margin,'bottom':s.bottom_margin} for s in d.sections],'parts':inventory})
    (W/'template_evidence.json').write_text(json.dumps(records,indent=2),encoding='utf8')
    (W/'artifact.md').write_text('''# LABTRACK report template contract

References: original files in C:/Users/LENOVO/Downloads/Report Format-Development and read-only Word conversions in this folder. Exact hashes, geometry and package inventories are in template_evidence.json. Rendered reference cover, title and certificate are one page each; the guidelines contain ten pages. Declaration source is retained unchanged.

Cover and first-page components: retain centered Garamond typography, 18 pt report/title lines, 16 pt submission blocks and institutional names, 14 pt guide line, existing CHARUSAT/CSPIT images, spacing, borders and 0.8 inch margins. Source page is 8.2701 by 11.6903 inches. Cover has a black page border; first page has no border. Certificate retains Garamond 13 pt justified narrative, institutional branding, blue page border, guide and HOD signature blocks and 1.2/0.8 inch side margins. The user explicitly requests blank student, guide, project, course and semester slots. Replace those sample values with underscore lines. Use LABTRACK for the project title and an existing project logo for the project-image slot. Retain November 2026 from first page. Do not sign or date declarations.

Slots are located in word/document.xml by paragraph/run text and in text boxes by leaf w:p descendants. Titles, student/guide placeholders and course lines are editable; institutional wording and drawings are preserve-only. Replacement spans preserve paragraph/run properties, except highlight is removed from filled/blank slots. Source images and relationships must survive. Front matter may be combined through Word InsertFile, preserving source page patterns; inspect against rendered source.

Body authority is the written guideline, not the sample guideline document geometry. Use A4 210 by 297 mm, left 1.25 inch, other margins 1 inch. Black Times New Roman 12 pt justified body, 1.5 line spacing, no first-line indentation. Chapter headings 16 pt bold uppercase; section headings 14 pt bold uppercase; subsection headings 12 pt bold title case. Lists/code use single spacing with indentation. Double-space separation is represented by 12 pt paragraph after and heading gaps. Chapter/section decimal numbering is explicit. Each chapter starts on a fresh page. Tables and figures are centered, tables captioned above and figures below using chapter.serial numbering. Repeated table headers and flexible row heights are required. Graphs may use color, prose remains black.

Order: source cover, source first page, college certificate, declaration, abstract, acknowledgement, TOC, figure/table lists, chapters 1 to 8, references, appendices. The separate declaration is placed after the certificate so the supplied front-matter order remains intact. No dedication is added. Roman numbering begins at declaration. Arabic numbering restarts at chapter 1. Guidelines conflict over footer page location; use the later explicit BOTTOM RIGHT numbering instruction. Footer also contains the department name in a separate preceding line. Header contains a blank project ID at left and the chapter at right. Original front covers remain unnumbered. Word fields populate TOC and lists and are refreshed before delivery.

Chapters: introduction; project management; system requirements study; system analysis; system design; implementation planning; testing; conclusion and discussion. Object-oriented analysis uses domain class, use case and sequence diagrams; relational schema and ER diagrams supplement them. Appendices hold the source-derived dictionary, module inventory and operating instructions. The project source controls technical facts; prior SRS/presentation material is secondary. Planning effort and costs are identified as estimates. Only checks actually executed are marked passed. Source filenames are cited by numbered local references, official technical sources by numbered bibliography records.

Fidelity gates: unchanged original reference hashes, preserved original institutional graphics and border patterns, no sample title/course values left in editable slots, correct A4 body geometry and styles, populated fields and consistent numbering, all pages rendered and visually inspected. Assembly intentionally changes document length and section count; margins and page furniture differ only between source front matter and guideline body. Native Word is used for conversion/rendering because the packaged renderer has no LibreOffice executable on Windows.
''',encoding='utf8')

def patch_template(src,out,replacements):
    with zipfile.ZipFile(src) as z:
        data={n:z.read(n) for n in z.namelist()}
    tree=etree.fromstring(data['word/document.xml'])
    for p in tree.xpath('//w:p[not(.//w:p)]',namespaces=NS):
        ts=p.xpath('.//w:t',namespaces=NS)
        old=''.join(t.text or '' for t in ts); new=old
        for a,b in replacements: new=new.replace(a,b)
        if new!=old and ts:
            ts[0].text=new
            for t in ts[1:]:t.text=''
            for x in p.xpath('.//w:highlight',namespaces=NS):x.getparent().remove(x)
    data['word/document.xml']=etree.tostring(tree,xml_declaration=True,encoding='UTF-8',standalone=True)
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in data.items():z.writestr(n,b)

evidence()
common=[('"Title of the Project"','LABTRACK'),('“Title of the Project”','LABTRACK'),('�Project title�','LABTRACK'),('“Project title”','LABTRACK'),('Project title','LABTRACK'),('Stud Name (ID) <All group member of project>','________________________________________'),('Students Name (IDs) <All group members of project>','________________________________________'),('Student name (student ID)','____________________________'),('Prof. Name of Internal Guide','____________________________'),('Dr./Prof. Name of Internal Supervisor-1','____________________________'),('Name of Internal Guide','____________________________'),('Project - I (CEUP301)','________________________'),('CEUP301: Project-I','Course ____________________'),('(CEUP301 – Project-I)','Course ____________________'),('(CEUP301 � Project-I)','Course ____________________'),('5th Semester','________ Semester'),('5ᵗʰ Semester','________ Semester'),('for B.Tech Semester 5','for B.Tech Semester ________'),('Designation','________________'),('<<Relevant image of Project>>','PROJECTLOGO')]
for src,out in [('1_CoverPage.docx','cover.docx'),('2_Firstpage.docx','first.docx'),('3_Certificate.docx','certificate.docx')]:
    patch_template(W/src,W/out,common)
    d=Document(W/out)
    for p in d.paragraphs:
        if 'PROJECTLOGO' in p.text:
            for r in p.runs:r.text=''
            p.add_run().add_picture(str(ROOT/'output/branding/labtrack-logo-header-preview.png'),width=Inches(.72))
    d.save(W/out)

# Diagrams are code-drawn report figures, not generated photos.
def font(size=34,bold=False): return ImageFont.truetype('C:/Windows/Fonts/'+('timesbd.ttf' if bold else 'times.ttf'),size)
def canvas(w=1600,h=1100):
    im=Image.new('RGB',(w,h),'white');return im,ImageDraw.Draw(im)
def txt(dr,xy,t,size=34,bold=False,anchor='mm'):
    dr.multiline_text(xy,t,font=font(size,bold),fill='black',anchor=anchor,align='center',spacing=9)
def box(dr,b,t,size=34):
    dr.rounded_rectangle(b,radius=12,outline='black',width=3,fill='white');txt(dr,((b[0]+b[2])/2,(b[1]+b[3])/2),t,size)
def arrow(dr,a,b,label=None):
    import math
    dr.line([a,b],fill='black',width=3);ang=math.atan2(b[1]-a[1],b[0]-a[0]);r=17
    dr.polygon([b,(b[0]-r*math.cos(ang-.45),b[1]-r*math.sin(ang-.45)),(b[0]-r*math.cos(ang+.45),b[1]-r*math.sin(ang+.45))],fill='black')
    if label:txt(dr,((a[0]+b[0])/2+30,(a[1]+b[1])/2-25),label,27)

im,dr=canvas(1600,1100)
for b,t in [((240,30,1360,200),'Browser interface\nReact pages and shared context'),((240,320,1360,490),'FastAPI application\nAuthentication  |  validation  |  workflow services'),((240,620,1360,790),'Persistence layer\nSQLAlchemy AsyncSession and asyncpg'),((240,900,1360,1070),'PostgreSQL\nAssets  |  requests  |  allocations  |  transactions')]:box(dr,b,t,39)
for a,b in [((800,200),(800,320)),((800,490),(800,620)),((800,790),(800,900))]:arrow(dr,a,b)
im.save(W/'architecture.png')

im,dr=canvas(1600,1200)
roles=[('Student',['Browse equipment','Maintain cart','Submit request','Track and return']),('Faculty',['Review students','Borrow equipment','Request event issue','Request transfer']),('HOD',['Review flagged items','Review faculty events','Personal borrowing','Track decisions']),('Lab assistant',['Approve ready items','Scan and issue','Record returns','Receive transfers']),('Administrator',['Manage accounts','Assign labs and HOD','Manage inventory','View analytics'])]
for i,(role,uses) in enumerate(roles):
    y=20+i*235;box(dr,(20,y,350,y+180),role,36);arrow(dr,(350,y+90),(440,y+90));box(dr,(440,y,1580,y+180),'   |   '.join(uses[:2])+'\n'+'   |   '.join(uses[2:]),34)
im.save(W/'usecases.png')

im,dr=canvas(1600,1600)
nodes=[('departments',100,40,'PK id\nUQ code'),('users',1020,40,'PK id  |  FK department_id\nrole  |  is_hod'),('labs',100,380,'PK id  |  FK department_id\nUQ code'),('requests',1020,380,'PK id  |  FK requester_id\nFK faculty_id  |  FK hod_id'),('equipment_models',100,720,'PK id  |  FK lab_id\nrequires_hod_approval'),('request_items',1020,720,'PK id  |  FK request_id\nFK model_id  |  FK lab_id'),('equipment_units',100,1060,'PK asset_id\nFK model_id  |  FK lab_id'),('request_allocations',1020,1060,'PK FK asset_id\nFK request_item_id'),('transactions',560,1400,'PK id  |  FK request_item_id\nFK unit_asset_id  |  FK borrower_id')]
for name,x,y,fields in nodes:box(dr,(x,y,x+480,y+180),name+'\n'+fields,31)
for a,b,lab in [((340,220),(340,380),'1 : many'),((580,130),(1020,130),'1 : many'),((1260,220),(1260,380),'1 : many'),((340,560),(340,720),'1 : many'),((1260,560),(1260,720),'1 : many'),((580,810),(1020,810),'1 : many'),((340,900),(340,1060),'1 : many'),((1260,900),(1260,1060),'1 : many'),((580,1150),(1020,1150),'1 : 0..1'),((340,1240),(560,1450),'1 : many'),((1260,1240),(1040,1450),'via item')]:arrow(dr,a,b,lab)
im.save(W/'er.png')

im,dr=canvas(1600,1500);xs=[120,460,800,1140,1480]
for x,t in zip(xs,['Borrower','API','Approval','Assistant','Database']):
    txt(dr,(x,45),t,34,True);dr.line((x,95,x,1450),fill='#999999',width=2)
steps=[(0,1,'Submit reviewed cart'),(1,4,'Lock borrower and available units'),(4,1,'Reserve exact units; commit'),(1,2,'Notify faculty then HOD if needed'),(2,4,'Record decisions and deadlines'),(3,1,'Approve assigned ready items'),(3,1,'Scan exact reserved asset'),(1,4,'Create ACTIVE loan; set ISSUED'),(3,1,'Scan return and record condition'),(1,4,'Close loan; update unit status')]
for i,(a,b,t) in enumerate(steps):
    y=160+i*128;arrow(dr,(xs[a],y),(xs[b],y));txt(dr,((xs[a]+xs[b])/2,y-34),t,29)
im.save(W/'sequence.png')

im,dr=canvas(1600,1050)
for b,t in [((40,160,440,330),'AVAILABLE'),((600,160,1000,330),'RESERVED'),((1160,160,1560,330),'ISSUED'),((1160,780,1560,950),'MAINTENANCE'),((40,780,440,950),'IN_TRANSIT')]:box(dr,b,t,38)
arrow(dr,(440,245),(600,245),'Submit');arrow(dr,(1000,245),(1160,245),'Checkout')
arrow(dr,(1360,330),(1360,780));txt(dr,(1370,550),'Damaged\nreturn',30)
arrow(dr,(240,330),(240,780));txt(dr,(245,550),'Approved\ntransfer',30)
dr.line([(1560,245),(1585,245),(1585,60),(240,60)],fill='black',width=3);arrow(dr,(240,60),(240,160));txt(dr,(800,30),'Normal return',30)
dr.line([(40,865),(10,865),(10,130),(70,130)],fill='black',width=3);arrow(dr,(70,130),(70,160));txt(dr,(180,100),'Receive transfer',27)
txt(dr,(800,525),'Rejected, cancelled or expired\nunissued reservations release\ntheir units to AVAILABLE.\n\nUnit and request states are separate.',34)
txt(dr,(800,865),'Maintenance release\nreturns unit to AVAILABLE',30)
arrow(dr,(1160,865),(1040,865))
im.save(W/'states.png')

im,dr=canvas(1600,850)
tasks=[('Requirements and workflow',1,2),('Data model and API contracts',2,3),('Authentication and inventory',3,5),('Reservations and approvals',4,7),('Issue return and transfers',6,8),('Regression and interface review',8,10),('Documentation and demonstration',9,10)]
for j in range(10):txt(dr,(620+j*92,70),'W'+str(j+1),30)
for i,(name,a,b) in enumerate(tasks):
    y=145+i*94;txt(dr,(25,y),name,32,anchor='lm');dr.rectangle((578+(a-1)*92,y-23,578+b*92-8,y+23),fill='#d0d0d0',outline='black',width=2)
im.save(W/'gantt.png')

# The body is created from a copy of the guideline package. Its written page rules control the output.
d=Document(W/'5_Report Format-Development.docx')
body=d._element.body
for child in list(body):
    if child.tag!=qn('w:sectPr'):body.remove(child)
sec=d.sections[0];sec.page_width=Mm(210);sec.page_height=Mm(297);sec.left_margin=Inches(1.25);sec.right_margin=sec.top_margin=sec.bottom_margin=Inches(1)
sec.header_distance=Inches(.45);sec.footer_distance=Inches(.4)
for n in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3','Caption']:
    if n not in d.styles:d.styles.add_style(n,WD_STYLE_TYPE.PARAGRAPH)
    s=d.styles[n];s.font.name='Times New Roman';s.font.color.rgb=RGBColor(0,0,0)
    s.paragraph_format.first_line_indent=Inches(0)
    s.paragraph_format.left_indent=Inches(0)
    for x in list(s.element.xpath('.//w:pBdr')):x.getparent().remove(x)
normal=d.styles['Normal'];normal.font.size=Pt(12);normal.font.bold=False;normal.paragraph_format.line_spacing=1.5;normal.paragraph_format.space_after=Pt(12);normal.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
for name,size in [('Title',16),('Heading 1',16),('Heading 2',14),('Heading 3',12)]:
    s=d.styles[name];s.font.size=Pt(size);s.font.bold=True;s.paragraph_format.space_before=Pt(12);s.paragraph_format.space_after=Pt(12);s.paragraph_format.keep_with_next=True;s.paragraph_format.line_spacing=1.5
    s.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
d.styles['Caption'].font.size=Pt(12);d.styles['Caption'].font.italic=False;d.styles['Caption'].paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
for n in ['Figure Caption','Table Caption']:
    if n not in d.styles:d.styles.add_style(n,WD_STYLE_TYPE.PARAGRAPH)
    d.styles[n].base_style=d.styles['Caption']
for x in list(sec._sectPr.xpath('./w:pgBorders')):sec._sectPr.remove(x)
for part in [sec.header,sec.footer]:
    for child in list(part._element):part._element.remove(child)
def field(p,instr,text=''):
    f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),instr);r=OxmlElement('w:r');t=OxmlElement('w:t');t.text=text;r.append(t);f.append(r);p._p.append(f)
def furniture(section,roman=False):
    h=section.header.paragraphs[0] if section.header.paragraphs else section.header.add_paragraph()
    h.text='Project ID ____________________';h.paragraph_format.tab_stops.add_tab_stop(Inches(6.0),WD_ALIGN_PARAGRAPH.RIGHT);h.add_run('\t');field(h,'STYLEREF "Heading 1"')
    h.paragraph_format.line_spacing=1;h.paragraph_format.space_after=Pt(0)
    for r in h.runs:r.font.size=Pt(8)
    f=section.footer.paragraphs[0] if section.footer.paragraphs else section.footer.add_paragraph();f.text='U. & P. U Patel Department of Computer Engineering';f.alignment=WD_ALIGN_PARAGRAPH.RIGHT;f.paragraph_format.line_spacing=1;f.paragraph_format.space_after=Pt(2)
    for r in f.runs:r.font.size=Pt(9)
    p=section.footer.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.RIGHT;p.paragraph_format.line_spacing=1;p.paragraph_format.space_after=Pt(0);field(p,'PAGE')
    pn=OxmlElement('w:pgNumType');pn.set(qn('w:fmt'),'lowerRoman' if roman else 'decimal');pn.set(qn('w:start'),'1');section._sectPr.append(pn)
furniture(sec,True)
# Preliminary pages have no chapter running header.
sec.header.paragraphs[0].text='Project ID ____________________'

def p(t='',style=None):
    q=d.add_paragraph(t,style);q.paragraph_format.widow_control=True
    if '\n' in t:q.alignment=WD_ALIGN_PARAGRAPH.LEFT
    return q
def h(t,level=2):return d.add_heading(t.upper() if level<3 else t,level)
def page(title,chapter=False):
    d.add_page_break();return h(title,1) if chapter else h(title,2)
def table(caption,headers,rows,widths=None):
    c=p(caption,'Table Caption');c.paragraph_format.keep_with_next=True
    t=d.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    widths=widths or [6.02/len(headers)]*len(headers)
    for col,w in zip(t.columns,widths):col.width=Inches(w)
    for c,v in zip(t.rows[0].cells,headers):c.text=v
    for row in rows:
        for c,v in zip(t.add_row().cells,row):c.text=str(v)
    trPr=t.rows[0]._tr.get_or_add_trPr();trPr.append(OxmlElement('w:tblHeader'))
    for ri,row in enumerate(t.rows):
        row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        for ci,c in enumerate(row.cells):
            c.width=Inches(widths[ci]);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER;pr=c._tc.get_or_add_tcPr()
            borders=OxmlElement('w:tcBorders')
            for side in ['top','left','bottom','right']:
                b=OxmlElement('w:'+side);b.set(qn('w:val'),'single');b.set(qn('w:color'),'D9D9D9');b.set(qn('w:sz'),'6');borders.append(b)
            pr.append(borders);sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E7E7E7' if ri==0 else 'FFFFFF');pr.append(sh)
            margins=OxmlElement('w:tcMar')
            for side in ['top','left','bottom','right']:
                e=OxmlElement('w:'+side);e.set(qn('w:w'),'90');e.set(qn('w:type'),'dxa');margins.append(e)
            pr.append(margins)
            for q in c.paragraphs:
                q.paragraph_format.line_spacing=1;q.paragraph_format.space_after=Pt(4);q.paragraph_format.space_before=Pt(4);q.alignment=WD_ALIGN_PARAGRAPH.LEFT
                if ri==0:q.paragraph_format.keep_with_next=True
                for r in q.runs:r.font.name='Times New Roman';r.font.size=Pt(12);r.bold=ri==0
    p().paragraph_format.space_after=Pt(0)
def fig(name,caption,width=6):
    q=p();q.paragraph_format.keep_with_next=True;q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.paragraph_format.line_spacing=1;q.add_run().add_picture(str(W/name),width=Inches(width));p(caption,'Figure Caption')
def code(lines):
    q=p(lines);q.paragraph_format.line_spacing=1;q.paragraph_format.left_indent=Inches(.2);q.paragraph_format.keep_together=True
    for r in q.runs:r.font.name='Courier New';r.font.size=Pt(10)
def paras(*texts):
    for t in texts:p(t)

# Declaration is based on the supplied separate declaration, with the user's blank fields.
h('DECLARATION BY THE CANDIDATE OR CANDIDATES',1)
paras('We/I hereby declare that the project report entitled LABTRACK submitted by us/me to Chandubhai S. Patel Institute of Technology, Changa in partial fulfilment of the requirements for the award of the degree of B.Tech Computer Engineering, from U & P U. Patel Department of Computer Engineering, CSPIT, FTE, is a record of bonafide ____________________ project work carried out by us/me under the guidance of ____________________.',
'We/I further declare that the work carried out and documented in this project report has not been submitted anywhere else either in part or in full and it is the original work, for the award of any other degree or diploma in this institute or any other institute or university.')
p('\nSignature of the candidate ____________________\nName and ID ____________________\n\nSignature of the candidate ____________________\nName and ID ____________________')
p('This is to certify that the above statement made by the candidate is correct to the best of my knowledge.')
p('Internal guide ____________________\nDesignation ____________________\nU & P U. Patel Department of Computer Engineering\nChandubhai S Patel Institute of Technology\nFaculty of Technology and Engineering\nCharotar University of Science and Technology, Changa')
page('ABSTRACT')
paras('LABTRACK is a web application for laboratory inventory management and equipment borrowing that connects physical assets, borrowers, approvals and loan records in one system. It addresses the difficulty of determining which equipment is available, who is responsible for a borrowed unit and when that unit must be returned. The system serves administrators, laboratory assistants, faculty and students, with additional approval responsibilities assigned to departmental heads.',
'The application separates an equipment model from each physical equipment unit. Each unit has a unique asset identifier, a current laboratory and an availability state. Students prepare persistent carts containing equipment types and quantities. Submitting a request reserves exact units atomically, then routes the request through supervising faculty, the borrower’s department HOD when required, and the assigned laboratory assistants. Checkout validates the scanned asset against its reservation before creating a loan. Returns preserve transaction history and update equipment condition and availability.',
'The implementation uses React and Vite for the interface, FastAPI and Pydantic for backend services, and PostgreSQL accessed through asynchronous SQLAlchemy sessions. Additional functions include QR labels, spreadsheet inventory import, faculty event requests, inter-lab transfers, deadline handling, notifications and administrative reports. Row locks, foreign keys, uniqueness constraints and authorization checks support consistency across concurrent users.',
'Verification performed for this report includes 28 passing frontend tests, static lint verification and a successful production frontend build. Backend validation results and unexecuted database integration checks are distinguished in the testing chapter. The project demonstrates asset-level traceability and structured approval handling; operational savings, large-scale capacity and deployment readiness require further pilot measurement.')
p('Keywords: laboratory inventory, equipment borrowing, asset tracking, QR code, approval workflow, React, FastAPI, PostgreSQL.')
page('ACKNOWLEDGEMENT')
paras('We express our gratitude to our project guide ____________________ for guidance in the development and documentation of LABTRACK. We thank the U & P U. Patel Department of Computer Engineering, Chandubhai S. Patel Institute of Technology, and Charotar University of Science and Technology for the academic setting in which this project is presented.',
'We acknowledge the laboratory staff, faculty members and students whose responsibilities informed the system’s user roles and equipment circulation workflows. We also acknowledge the maintainers of the open-source frameworks and tools used to implement the application. Their documentation supported the design of the interface, APIs, relational data model and verification approach.',
'We thank everyone who provided feedback and support during the project. The names and signatures of the project members are given below.')
p('\nProject members ______________________________\n\n____________________________________________\n\n____________________________________________')
page('TABLE OF CONTENTS');field(p(),'TOC \\o "1-3" \\h \\z \\u')
page('LIST OF FIGURES');field(p(),'TOC \\h \\z \\t "Figure Caption,1"')
page('LIST OF TABLES');field(p(),'TOC \\h \\z \\t "Table Caption,1"')

# Main numbered section.
main=d.add_section(WD_SECTION_START.NEW_PAGE);main.header.is_linked_to_previous=False;main.footer.is_linked_to_previous=False
for part in [main.header,main.footer]:
    for e in list(part._element):part._element.remove(e)
furniture(main)
h('CHAPTER 1 INTRODUCTION',1)
h('1.1   PROJECT SUMMARY')
paras('LABTRACK manages laboratory equipment from registration of a physical unit through reservation, academic approval, issue, return and subsequent reuse. Its central record is the individually identified asset, allowing inventory information to be connected to borrower responsibility and transaction history. A laboratory assistant can determine the specific unit assigned to a request instead of relying only on an equipment-type count.',
'The project provides a browser interface for students, faculty, assistants and administrators. Faculty may also act as a departmental HOD through an explicit assignment. The interface exposes each role’s work, while backend permissions determine whether an operation is authorized. PostgreSQL stores the shared records and is the authority for availability and loan state [3, 4].')
h('1.2   PURPOSE')
paras('The purpose is to provide an organized method for controlling the use of shared laboratory equipment. A borrowing transaction requires more than a quantity adjustment: the laboratory must associate a borrower with a physical item, establish a deadline, record the appropriate approvals and confirm its eventual return. LABTRACK brings these steps into one workflow.',
'The intended users include students obtaining equipment for academic work, faculty coordinating use for teaching or events, assistants handling physical custody, and administrators maintaining institutional configuration. The intended benefits are clearer accountability and less repeated reconciliation. No measured reduction in processing time or equipment loss is claimed.')
h('1.3   SCOPE')
paras('The application covers department and laboratory configuration, user management, equipment models and units, QR identification, inventory import, student carts, faculty borrowing, approvals, checkout, returns, extensions, events, transfers, notifications and reports. Units may be available, reserved, issued, under maintenance or in transit. Requests and transactions have separate status models because permission to collect equipment and physical possession are different events.',
'The project does not include a full purchasing and payment system, automatic physical location sensing, biometric identification, automated condition inspection or a machine-learning demand forecast. Procurement suggestions are rule-based prompts. A public production rollout and institution-wide system integration are outside the verified scope of this report.')
h('1.4   OBJECTIVES')
table('Table 1.1   Project Objectives And Observable Outcomes',['Objective','Observable outcome'],[
('Maintain asset identity','Every registered physical unit has a unique asset ID and current laboratory.'),('Control reservations','Submitted requests allocate exact units; draft carts do not consume stock.'),('Enforce approvals','Students and faculty follow department and equipment-specific approval rules.'),('Trace custody','Each checkout records a borrower, asset, request, issuing actor and due date.'),('Support recovery','Returns close loans and update equipment condition and availability.'),('Support oversight','Administrative reports summarize stock, loans, overdue records and trends.')],[1.65,4.37])
h('1.5   TECHNOLOGY AND LITERATURE REVIEW')
paras('React organizes interface behavior into reusable components and supports state-driven rendering [6]. LABTRACK uses pages, contexts and service modules to separate views from API calls. React Router provides navigation, Axios carries HTTP requests, and Vite builds the client application. The package manifest declares the frontend dependencies, while the lockfile determines the resolved installation [3].',
'FastAPI provides an API framework with validation, dependency injection and generated API documentation [1]. Pydantic schemas define accepted request and response structures. SQLAlchemy provides the asynchronous persistence interface used by the backend [7]. PostgreSQL supplies relational constraints and explicit row locking, which are relevant when two borrowers compete for the same available asset [5].',
'The literature consulted here is technical documentation used to explain the selected architecture. It is not an empirical study comparing commercial laboratory systems. Earlier local SRS and presentation artifacts are useful background, but current source code and current approval documentation take precedence where workflows have changed [2, 3, 4].')
table('Table 1.2   Technology Selection',['Layer','Selected technology','Reason'],[('Interface','React and JavaScript','Reusable components for role-specific workflows.'),('Build and routing','Vite and React Router','Client development, packaging and navigation.'),('API','FastAPI and Pydantic','Typed validation and explicit endpoint contracts.'),('Data access','SQLAlchemy and asyncpg','Asynchronous PostgreSQL access and transactions.'),('Database','PostgreSQL','Foreign keys, indexes, row locks and relational integrity.'),('Migrations','Alembic','Versioned database schema changes.'),('Verification','Node test runner and pytest','Focused frontend and backend regression checks.')],[1.1,2.0,2.92])

page('CHAPTER 2 PROJECT MANAGEMENT',True)
h('2.1   PROJECT PLANNING')
paras('The project is organized around the equipment lifecycle rather than independent screens. The first planning task is to define asset identity, user responsibility and valid state transitions. Inventory, reservations and loans must agree before reports can be meaningful. Authentication and laboratory assignment therefore form a foundation for the later borrowing workflows.',
'The work breakdown below is a planning model for explaining the development process. Week allocations and effort are estimates for a comparable student development cycle, not a reconstruction of actual working hours. The repository does not provide an approved timesheet, expenditure ledger or signed milestone schedule.')
h('2.2   DEVELOPMENT APPROACH AND JUSTIFICATION')
paras('An iterative approach is appropriate because borrowing rules affect the database, API and interface together. A useful increment contains a complete scenario such as registering a unit, submitting a request, approving it and recording checkout. Each increment can expose missing authorization checks or mismatched states before the next feature is added.',
'The architecture supports this approach through separate endpoint modules, reusable services, schemas and frontend utilities. Regression tests protect behaviors that can be broken by new workflows, such as the handling of transferred units or mixed carts. Database schema changes are expressed through migrations so that structural changes can be reviewed and applied consistently.')
h('2.3   EFFORT AND COST ESTIMATION')
table('Table 2.1   Illustrative Development Effort Baseline',['Work package','Person-hours','Deliverable'],[('Requirements and policy analysis','20','Roles, scope and workflow rules.'),('Architecture and data design','24','Schema, API and component design.'),('Frontend and shared interface','46','Role portals and operations screens.'),('Backend workflow implementation','60','Inventory, approvals, allocation and loan services.'),('Testing and correction','30','Regression checks and defect resolution.'),('Documentation and demonstration','20','Report, diagrams and demonstration material.'),('Total estimated effort','200','Planning baseline; actual effort is unrecorded.')],[2.1,1.1,2.82])
paras('The baseline assumes existing student computers and an available development database. The named software tools can be obtained without a per-user commercial subscription for this development setup. That does not make deployment free: hosting, backup storage, equipment labels, printing and operational support can create additional costs.',
'A monetary estimate should be completed after deployment scope and procurement rates are known. Labour cost can be calculated as total person-hours multiplied by an agreed hourly rate. Recurring operating cost can be calculated from hosting, storage, email service and support charges. No unsupported currency amount is presented as an actual project expense.')
h('2.4   ROLES AND RESPONSIBILITIES')
table('Table 2.2   Development Responsibilities',['Responsibility','Work','Assigned member'],[('Requirements coordination','Confirm workflow rules and acceptance criteria.','________________'),('Frontend development','Implement pages, forms and request tracking.','________________'),('Backend development','Implement APIs, authorization and services.','________________'),('Database design','Maintain schema, constraints and migrations.','________________'),('Quality assurance','Execute checks and preserve evidence.','________________'),('Documentation','Maintain report and demonstration material.','________________')],[1.7,3.05,1.27])
h('2.5   GROUP DEPENDENCIES')
paras('Frontend implementation depends on stable API payloads and clear error responses. Backend implementation depends on agreed schema relationships and borrowing policies. Testing depends on reproducible fixtures and a separate database when concurrent operations are exercised. Documentation depends on the implemented behavior rather than an earlier design alone.',
'Changes to approvals are especially coupled. A new HOD rule affects equipment configuration, request snapshots, routing, deadlines, assistant visibility and tracking history. Such changes should be reviewed as one vertical workflow and verified at the boundaries between layers.')
h('2.6   PROJECT SCHEDULING')
p('Fig 2.1 gives a proposed ten-week sequence. Parallel bars indicate overlapping work rather than a claim that independent teams were available. Acceptance of a workflow increment should precede reliance on it in later reporting and demonstration tasks.')
fig('gantt.png','Fig 2.1   Illustrative Ten Week Development Schedule')
h('2.7   RISK MANAGEMENT')
table('Table 2.3   Project Risks And Responses',['Risk','Effect','Response'],[('Concurrent stock requests','The same unit could be promised twice.','Atomic allocation and transaction-level locking.'),('Unclear approval rules','Incorrect routing or unauthorized handover.','Document policy and test stage transitions.'),('Stale interface data','A displayed quantity may no longer be available.','Refresh availability and revalidate on submission.'),('External email failure','A borrower may miss an email.','Portal notifications and a retryable outbox.'),('Device camera limitations','Scanning may be unreliable.','Manual identifier input and physical-device testing.'),('Deployment configuration error','The application may fail to connect or authenticate.','Explicit setup instructions and environment checks.')],[1.6,2.0,2.42])

page('CHAPTER 3 SYSTEM REQUIREMENTS STUDY',True)
h('3.1   USER CHARACTERISTICS')
paras('Students primarily need to find available equipment, maintain a cart, select supervising faculty, submit requests and see what action is pending. Their interface must show stock conflicts clearly and preserve the desired cart quantities when availability changes. A student’s access to borrowing history is scoped to their own activity.',
'Faculty members need ordinary borrowing functions, student request review and event coordination. HOD responsibilities are attached to faculty accounts through the is_hod assignment. Assistants work with equipment and requests in their assigned laboratories and perform physical issue and return operations. Administrators configure the shared environment and inspect system-wide reports.')
table('Table 3.1   Users And Main Responsibilities',['User','Primary responsibilities','Important restriction'],[('Student','Browse, cart, submit, track and request extensions.','Cannot bypass supervising faculty review.'),('Faculty','Borrow, supervise requests, coordinate events.','Flagged requests can require own-department HOD.'),('HOD','Make assigned departmental decisions.','HOD is a faculty assignment, not a separate login role.'),('Assistant','Manage assigned labs, approve, issue and return.','Cannot fulfill another assistant’s unassigned lab items.'),('Administrator','Manage users, departments, labs and reports.','Administrative access does not replace physical handover controls.')],[1.0,2.65,2.37])
h('3.2   HARDWARE AND SOFTWARE REQUIREMENTS')
paras('The repository specifies runtime prerequisites but does not establish a benchmarked minimum processor, memory or concurrent-user capacity. The hardware values in Table 3.2 are a practical development baseline for planning. They should be validated against the actual dataset and workload before they are used as deployment limits.',
'A browser client needs network access to the application. Camera-based scanning requires a supported camera and browser permission; manual entry provides a fallback. Server-side workers must remain running for automatic expiry, reminders and queued email delivery. Email provider configuration is optional for the core portal workflow.')
table('Table 3.2   Runtime Requirements And Planning Baseline',['Component','Requirement or baseline'],[('Developer workstation','Suggested: modern dual-core processor, 8 GB RAM and free disk space for dependencies, database and artifacts; not benchmarked minimums.'),('Frontend runtime','Node.js 22.12 or newer, or supported Node 20.19+ in the 20.x line, as documented in the project setup.'),('Backend runtime','Python 3.10 or newer and installed backend dependencies.'),('Database','A running PostgreSQL server with a configured application database.'),('Client','A modern JavaScript-capable browser; camera optional for scanning.'),('Containers','Docker Desktop is optional; local development can run without containers.'),('Connectivity','Client access to frontend and API; database access from backend.')],[1.5,4.52])
h('3.3   ASSUMPTIONS')
paras('Each physical unit is labelled with an identifier that corresponds to its database record. Assistants verify that the item presented at the counter is the item being scanned. Users have valid institutional identities and the administrator maintains departments, assistant assignments and HOD assignments accurately.',
'The application can enforce recorded state and authorization rules but cannot independently confirm the physical location or condition of an item. A return-condition entry is an operator observation. Inventory accuracy therefore depends on disciplined registration, labelling, handover and return procedures.')
h('3.4   DEPENDENCIES')
paras('The system depends on PostgreSQL for persistent data and transactional coordination. The frontend depends on the backend API and consistent configuration of its base URL and allowed origins. Alembic migrations must be applied before the application operates against the intended schema.',
'Optional email delivery depends on provider credentials, network access and account authorization. QR decoding depends on browser and device support. Deployment depends on appropriate process management, database backups and network configuration. No dependency on a live external institutional ERP is implemented as part of the verified scope.')

page('CHAPTER 4 SYSTEM ANALYSIS',True)
h('4.1   STUDY OF THE CURRENT PROBLEM')
paras('A laboratory equipment process must coordinate stock information with academic authorization and physical custody. Where these records are kept separately, a type-level stock count may not identify the actual unit borrowed. Staff may have to reconcile borrower details, due dates and handwritten or spreadsheet entries before deciding whether an item can be issued.',
'This is the problem scenario that motivates LABTRACK. It is not presented as a measured survey of CHARUSAT laboratories. The analysis uses the needs of the equipment lifecycle to identify information that a shared application should maintain and constraints that it should enforce.')
h('4.2   PROBLEMS AND WEAKNESSES')
paras('The main weaknesses addressed are ambiguous asset identity, fragmented request decisions, stock promises that are not reserved, incomplete return history and limited visibility of overdue items. Multi-lab requests add another difficulty: one assistant must not approve or issue equipment outside their assigned scope.',
'A digital solution can still fail if it only reproduces forms. Availability must be recalculated from authoritative unit state; approvals must be enforced on the server; and checkout must link the exact asset to the request. These requirements shape both the data model and transaction boundaries.')
h('4.3   REQUIREMENTS OF THE NEW SYSTEM')
h('4.3.1   Functional Requirements',3)
table('Table 4.1   Functional Requirement Catalogue',['ID','Requirement','Verification focus'],[('FR01','Authenticate users and enforce account state and role.','Inactive and unauthorized users are denied.'),('FR02','Manage departments, labs and assignments.','Assignments determine assistant scope.'),('FR03','Maintain models and physical units.','Asset IDs are unique; current lab is retained.'),('FR04','Import inventory and generate QR labels.','Repeated completed imports do not duplicate stock.'),('FR05','Persist student cart quantities without reserving.','Unavailable items remain visible for revision.'),('FR06','Submit complete requests atomically.','A shortage rolls back every allocation.'),('FR07','Route faculty and HOD approvals.','Later stages cannot bypass an earlier decision.'),('FR08','Approve items within assigned labs.','Cross-lab requests remain item-scoped.'),('FR09','Issue only the exact valid reserved asset.','Wrong lab/model/allocation and repeat scans fail.'),('FR10','Return loans and record condition.','Loan closure and unit state agree.'),('FR11','Support events, extensions and transfers.','Dedicated workflow and deadline rules apply.'),('FR12','Generate notifications and reports.','Recipient and administrator scopes are respected.')],[.65,3.02,2.35])
h('4.3.2   Non Functional Requirements',3)
paras('Consistency requires stock allocation and loan changes to remain valid under concurrent submissions. Security requires authenticated operations, role and assignment checks, password hashing and control of secrets. Maintainability requires separation between routes, schemas, database models and workflow services.',
'Usability requires readable statuses, explicit deadlines, useful validation errors and a usable counter workflow. Reliability requires persistence of notifications and safe retries where duplicate submission is possible. Performance and availability are evaluation goals rather than measured guarantees: no response-time percentile, uptime service level or maximum concurrent-user count was established during this report.')
h('4.4   FEASIBILITY STUDY')
h('4.4.1   Technical Feasibility',3)
p('The selected technologies support the required browser interface, HTTP APIs and relational transactions. PostgreSQL row locks and constraints match the need for exclusive control of physical units [5]. The existing source demonstrates these mechanisms in the implemented allocation and issue services. Wider capacity and production fault recovery still require deployment testing.')
h('4.4.2   Operational And Economic Feasibility',3)
p('The role model follows recognizable laboratory responsibilities, which supports operational adoption. Adoption also requires accurate labels, training and consistent handover practice. Development can use existing hardware and open-source tools, while actual rollout costs depend on hosting, maintenance and institutional requirements. The cost method in Chapter 2 provides an estimate structure without claiming audited expenditure.')
h('4.4.3   Integration Feasibility',3)
p('The API architecture allows future integration with institutional identity or reporting services. Current registration uses university identity rules, but this does not constitute single sign-on or ERP integration. Any integration would require agreed identity mapping, authorization, data ownership and error-handling contracts.')
h('4.5   ACTIVITY AND EVENT ANALYSIS')
table('Table 4.2   System Event Table',['Event','Actor','System response'],[('Cart edited','Student','Persist quantity; report live availability without allocation.'),('Request submitted','Borrower','Validate policy, reserve all units and identify first approver.'),('Faculty decision','Assigned faculty','Record history; reject or advance the request.'),('HOD decision','Assigned HOD','Release surviving items to assistants; reject flagged items when required.'),('Assistant approval','Assigned assistant','Mark own ready items approved for collection.'),('Asset scanned for issue','Assistant','Validate allocation and deadline; create one active loan.'),('Asset returned','Assistant','Close active loan and update unit condition/status.'),('Unissued deadline expires','Background worker','Release expired allocations and notify borrower.'),('Transfer received','Receiving assistant','Complete transfer and update current owning lab.')],[1.7,1.35,2.97])
h('4.6   USE CASE ANALYSIS')
p('Fig 4.1 groups principal use cases by responsible actor. HOD operations use faculty authentication with an additional assignment. A visible control in the browser is only a navigation convenience; authorization is checked again by backend dependencies and workflow services.')
fig('usecases.png','Fig 4.1   Principal Actors And Use Cases')
h('4.7   BORROWING SCENARIO')
paras('A student adds one development board and one HOD-controlled instrument to a cart. Submission verifies the supervising faculty member and reserves exact available units for both lines. Faculty approval is followed by the student’s department HOD decision because at least one line is flagged. The complete request waits for that decision before assistants can act.',
'If the HOD rejects the flagged instrument, only that instrument’s allocations are released; the remaining board can proceed to its assistant. The assistant approves the ready line and scans the exact reserved asset. A normal return closes its loan and makes the unit available. This is an illustrative scenario describing the implemented rules, not a record of an actual student transaction.')
h('4.8   DOMAIN CLASS AND DATA ANALYSIS')
paras('The domain classes distinguish organizational records, asset records, requests and physical transactions. Department relates to users and labs. EquipmentModel describes a type, while EquipmentUnit represents a physical asset and its current laboratory. Request holds shared purpose and approval information; RequestItem holds a model, lab and quantity; RequestAllocation connects an item to an exact unit.',
'Transaction records the actual loan. A unit can appear in many historical transactions but only one active transaction. Request approval and Transaction creation are separate because a borrower may collect approved units at different times. Appendix A documents the fields derived from the current SQLAlchemy model definitions.')
h('4.9   SELECTION OF HARDWARE AND SOFTWARE')
p('A browser-based interface avoids a dedicated desktop installation for each borrower. Python and FastAPI provide a clear API boundary, while PostgreSQL provides the transaction and constraint behavior required for reliable allocation. Cameras are optional convenience devices; the workflow can use manually entered identifiers. Final server sizing should follow load measurement rather than assumptions about campus-wide usage.')

page('CHAPTER 5 SYSTEM DESIGN',True)
h('5.1   SYSTEM APPLICATION DESIGN')
paras('LABTRACK follows a layered design. React pages present forms and status, context providers coordinate shared client state, and service modules call the API. FastAPI routes validate inputs and resolve the current user. Domain services implement allocation, approval, fulfillment, expiry and notifications. SQLAlchemy maps records to PostgreSQL and provides transaction-scoped data access.',
'Fig 5.1 shows the primary request path. The email and reminder workers are supporting processes within the backend lifecycle. They do not replace validation at approval or checkout: deadline and state checks are repeated when an operation is attempted, even if a periodic worker has not yet processed an expired record.')
fig('architecture.png','Fig 5.1   Layered Application Architecture',5.3)
h('5.2   DATABASE AND DOMAIN CLASS DESIGN')
paras('Fig 5.2 summarizes the core mapped classes and relational keys. Each box is an implemented domain class mapped to a table. Arrows show principal one-to-many associations; transactions connect to equipment units, borrowers and request items. The diagram omits supporting tables for readability; Appendix A includes the complete table inventory and core field dictionary.',
'RequestAllocation uses asset_id as its primary key so a unit cannot be held by multiple current allocations. The transaction table has a partial unique index restricting each asset to one ACTIVE loan. Positive-quantity and valid-date constraints prevent invalid records even when application code changes. Foreign-key deletion policies preserve important historical relationships [4].')
fig('er.png','Fig 5.2   Core Domain Classes And Relational Keys')
h('5.3   LOGICAL DATA DESCRIPTION AND NORMALIZATION')
paras('Organizational, inventory and transaction data are separated to avoid storing a borrower’s full details in every loan row. A user is referenced by identifier; an equipment model is stored separately from each physical unit; and each request can contain multiple item rows. Composite uniqueness on request, model and lab prevents duplicate item lines for the same scope.',
'This decomposition supports normalized storage of core entities and avoids repeating groups in the new cart request structure. Some compatibility fields remain on Request for older single-model flows. JSON is also used deliberately for approval history, event requested items and email context. Therefore the entire schema is not described as a formally proven third-normal-form design. New combined-request logic treats RequestItem as authoritative for item and lab details.')
h('5.4   REQUEST ROUTING AND DEADLINE DESIGN')
table('Table 5.1   Approval Routing Rules',['Request type','Academic approval before assistant'],[('Student ordinary equipment','Selected active faculty from the student’s department.'),('Student HOD-controlled equipment','Selected faculty, then the student’s department HOD.'),('Student walk-in request','Faculty approval; HOD-controlled equipment is prohibited.'),('Faculty ordinary equipment','No faculty supervision stage.'),('Faculty HOD-controlled equipment','The faculty borrower’s department HOD.'),('Faculty event or club request','Department HOD, regardless of item classification.'),('HOD personal or event request','No self-approval stage; assigned assistant handles fulfillment.'),('Faculty quick borrow','No academic approval; HOD-controlled equipment is prohibited.')],[2.45,3.57])
paras('Academic review has a seven-day window from submission and does not restart after faculty approval. Collection has a separate seven-day window after the relevant academic stage completes. Both windows are capped by the requested return deadline. In a mixed request, collection begins for surviving items after the HOD decision; assistant approval does not restart the collection clock.',
'Quick borrow is faculty-only and ends at 23:59:59 in India time on the selected day. It cannot be extended using the ordinary extension flow. The backend compares timezone-aware datetimes, while the interface formats dates for users. These rules avoid treating the UTC calendar day as the Indian borrowing day.')
h('5.5   METHOD PSEUDOCODE')
h('5.5.1   Atomic Cart Submission',3)
code('BEGIN transaction\n  lock borrower row\n  check submission key and reviewed cart\n  validate dates, faculty, policy and quantities\n  for each model and lab in deterministic order:\n    select required AVAILABLE units FOR UPDATE SKIP LOCKED\n    if too few units: ROLLBACK and return stock conflict\n  create Request and RequestItem rows\n  copy equipment HOD requirement into each item\n  create exact RequestAllocation rows\n  set units RESERVED; clear submitted draft cart\n  notify first approver\nCOMMIT and return request')
p('The transaction succeeds only if all requested quantities can be allocated. A shortage returns a conflict and retains the draft cart. The borrower lock prevents simultaneous submissions from bypassing the borrower’s item limit. Repeated use of an accepted submission key must not create a second reservation.')
h('5.5.2   Reserved Asset Checkout',3)
code('BEGIN transaction\n  resolve authenticated assistant and assigned labs\n  lock request, item, allocation and unit\n  verify current approval stage and collection deadline\n  verify exact asset, requested model and current lab\n  verify no ACTIVE loan exists for the unit\n  create ACTIVE Transaction with due date\n  remove consumed allocation; set unit ISSUED\n  synchronize item and parent request status\n  queue checkout notification\nCOMMIT')
h('5.5.3   Return Processing',3)
code('BEGIN transaction\n  locate the active loan for the scanned asset\n  verify assistant authority for the owning lab\n  record receiving actor, time, condition and remarks\n  close Transaction as RETURNED\n  set unit AVAILABLE or MAINTENANCE as appropriate\n  recompute item and parent request status\n  create return notification\nCOMMIT')
p('A partially collected request is not complete merely because an early unit has been returned. Unissued allocations and active transactions must be considered together. The current condition handling is an operator-input and rule-based mechanism; it is not automated damage detection.')
h('5.6   SEQUENCE DESIGN')
p('Fig 5.3 shows the main service interactions from submission through return. Faculty and HOD decisions are represented as the approval service stage. The assistant approves ready items and later confirms physical handover; these remain distinct operations.')
fig('sequence.png','Fig 5.3   Request Approval Issue And Return Sequence')
h('5.7   INPUT OUTPUT AND INTERFACE DESIGN')
table('Table 5.2   Important Inputs And Outputs',['Interface','Main input','Output or validation'],[('Registration and login','Institutional identity and password.','Account state, token or readable error.'),('Inventory registration','Model, lab, quantity and unit attributes.','Unique assets and labels.'),('Student cart','Equipment quantities, dates, purpose and faculty.','Availability conflicts or submitted allocation.'),('Approval review','Decision and rejection reason where needed.','Recorded actor, time and next stage.'),('Counter issue','Borrower or request identifier and exact asset.','Active loan or a specific validation failure.'),('Return','Asset, condition and remarks.','Closed loan and updated unit state.'),('Reports','Administrative report selection.','Stock, loan, trend and overdue summaries.')],[1.4,2.1,2.52])
paras('The interface uses role dashboards, searchable lists, forms, modals and notifications. The request tracking dialog separates pending stages from recorded decisions and collection progress. It preserves recorded approver names and timestamps rather than substituting the current assignment into historical decisions.',
'Cart refresh occurs on relevant navigation and edits, with periodic refresh while the cart is open. A final review precedes submission. Server-side checks still resolve conflicts because another user can reserve stock after that review. Appendix B includes recorded development interface samples from repository verification.')
h('5.8   STATE TRANSITION DESIGN')
p('Fig 5.4 summarizes physical-unit states. Request status and transaction status are maintained separately. RESERVED indicates an unissued allocation; ISSUED indicates physical custody by a borrower. IN_TRANSIT is used for an approved inter-lab transfer and cannot be treated as ordinary available stock.')
fig('states.png','Fig 5.4   Physical Equipment Unit State Transitions')
h('5.9   ACCESS CONTROL AND SECURITY DESIGN')
paras('Authentication uses password verification against bcrypt hashes and signed JWT access tokens. Backend dependencies resolve the current active user and enforce the relevant role. Workflow services additionally check ownership, departmental approval assignment and assistant lab scope. Frontend route protection improves navigation but does not constitute the backend security boundary.',
'Input schemas validate quantities, identifiers and date relationships. Database constraints provide a second layer for unique identities, positive quantities, approval assignments and active-loan exclusivity. Secrets belong in local environment configuration rather than report examples or repository content. Deployment still requires careful transport security, access policy, backups and operational review.')

page('CHAPTER 6 IMPLEMENTATION PLANNING',True)
h('6.1   IMPLEMENTATION ENVIRONMENT')
paras('The application is a multiuser system with a graphical browser interface. During local development, Vite serves the React frontend and Uvicorn serves FastAPI, with PostgreSQL running as a separate service. The default documented client port is 5173 and the API port is 8000. The API uses the /api/v1 prefix.',
'An optional Docker Compose configuration packages frontend delivery, backend and database services. The README explicitly identifies Docker startup as not verified on the documented machine. A successful frontend build does not establish that the container stack, email provider or a public deployment has been validated [3].')
h('6.2   MODULE SPECIFICATION')
table('Table 6.1   Main Implementation Modules',['Module','Source location','Responsibility'],[('Identity','app/api/endpoints/auth.py','Account registration, authentication and administration.'),('Inventory','app/api/endpoints/inventory.py','Models, units, imports and asset operations.'),('Cart requests','app/services/cart_requests.py','Cart snapshots, atomic allocations, release and expiry.'),('Approvals','app/services/approvals.py','Faculty/HOD routing, history and deadlines.'),('Fulfillment','app/services/request_fulfillment.py','Item-level checkout and request synchronization.'),('Borrowing API','app/api/endpoints/borrowing.py','Requests, checkout, returns and extensions.'),('Events and transfers','app/api/endpoints/events.py; transfers.py','Dedicated event and transfer workflows.'),('Reports','app/api/endpoints/analytics.py','Administrative aggregates and procurement rules.'),('Notifications','app/services/email_notifications.py; loan_reminders.py','Persistent email outbox and scheduled reminders.'),('Frontend services','src/services and src/context','API access, authentication, cart and shared state.')],[1.15,2.6,2.27])
h('6.3   SECURITY FEATURES')
paras('The backend checks account status and role, verifies assistant assignments and ensures that the acting user is the current approval authority. The data model restricts HOD status to faculty with a department and provides a unique departmental HOD index. Public user identities are normalized and subject to institutional email rules.',
'Allocation and issue operations use locks to protect against concurrent state changes. An exact reserved unit is required for checkout; matching only the model name is insufficient. A partial unique active-loan index adds a database-level safeguard. These are concrete controls against specific errors and do not amount to a claim that every security threat has been independently audited.')
h('6.4   CODING STANDARDS')
paras('Frontend code uses JavaScript modules, React functional components, shared service clients and dedicated utility functions. Common controls such as tables, dialogs, badges and approval tracking reduce repeated interface logic. The oxlint command checks the frontend source and Vite configuration with warnings denied.',
'Backend code separates endpoint declarations, schemas, persistence models and services. Names identify the workflow purpose, such as allocate_request, request_response and deadline. Time-aware values are used for borrowing deadlines. Alembic migrations provide a reviewable sequence of structural changes instead of creating tables ad hoc on a live database.')
h('6.5   IMPLEMENTATION SEQUENCE')
paras('A fresh installation starts with PostgreSQL database creation, dependency installation and environment configuration. The startup preparation command verifies the connection, applies migrations, establishes missing policy defaults and optionally bootstraps the first administrator. The backend and frontend can then be started in separate processes.',
'After installation, the administrator creates departments and labs, assigns assistants and HODs, and establishes user accounts. Inventory is registered and labelled before borrowing begins. A small pilot should validate the complete submission-to-return path with synthetic or approved test data before ordinary users depend on it. Appendix C gives a concise operating sequence.')
h('6.6   REPORTING AND PROCUREMENT IMPLEMENTATION')
paras('Administrative reports aggregate unit status, transaction totals, active and overdue loans, monthly borrowing and popular equipment. An overdue loan is derived from ACTIVE status with a due date earlier than the current time. A separate overdue transaction status is not stored.',
'Procurement suggestions use stock, utilization and pending-request rules. They are not machine-learning predictions. The current pending-demand query uses parent Request.model_id and counts request records, so it may not represent all lines and quantities in combined carts. The lab-utilization query groups through the model’s lab rather than consistently using the unit’s current lab. These limitations matter after multi-item requests and inter-lab transfers and should be corrected before relying on the analytics for purchasing.')

page('CHAPTER 7 TESTING',True)
h('7.1   TESTING PLAN')
paras('Testing is organized around policy, data integrity and user-visible workflow behavior. The most important failures would be duplicate allocation, unauthorized approval, issue of the wrong unit, incorrect deadlines or request completion while equipment is still outstanding. Tests therefore need to cover both valid operations and rejected operations.',
'The report distinguishes tests executed during preparation from database integration tests that exist in the repository but were not enabled. A documented test case is not marked passed merely because the code contains it. Table 7.1 records the actual verification results on 28 October 2026.')
table('Table 7.1   Executed Verification Summary',['Check','Result','Interpretation'],[('Frontend Node test suite','28 passed; 0 failed','Utility checks for approvals, carts, inventory, scanners and tracking.'),('Frontend static lint','Passed','oxlint completed with warnings denied.'),('Frontend production build','Passed with bundle advisory','Vite generated assets; the main JavaScript bundle exceeds the advisory size.'),('Backend pytest suite','BACKEND_RESULT','Database opt-in flags disabled; see coverage boundary below.'),('Database integration scenarios','Not executed in this verification','Require an explicitly configured disposable PostgreSQL test environment.'),('Physical devices and production','Not verified','Camera hardware, provider email and deployment require separate checks.')],[1.65,1.55,2.82])
h('7.2   TESTING STRATEGY AND METHODS')
paras('Frontend tests use the built-in Node test runner to exercise pure utility behavior. They verify that approval queues expose the correct actor’s pending items, scanner validation respects exact reserved assets and lab scope, stock calculations use current unit ownership, and request tracking handles partial decisions and returns.',
'Backend pytest files include schema validation, mocked service behavior, email rendering and optional real-database workflows. Database tests are important because a sequential unit test cannot demonstrate that two concurrent submissions avoid reserving the same last unit. The repository gates these scenarios using explicit environment flags. They were left disabled here to avoid treating a working application database as a disposable test database.')
h('7.3   TEST SUITE DESIGN')
table('Table 7.2   Test Suite Coverage',['Suite','Boundary exercised'],[('approvalQueue.test.js','Faculty/HOD ownership, ready stages and deadline ordering.'),('cart.test.js','Combined requests, exact reserved asset and stale final review.'),('equipmentInventory.test.js','Current lab ownership and status counts after transfers and returns.'),('issueValidation.test.js','Wrong-lab and unauthorized-assistant rejection.'),('requestTracking.test.js','Decision history, partial HOD rejection, cancellation and collection progress.'),('scannerConfig.test.js','Scanning-region geometry for ID cards and equipment.'),('test_cart_validation.py','Strict quantities and valid cart-item structures.'),('test_quick_borrow_deadline.py','Indian-day deadlines and faculty-only quick borrow.'),('test_department_approvals.py','Opt-in database approval, mixed-cart and bypass scenarios.'),('test_cart_integration.py','Opt-in atomic allocation, concurrency, checkout and returns.')],[2.7,3.32])
h('7.4   TEST CASES')
cases=[
('TC01','Reject invalid cart quantities','Quantity 0, -1, 501, fractional, string or boolean.','Schema rejects the invalid quantity.','Backend validation suite.'),
('TC02','Retain a stale cart','A reviewed cart whose stock or quantity changes.','Final review becomes invalid and must be repeated.','Passed in frontend suite.'),
('TC03','Restrict a HOD queue','Requests for a different HOD or already at assistant stage.','Only assigned pending academic items are actionable.','Passed in frontend suite.'),
('TC04','Require exact allocation','Approved item plus asset from the same model but another allocation.','Scanner validation rejects the asset.','Passed in frontend suite.'),
('TC05','Respect current lab','A unit transferred out of its original model lab.','It cannot satisfy a request for the original lab.','Passed in frontend suite.'),
('TC06','Handle partial HOD rejection','One flagged line rejected; ordinary line survives.','Only rejected stock is released; surviving line reaches assistant.','Tracking passed; database scenario not executed.'),
('TC07','Avoid premature completion','An early pickup returned while other units remain unissued.','Tracking retains outstanding collection state.','Passed in frontend suite.'),
('TC08','Reject duplicate last-unit allocation','Two database sessions submit for the same last unit.','Only one allocation succeeds; other submission rolls back.','Database scenario specified; not executed.'),
('TC09','Enforce collection expiry','An approved unissued item after its effective deadline.','Checkout fails and expiry releases unissued allocations.','Database scenario specified; not executed.'),
('TC10','Prevent duplicate active loans','Repeated checkout scan for an already issued asset.','No second ACTIVE transaction can be committed.','Database scenario specified; not executed.'),
('TC11','Use India quick-borrow date','UTC timestamp corresponding to the next calendar day in India.','Due time is 23:59:59 India time on selected day.','Backend quick-borrow suite.'),
('TC12','Restrict assistant scope','Assistant without assignment for the current owning lab.','Issue validation denies the operation.','Passed in frontend suite.')]
for ident,purpose,inp,expected,status in cases:
    h(ident+'   '+purpose.title(),3)
    p('Purpose: '+purpose+'.');p('Required input: '+inp);p('Expected result: '+expected);p('Verification: '+status)
h('7.5   RESULTS AND DISCUSSION')
paras('The frontend test results support the behavior of the tested helpers and regressions. Static lint and a successful build show that the checked client source can be analyzed and packaged. They do not establish correct behavior for every rendered screen, database query or production network condition.',
'The production build emits a large-chunk advisory for its generated JavaScript bundle. This does not fail the build, but route-level code splitting and dependency analysis are useful performance improvements. Database concurrency, actual camera scanning, email-provider authorization, backup recovery and public deployment should be verified separately in a controlled environment.')

page('CHAPTER 8 CONCLUSION AND DISCUSSION',True)
h('8.1   SELF ANALYSIS OF PROJECT VIABILITY')
paras('LABTRACK provides a coherent basis for managing laboratory inventory and borrowing. Its main contribution is the link between a physical unit, its reservation, the approval chain and the resulting loan. The data model and workflow rules address failures that would remain unresolved in a type-level stock list alone.',
'The project is technically viable as a student-developed web application because the implemented layers cover the core lifecycle and have focused regression checks. Operational viability depends on accurate inventory preparation, clear responsibility and a controlled pilot. Financial viability requires actual hosting and support estimates rather than assuming that open-source dependencies eliminate operating costs.')
h('8.2   PROBLEMS ENCOUNTERED AND SOLUTIONS')
table('Table 8.1   Engineering Problems And Design Responses',['Problem','Implemented response'],[('Type counts could hide asset identity.','Separate EquipmentModel and EquipmentUnit records.'),('Two users could compete for the last unit.','Lock and reserve exact units atomically.'),('One request could span multiple labs.','RequestItem and per-lab assistant decisions.'),('Approval could be confused with possession.','Separate academic review, assistant approval and checkout.'),('Mixed HOD decisions could block ordinary items.','Release only rejected flagged lines and advance survivors.'),('Returns could finish a partly collected request early.','Recompute state using both allocations and transactions.'),('Transfers could leave stale lab assumptions.','Validate physical units against their current owning lab.'),('Optional email could fail.','Persistent portal notifications and retryable email outbox.')],[2.6,3.42])
h('8.3   SUMMARY OF PROJECT WORK')
paras('The implemented system includes role-based access, department and lab management, physical asset registration, QR labels, inventory imports, persistent carts, multi-stage approvals, precise asset checkout, returns, events, transfers, notifications and administrative reporting. These functions share a relational database and a service layer that applies policy across requests.',
'The verification performed for this report confirms the stated frontend checks and the separately reported backend results. The source also includes optional database integration scenarios. The report does not infer successful execution of those scenarios from their existence or infer a measured campus outcome from the presence of working features.')
h('8.4   LIMITATIONS')
paras('The system relies on assistants to verify physical handover and record condition accurately. Camera scanning is subject to device support and permission. Automatic expiry and reminder handling require a running backend worker. External email delivery requires valid provider configuration and authorization.',
'Analytics require further alignment with the new request-item model and current-lab ownership. Procurement suggestions count parent requests rather than all item quantities, and lab utilization can follow a model’s original lab. The application has not been benchmarked for institution-wide load. A successful local build and utility suite do not establish production readiness or complete security assurance.')
h('8.5   FUTURE ENHANCEMENTS')
paras('The next improvements should prioritize analytics correctness, broader end-to-end regression coverage and a controlled one-lab pilot. The pilot can measure issue and return handling time, inventory mismatches, overdue frequency and availability conflicts. These should be collected as observed measures before claims of efficiency gains are made.',
'Further work can include route-level client code splitting, improved accessibility and physical-device testing, institutional single sign-on, richer asset condition records, scheduled maintenance and exportable operational reports. Demand forecasting should only be considered after adequate historical data and evaluation criteria are available. Backup restoration and deployment monitoring should be exercised before wider adoption.')

page('REFERENCES',True)
refs=[
('1','FastAPI','Features. Official framework documentation. https://fastapi.tiangolo.com/features/ (accessed 28 October 2026).','This source explains validation, dependency injection and API documentation facilities relevant to the backend framework selection. The project-specific routing and authorization rules are established by LABTRACK source rather than this general framework reference.'),
('2','LABTRACK Project Repository','backend/DEPARTMENT_APPROVALS.md and backend/CART_REQUESTS.md. Local workflow documentation inspected 28 October 2026.','These documents describe current department approval routing, combined carts, reservation handling, collection deadlines and integration verification procedures. Department approval rules supersede earlier assistant-only routing descriptions.'),
('3','LABTRACK Project Repository','README.md, package.json, package-lock.json and backend/requirements.txt. Local implementation and setup records inspected 28 October 2026.','These records identify the application scope, dependency declarations, resolved frontend installation and documented startup procedure. They support the implementation environment and module descriptions in this report.'),
('4','LABTRACK Project Repository','backend/app/db/models.py; backend/app/services; backend/app/api; src; tests; backend/tests. Local source inspected 28 October 2026.','The current source provides the primary evidence for domain classes, relational constraints, allocation, approval and fulfillment behavior. Test results reported in Chapter 7 refer to checks actually executed during report preparation.'),
('5','PostgreSQL Global Development Group','PostgreSQL Documentation, Explicit Locking. https://www.postgresql.org/docs/current/explicit-locking.html (accessed 28 October 2026).','The documentation explains lock behavior relevant to controlling concurrent access to rows. It supports the rationale for reserving physical units within transactions; it is not evidence that every LABTRACK concurrency scenario has been executed.'),
('6','React','Quick Start. Official React documentation. https://react.dev/learn (accessed 28 October 2026).','The component and state model described in this reference provides background for the client architecture. LABTRACK applies those ideas through role pages, shared context and reusable controls.'),
('7','SQLAlchemy Authors','Asynchronous I/O, SQLAlchemy 2.0 Documentation. https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html (accessed 28 October 2026).','This reference explains asynchronous database integration and session usage. It supports discussion of the data-access layer, while the project schema and service code define the application-specific transaction boundaries.')]
for number,author,cite,desc in refs:
    p('['+number+'] '+author+'. '+cite);p(desc)

page('APPENDIX A DATA DICTIONARY',True)
p('The following dictionary is derived from the current canonical SQLAlchemy model source. PK means primary key, FK means foreign key and UQ means uniqueness. A nullable value is allowed only where the model declaration permits it. Defaults and compound constraints remain defined in the canonical model and Alembic migrations [4].')
tree=ast.parse((ROOT/'backend/app/db/models.py').read_text(encoding='utf8'))
models=[]
for cls in [n for n in tree.body if isinstance(n,ast.ClassDef)]:
    tab=None;cols=[]
    for stmt in cls.body:
        if not isinstance(stmt,ast.Assign) or not isinstance(stmt.targets[0],ast.Name):continue
        name=stmt.targets[0].id
        if name=='__tablename__':tab=ast.literal_eval(stmt.value)
        if isinstance(stmt.value,ast.Call) and ast.unparse(stmt.value.func)=='Column':
            val=stmt.value;kw={v.arg:ast.unparse(v.value) for v in val.keywords};args=val.args
            dtype=ast.unparse(args[0]) if args else 'Unspecified';dtype=dtype.replace('_enum(','Enum(')
            fks=[a.args[0].value for a in args if isinstance(a,ast.Call) and ast.unparse(a.func)=='ForeignKey']
            marks=[]
            if kw.get('primary_key')=='True':marks.append('PK')
            if kw.get('unique')=='True':marks.append('UQ')
            if fks:marks.append('FK '+', '.join(fks))
            required='Required' if kw.get('nullable')=='False' or kw.get('primary_key')=='True' else 'Nullable'
            cols.append((name,dtype,'; '.join(marks) or required,required))
    if tab:models.append((cls.name,tab,cols))
table('Table A.1   Canonical Table Inventory',['Class','Table','Purpose'],[(name,tab,{'LegacyColumnValue':'Migration preservation records.','AssetSequence':'Atomic asset-number counters.','SystemSetting':'Configurable policy values.'}.get(name,'Domain records for '+re.sub(r'(?<!^)(?=[A-Z])',' ',name).lower()+'.')) for name,tab,cols in models],[1.7,2.0,2.32])
selected={'Department','User','Lab','LabAssistantAssignment','EquipmentModel','EquipmentUnit','Request','RequestItem','RequestAllocation','CartItem','Transaction','ExtensionRequest','Transfer','TransferUnit','EventRequest','EventIssue','Notification','NotificationEmail'}
for ix,(name,tab,cols) in enumerate([m for m in models if m[0] in selected],2):
    h(name+'   '+tab,3)
    rows=[]
    for col,typ,key,required in cols:
        # Keep the printed enum type legible without reproducing SQL type-name plumbing.
        typ=re.sub(r"Enum\((\w+),.*",r'Enum',typ)
        typ=typ.replace('DateTime(timezone=True)','Timestamp TZ')
        rows.append((col,typ,key if key!=required else required))
    table('Table A.'+str(ix)+'   '+name+' Fields',['Field','Type','Key or nullability'],rows,[2.0,1.6,2.42])

page('APPENDIX B INTERFACE SAMPLES',True)
p('These are captured development interfaces retained in the repository’s cart verification evidence. They show sample accounts and inventory from that verification session. They illustrate interface behavior rather than a claim about live institutional stock or every current approval stage.')
for ix,(name,caption) in enumerate([('unavailable-cart-desktop.png','Cart With Availability Feedback'),('unavailable-cart-mobile.png','Mobile Cart View'),('assistant-combined-request.png','Assistant Combined Request View')],1):
    if ix>1:d.add_page_break()
    source=ROOT/'output/cart-qa'/name
    if source.exists():
        im=Image.open(source);maxw=6.0;maxh=6.8;width=min(maxw,maxh*im.width/im.height)
        q=p();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.paragraph_format.keep_with_next=True;q.add_run().add_picture(str(source),width=Inches(width));p(f'Fig B.{ix}   '+caption,'Figure Caption')

page('APPENDIX C INSTALLATION AND OPERATION',True)
h('C.1   INITIAL SETUP',3)
paras('Create the PostgreSQL database and install the frontend dependencies and backend Python requirements. Configure the backend environment with the database connection, a private signing secret, allowed client origins and optional bootstrap administrator details. Keep credentials outside this report. Normal startup does not populate demonstration users or equipment.',
'Run the preparation command before starting Uvicorn. The preparation command applies pending Alembic migrations and checks the database. Existing administrator credentials are not reset on each startup. After the first successful administrator setup, remove the bootstrap password from the environment configuration.')
code('Frontend dependency installation from project root:\n  npm ci\nBackend dependency installation from backend:\n  python -m venv venv\n  .\\venv\\Scripts\\python.exe -m pip install -r requirements.txt')
h('C.2   START THE APPLICATION',3)
code('Backend terminal, from backend directory:\n  .\\venv\\Scripts\\python.exe -m app.startup\n  .\\venv\\Scripts\\python.exe -m uvicorn app.main:app --reload\n\nFrontend terminal, from project root:\n  npm run dev -- --port 5173 --strictPort\n\nClient: http://localhost:5173\nAPI documentation: http://localhost:8000/docs\nHealth endpoint: http://localhost:8000/health')
h('C.3   ADMINISTRATIVE PREPARATION',3)
p('Register departments and laboratories, assign assistants and departmental HODs, and establish authorized accounts. Add equipment models and units or perform a verified import. Print and attach asset labels. Confirm that a unit’s current lab and identifier match its physical location before it is offered for borrowing.')
h('C.4   BORROWING AND RETURN',3)
p('A student reviews a cart, selects supervising faculty, supplies valid dates and submits. The appropriate faculty and HOD make their decisions. The assigned assistant approves ready items and scans the exact reserved assets at handover. At return, the assistant records condition and remarks and confirms that the loan closes. Borrowers use request tracking and their own history to follow progress.')
h('C.5   VERIFICATION COMMANDS',3)
code('From project root:\n  node --test tests/*.test.js\n  npm run lint\n  npm run build\n\nFrom backend:\n  .\\venv\\Scripts\\python.exe -m pytest tests -q')
p('Real database integration scenarios require their explicit opt-in environment flags and a controlled test database. The default backend test invocation can skip those scenarios. Keep the backend running for expiry and reminders. External email should be enabled only after provider configuration is validated. Operational backup and restore procedures should be exercised before a wider rollout.')

d.core_properties.title='LABTRACK Project Report';d.core_properties.subject='Laboratory inventory and equipment borrowing';d.core_properties.author='';d.core_properties.keywords='LABTRACK laboratory inventory project report'
settings=d.settings.element
upd=OxmlElement('w:updateFields');upd.set(qn('w:val'),'true');settings.append(upd)
# Give body styles unique names so Word assembly cannot substitute a front-cover style.
mapping={}
for old in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3','Caption','Figure Caption','Table Caption']:
    s=d.styles[old];newid='LT'+re.sub('[^A-Za-z0-9]','',old);new=deepcopy(s.element);new.set(qn('w:styleId'),newid)
    name=new.find(qn('w:name'));name.set(qn('w:val'),'LT '+old)
    new.attrib.pop(qn('w:default'),None)
    d.styles.element.append(new);mapping[s.style_id]=newid
for s in d.styles:
    if not s.style_id.startswith('LT'):continue
    for el in s.element.xpath('./w:basedOn|./w:next|./w:link'):
        if el.get(qn('w:val')) in mapping:el.set(qn('w:val'),mapping[el.get(qn('w:val'))])
    if s.name in ['LT Heading 1','LT Heading 2','LT Heading 3']:
        ol=OxmlElement('w:outlineLvl');ol.set(qn('w:val'),str(int(s.name[-1])-1));s.element.get_or_add_pPr().append(ol)
for para in d._element.body.xpath('.//w:p'):
    pr=para.find(qn('w:pPr'))
    if pr is None:pr=OxmlElement('w:pPr');para.insert(0,pr)
    sty=pr.find(qn('w:pStyle'))
    if sty is None:sty=OxmlElement('w:pStyle');sty.set(qn('w:val'),mapping['Normal']);pr.insert(0,sty)
    elif sty.get(qn('w:val')) in mapping:sty.set(qn('w:val'),mapping[sty.get(qn('w:val'))])
for el in d._element.xpath('.//w:fldSimple'):
    ins=el.get(qn('w:instr'),'');ins=ins.replace('"Figure Caption,1"','"LT Figure Caption,1"').replace('"Table Caption,1"','"LT Table Caption,1"');el.set(qn('w:instr'),ins)
for s in d.sections:
    for el in s.header._element.xpath('.//w:fldSimple'):
        el.set(qn('w:instr'),el.get(qn('w:instr'),'').replace('"Heading 1"','"LT Heading 1"'))
for t in d.tables:
    for row in t.rows:
        for c in row.cells:
            for q in c.paragraphs:
                for r in q.runs:
                    r.text=r.text.replace('BACKEND_RESULT','11 passed; 3 warnings').replace('Backend pytest suite','Backend cart validation').replace('Database opt-in flags disabled; see coverage boundary below.','Strict quantities and cart structure. The broader suite stalled and was interrupted.')
for q in d.paragraphs:
    if q.text=='Verification: Backend validation suite.':q.text='Verification: Passed in the 11-test backend cart-validation suite.'
    if q.text=='Verification: Backend quick-borrow suite.':q.text='Verification: Scenario specified; the quick-borrow suite did not complete in this verification.'
d.save(W/'body.docx')
(W/'content_stats.json').write_text(json.dumps({'words':sum(len(q.text.split()) for q in d.paragraphs),'tables':len(d.tables),'figures':len(d.inline_shapes),'models':len(models)},indent=2))
print('Created front matter and body:',W/'body.docx')
