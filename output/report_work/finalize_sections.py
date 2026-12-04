from pathlib import Path
from copy import deepcopy
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree
W=Path(__file__).resolve().parent
path=W.parent/'LABTRACK_Project_Report.docx'
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
w='{'+NS['w']+'}'
with ZipFile(path) as z:data={n:z.read(n) for n in z.namelist()}
root=etree.fromstring(data['word/document.xml']);sects=root.xpath('//w:sectPr',namespaces=NS)
for i,sect in enumerate(sects):
    src=['1_CoverPage.docx','2_Firstpage.docx','3_Certificate.docx','body.docx','body.docx'][i]
    with ZipFile(W/src) as z:ref=etree.fromstring(z.read('word/document.xml')).xpath('//w:sectPr',namespaces=NS)[1 if i==4 else 0]
    for tag in ['pgSz','pgMar','pgBorders','cols','docGrid','pgNumType']:
        for child in list(sect.findall(w+tag)):sect.remove(child)
        child=ref.find(w+tag)
        if child is not None:sect.append(deepcopy(child))
    if i==3:
        # Explicit roman numbering is lost by Word InsertFile; restore from body source.
        pn=sect.find(w+'pgNumType')
        if pn is None:pn=etree.SubElement(sect,w+'pgNumType')
        pn.set(w+'fmt','lowerRoman');pn.set(w+'start','1')
    if i==4:
        pn=sect.find(w+'pgNumType')
        if pn is None:pn=etree.SubElement(sect,w+'pgNumType')
        pn.set(w+'fmt','decimal');pn.set(w+'start','1')
# Order section children according to the OOXML section-properties schema.
order=['headerReference','footerReference','footnotePr','endnotePr','type','pgSz','pgMar','paperSrc','pgBorders','lnNumType','pgNumType','cols','formProt','vAlign','noEndnote','titlePg','textDirection','bidi','rtlGutter','docGrid','printerSettings','sectPrChange']
for sect in sects:
    children=list(sect)
    for child in children:sect.remove(child)
    for child in sorted(children,key=lambda e:order.index(etree.QName(e).localname) if etree.QName(e).localname in order else 99):sect.append(child)
data['word/document.xml']=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
with ZipFile(path,'w',ZIP_DEFLATED) as z:
    for n,b in data.items():z.writestr(n,b)
print('Restored source section patterns and numbering')
