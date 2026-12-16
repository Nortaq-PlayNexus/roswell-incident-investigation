import csv, hashlib, json, shutil, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path('D:/ROSSWELL FULL'); INDEX=ROOT/'00_INDEX'; CATALOG=INDEX/'CATALOG'
UA={'User-Agent':'RoswellArchiveResearch/1.0','Accept':'application/json'}

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for c in iter(lambda:f.read(4*1024*1024),b''): h.update(c)
 return h.hexdigest()

def copy(src,dst,kind):
 src,dst=Path(src),Path(dst)
 if not src.exists(): return None
 dst.parent.mkdir(parents=True,exist_ok=True); d=sha(src)
 if dst.exists() and (dst.stat().st_size!=src.stat().st_size or sha(dst)!=d): raise RuntimeError('different existing destination: '+str(dst))
 if not dst.exists(): shutil.copy2(src,dst)
 return {'source_path':str(src),'destination_path':dst.relative_to(ROOT).as_posix(),'bytes':dst.stat().st_size,'sha256':d,'classification':kind}

url='https://catalog.archives.gov/proxy/v3/records/search?naId=596347939&limit=1&page=1&abbreviated=false'
req=urllib.request.Request(url,headers=UA)
with urllib.request.urlopen(req,timeout=180) as r: data=r.read(); headers={'status':r.status,'content_type':r.headers.get('Content-Type'),'content_length':r.headers.get('Content-Length')}
raw=CATALOG/'nara-596347939-record.json'; raw.write_bytes(data)
receipt={'collection_id':'596347939','label':'NARA Report: Air Force Research Regarding the Roswell Incident, July 1, 1994','url':url,'retrieved_at':datetime.now(timezone.utc).isoformat(),'http_status':headers['status'],'content_type':headers['content_type'],'content_length_header':headers['content_length'],'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'local_path':raw.relative_to(ROOT).as_posix()}
rec_file=INDEX/'nara_596347939_retrieval_receipt.json'; rec_file.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')

imports=[]
imports.append(copy('D:/THE JUICE/uap/457UAP00027_released.pdf',ROOT/'04_OFFICIAL_DOCUMENTS/NARA_NAID_596347939_457UAP00027_released.pdf','official_local_import'))
imports.append(copy('D:/THE JUICE/uap/457UAP00027_released.txt',ROOT/'05_TEXT_DERIVATIVES/NARA_596347939_457UAP00027_released.txt','ocr_derivative_import'))
for src in sorted(Path('D:/THE JUICE/uap/ocr').glob('457UAP00027_released-*.txt')):
 imports.append(copy(src,ROOT/'05_TEXT_DERIVATIVES/NARA_596347939_OCR'/src.name,'ocr_derivative_import'))
for src in sorted(Path('D:/THE JUICE/uap/ocr').glob('457UAP00027_released-*.png')):
 imports.append(copy(src,ROOT/'06_DERIVED_IMAGES_AND_FRAMES/NARA_596347939_OCR'/src.name,'ocr_image_derivative_import'))
imports=[x for x in imports if x]
log=INDEX/'local_imports.tsv'; existing={}
if log.exists():
 with log.open(encoding='utf-8',newline='') as f:
  for row in csv.DictReader(f,delimiter='\t'): existing[row['destination_path']]=row
for row in imports: existing[row['destination_path']]=row
with log.open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['source_path','destination_path','bytes','sha256','classification'],delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(sorted(existing.values(),key=lambda x:x['destination_path']))
print(json.dumps({'receipt':str(rec_file),'imports_added':len(imports),'total_imports':len(existing),'pdf_sha256':next(x['sha256'] for x in imports if x['destination_path'].endswith('.pdf'))},indent=2))
