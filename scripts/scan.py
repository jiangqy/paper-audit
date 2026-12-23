"""Prepare local evidence only. Requires pdfplumber for extraction."""
import argparse, hashlib, json, re
from pathlib import Path
from collections import defaultdict

a=argparse.ArgumentParser()
a.add_argument('folder',type=Path)
a.add_argument('--paper',action='append')
a.add_argument('--incremental',action='store_true')
args=a.parse_args()
root=args.folder.resolve(strict=True)
def norm(s):
    return s.casefold().replace('-','_').removesuffix('.pdf')
def save(p,data):
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
files=[p for p in root.iterdir() if p.is_file() and p.suffix.lower()=='.pdf' and p.resolve().parent==root]
index=root/'information.md'
lines=index.read_text(encoding='utf-8-sig').splitlines() if index.exists() else [p.name+', N/A' for p in files]
issues=[]
entries=defaultdict(list)
for i,line in enumerate(lines,1):
    if '.pdf' not in line.lower() or line.strip().startswith(('#','<!--')): continue
    s=re.sub(r'^[-*+]\s+','',line.strip().strip('|').strip())
    parts=re.split(r'\s*[|,，]\s*',s,maxsplit=1)
    name=parts[0].strip(' `')
    url=parts[1].split('|')[0].strip() if len(parts)>1 else ''
    url=re.sub(r'^\[.*?\]\((.*?)\)$',r'\1',url).strip('<> `')
    matches=[p for p in files if p.name==name] or [p for p in files if norm(p.name)==norm(name)]
    if len(matches)!=1:
        issues.append(f'L{i} 缺失或多义 {name}'); continue
    p=matches[0]
    if p.name!=name: issues.append(f'L{i} 按唯一近似名匹配 {name} → {p.name}')
    if url.lower() in ('n/a','-','无',''): url=''
    elif not re.fullmatch(r'https://github\.com/[\w.-]+/[\w.-]+/?',url) or any(x in ('.','..') for x in url.split('/')):
        issues.append(f'L{i} 链接需人工核对'); url=''
    entries[p].append(url)
issues.extend('未索引 '+p.name for p in files if p not in entries)
rows=[]
groups=defaultdict(list)
for p,urls in entries.items():
    if args.paper and norm(p.name) not in map(norm,args.paper): continue
    if len(urls)>1: issues.append('重复条目 '+p.name)
    url=urls[0] if len(set(urls))==1 else ''
    key=hashlib.sha256(p.read_bytes()+b'\0'+url.encode()).hexdigest()
    folder=root/'cache'/'paper-audit'/key
    folder.mkdir(parents=True,exist_ok=True)
    target=folder/'pages.json'
    row=dict(pdf=p.name,github=url,key=key,cache=str(folder),report=str(root/'reports'/p.stem/'Audit.md'))
    rows.append(row)
    try:
        if args.incremental and target.exists():
            pages=json.loads(target.read_text(encoding='utf8'))
        else:
            import pdfplumber
            pages=[]
            with pdfplumber.open(p) as doc:
                for page in doc.pages:
                    pages.append(dict(page=page.page_number,text=page.extract_text() or '',tables=page.extract_tables(),images=[list(im[k] for k in ('x0','top','x1','bottom')) for im in page.images]))
            save(target,pages)
        row['pages']=len(pages)
        row['check_visual']=[x['page'] for x in pages if len(x['text'].strip())<50]
        for x in pages:
            for j,line in enumerate(x['text'].splitlines(),1):
                nums=re.findall(r'(?<![\w.])[-+]?\d*\.\d+%?',line)
                if len(nums)>=3: groups[tuple(nums)].append([p.name,x['page'],j,line])
    except Exception as e:
        row['error']=str(e)
out=root/'cache'/'paper-audit'
out.mkdir(parents=True,exist_ok=True)
save(out/'scan.json',dict(issues=issues,papers=rows,repeated=[v for v in groups.values() if len(v)>1]))
print(out/'scan.json',len(rows),'papers',len(issues),'notices')
report=['# 本地初筛（待人工复核）','',*['- '+s for s in issues]]
for r in rows:
    report.extend(['','## '+r['pdf'],r['github'] or '无可用仓库链接','',r.get('error') or f"提取 {r['pages']} 页，文字稀少页 {r['check_visual']}"])
report.extend(['','## 重复小数序列候选','仅比较提取文本中每行至少三个小数的完整序列。未命中不能排除其他重复。'])
for hits in groups.values():
    if len(hits)>1:
        report.append('')
        for name,page,j,line in hits:
            report.append(f'    {name} p.{page} L{j}  {line}')
(out/'Screening.md').write_text('\n'.join(report),encoding='utf8')
