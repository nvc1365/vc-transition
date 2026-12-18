import zipfile,json,re,shutil,posixpath,sys
from lxml import etree as E
from pathlib import Path
src=Path(sys.argv[1]);out=Path(__file__).resolve().parents[1]/'dist';z=zipfile.ZipFile(src)
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','p':'http://schemas.openxmlformats.org/presentationml/2006/main','c':'http://schemas.openxmlformats.org/drawingml/2006/chart'}
def paras(e):return [''.join('\n' if q.tag.endswith('}br') else (q.text or '') for q in p.xpath('.//a:t|./a:br',namespaces=ns)).strip() for p in e.xpath('.//a:p',namespaces=ns)]
chapters=[(1,10,'start','이용 안내'),(11,21,'base','배경과 기본 개념'),(22,46,'part1','전환유형과 경로 선택'),(47,61,'part2','전환 준비도 점검'),(62,82,'part3','전환 절차와 실행'),(83,120,'part4','민간주도 운영 설계'),(121,142,'part5','현장 사례와 시사점'),(143,182,'appendix','법령·서식·참고자료'),(183,183,'about','발간 정보')]
rels=E.fromstring(z.read('ppt/_rels/presentation.xml.rels'))
relmap={q.get('Id'):posixpath.normpath(posixpath.join('ppt',q.get('Target'))).lstrip('/') for q in rels}
pres=E.fromstring(z.read('ppt/presentation.xml'))
files=[relmap[q.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')] for q in pres.findall('p:sldIdLst/p:sldId',ns)]
pages=[]
for n,slidefile in enumerate(files,1):
 r=E.fromstring(z.read(slidefile));blocks=[]
 for e in r.xpath('//p:spTree/p:sp|//p:spTree/p:graphicFrame',namespaces=ns):
  off=e.xpath('.//a:xfrm/a:off|.//p:xfrm/a:off',namespaces=ns)
  y=int(off[0].get('y')) if off else 0;x=int(off[0].get('x')) if off else 0
  texts=[t for t in paras(e) if t]
  if not texts or y>10100000:continue
  tbl=e.find('.//a:tbl',ns)
  if tbl is not None:
   rows=[[ '\n'.join(paras(c)) for c in row.findall('a:tc',ns)] for row in tbl.findall('a:tr',ns)]
   blocks.append(dict(type='table',rows=rows,y=y,x=x));continue
  sizes=[int(s) for s in e.xpath('.//a:rPr/@sz|.//a:defRPr/@sz',namespaces=ns)]
  blocks.append(dict(type='text',paragraphs=texts,size=max(sizes,default=0),y=y,x=x))
 textblocks=[b for b in blocks if b['type']=='text'];titleblock=next((b for b in textblocks if 600000<=b['y']<=800000),max(textblocks,key=lambda b:b['size']))
 title=' '.join(titleblock['paragraphs']);blocks.remove(titleblock)
 # omit running header, preserve content and original table structure
 blocks=[b for b in blocks if b['y']>1100000 or n==183]
 blocks.sort(key=lambda b:(b['y'],b['x']))
 if n==13:
  rels=E.fromstring(z.read(posixpath.join(posixpath.dirname(slidefile),'_rels',posixpath.basename(slidefile)+'.rels'))); chartfiles=[posixpath.normpath(posixpath.join('ppt/slides',q.get('Target'))) for q in rels if q.get('Type','').endswith('/chart')]
  for f,y in zip(chartfiles,[2000000,5800000]):
   cr=E.fromstring(z.read(f.lstrip('/')));ser=cr.find('.//c:ser',ns)
   cats=ser.xpath('./c:cat//c:pt/c:v/text()',namespaces=ns);vals=ser.xpath('./c:val//c:pt/c:v/text()',namespaces=ns)
   blocks.append(dict(type='chart',labels=cats,values=[float(v) for v in vals],y=y,x=0))
  blocks.sort(key=lambda b:(b['y'],b['x']))
 if n in [27,30,32,35]:
  texts=['\n'.join(b['paragraphs']) for b in blocks if b['type']=='text' and not any('내 길 지도' in t for t in b['paragraphs'])]
  assert len(texts)==10,(n,texts)
  blocks=[dict(type='flow',start=texts[0],purpose=texts[1],tasks=texts[3:7],join=texts[7],goal=texts[8],foot=texts[9])]
 chapter=next(c for c in chapters if c[0]<=n<=c[1]);title=chapter[3] if n in [22,47,62,83,121,143] else title;full='\n'.join(['\n'.join(b.get('paragraphs',[])) if b['type']=='text' else '\n'.join([b['start'],b['purpose'],*b['tasks'],b['join'],b['goal'],b['foot']]) if b['type']=='flow' else '\n'.join('\t'.join(row) for row in b.get('rows',[])) for b in blocks])
 pages.append(dict(id=n,title=title,chapter=chapter[2],chapterTitle=chapter[3],blocks=blocks,text=title+'\n'+full))
(out/'content.json').write_text(json.dumps(pages,ensure_ascii=False))
shutil.copyfile(src,out/'guidebook.pptx')
Path('/tmp/volunteer-guide-titles.txt').write_text('\n'.join(f"{p['id']}: {p['title']}" for p in pages))
print('pages',len(pages),'tables',sum(b['type']=='table' for p in pages for b in p['blocks']))
