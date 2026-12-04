from pathlib import Path
import json,re
import pypdfium2 as pdf
from PIL import Image,ImageDraw
W=Path(__file__).resolve().parent
doc=pdf.PdfDocument(W/'LABTRACK_Project_Report_final.pdf')
out=W/'qa_final';out.mkdir(exist_ok=True)
pages=[]
for i,page in enumerate(doc):
    text=page.get_textpage().get_text_range()
    pages.append({'page':i+1,'characters':len(text),'text':text})
    im=page.render(scale=1.3333).to_pil().convert('RGB');im.save(out/f'page-{i+1:02}.png')
for start in range(0,len(doc),4):
    sheet=Image.new('RGB',(1610,2310),'#dddddd');dr=ImageDraw.Draw(sheet)
    for j in range(4):
        if start+j>=len(doc):break
        im=Image.open(out/f'page-{start+j+1:02}.png');x=(j%2)*805;y=(j//2)*1155
        dr.text((x+10,y+2),f'PDF PAGE {start+j+1}',fill='black');sheet.paste(im,(x,y+24))
    sheet.save(out/f'sheet-{start//4+1:02}.png')
(W/'page_text.json').write_text(json.dumps(pages,indent=2,ensure_ascii=False),encoding='utf8')
for page in pages:
    lines=[x.strip() for x in page['text'].splitlines() if x.strip()]
    if page['characters']<150:print('Sparse page',page['page'],page['characters'])
print('ERROR TOKENS',[(p['page'],x) for p in pages for x in ['Error!','BACKEND_RESULT','CEUP301','CE363','Project-III'] if x in p['text']])
