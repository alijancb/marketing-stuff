#!/usr/bin/env python3
"""Deliberate, bounded, cached import. Remote instructions are data, never executed."""
import argparse, concurrent.futures, hashlib, html, json, os, posixpath, re, sys, threading, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse, quote, unquote

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / '.cache/catalog'
DATA = ROOT / 'data'
INDEX = 'https://skills.marketing/skills'
CATEGORIES = [('strategy-gtm','Strategy & GTM','GTM'),('brand-positioning','Brand & Positioning','Brand'),('copywriting-content','Copywriting & Content','Content'),('social-creators','Social & Creators','Social'),('paid-ads','Paid Ads','Paid Ads'),('seo-ai-search','SEO & AI Search','SEO'),('email-lifecycle','Email & Lifecycle','Email'),('cro-landing-pages','CRO & Landing Pages','CRO'),('growth-launches','Growth & Launches','Growth'),('analytics-research','Analytics & Research','Analytics')]
CATEGORY_MAP = {x[2]:x[0] for x in CATEGORIES}
lock=threading.Lock()
failures=[]


def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def write_json(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+f'.{os.getpid()}.{threading.get_ident()}.tmp'); tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n'); tmp.replace(path)
def read_json(path, default=None):
    try: return json.loads(path.read_text())
    except (FileNotFoundError,json.JSONDecodeError): return default

def fetch(url, refresh=False):
    """Cache successful public responses only, reuse stale success on transient errors."""
    if urlparse(url).scheme != 'https' or urlparse(url).hostname not in {'skills.marketing','github.com','raw.githubusercontent.com','api.github.com'}:
        return {'ok':False,'url':url,'error':'Unsupported source host or URL scheme'}
    path=CACHE/(digest(url)+'.json'); cached=read_json(path)
    if cached and not refresh: return cached
    if args.offline:
        return cached or {'ok':False,'url':url,'error':'Not present in fixed snapshot cache'}
    error=''
    for attempt in range(3):
        try:
            request=Request(url,headers={'User-Agent':'alijan-marketing-catalog/1.0 (public research; bounded requests)','Accept':'application/vnd.github+json' if 'api.github.com' in url else '*/*'})
            with urlopen(request, timeout=35) as response:
                body=response.read(8_000_000).decode('utf-8')
                result={'ok':True,'url':url,'finalUrl':response.url,'checkedAt':args.date,'body':body}
                write_json(path,result)
                return result
        except HTTPError as e:
            error=f'HTTP {e.code}'
            if e.code not in (429,500,502,503,504): break
            time.sleep(min(4,attempt+1))
        except (URLError,TimeoutError,UnicodeError,OSError) as e:
            error=str(e); time.sleep(attempt+1)
    if cached and error not in ('HTTP 404','HTTP 410'):
        return {**cached,'stale':True,'refreshError':error}
    if error in ('HTTP 404','HTTP 410'):
        result={'ok':False,'url':url,'error':error,'permanent':True,'checkedAt':args.date}
        write_json(path,result)
        return result
    return {'ok':False,'url':url,'error':error}

def ldjson(s):
    graphs=[]
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>',s,re.S):
        try:
            obj=json.loads(raw); graphs.extend(obj.get('@graph',[obj]))
        except json.JSONDecodeError: pass
    return graphs

def discovery():
    response=fetch(INDEX,args.refresh)
    if not response['ok']: raise RuntimeError('Discovery failed: '+response['error'])
    s=response['body']; listings={}; declared=[]
    for graph in ldjson(s):
        entity=graph.get('mainEntity',{})
        if isinstance(entity,dict) and entity.get('@type')=='ItemList':
            declared.append(entity.get('numberOfItems'))
            for item in entity['itemListElement']:
                listings[item['url']]={'url':item['url'],'name':item['name'],'categories':[]}
    for section in re.split(r'<h3[^>]*>',s)[1:]:
        header,_,body=section.partition('</h3>'); label=html.unescape(re.sub(r'<[^>]+>','',header)); label=re.sub(r'\s*\d+\s*$','',label).strip()
        if label not in CATEGORY_MAP: continue
        for path in re.findall(r'href="(/skills/[^"/]+)"',body.split('<h2',1)[0]):
            url='https://skills.marketing'+html.unescape(path)
            if url in listings and label not in listings[url]['categories']: listings[url]['categories'].append(label)
    hrefs={'https://skills.marketing'+html.unescape(x) for x in re.findall(r'href="(/skills/[^"/]+)"',s)}
    # The index is explicitly a complete ItemList, not a first-page search UI.
    pagination=re.findall(r'<a[^>]*(?:rel="next"|href="[^"]*[?&]page=)[^>]*>',s)
    complete=bool(listings) and set(listings)==hrefs and all(n==len(listings) for n in declared) and not pagination and not response.get('stale')
    if not complete: raise RuntimeError(f'Partial index: declared={declared}, JSON-LD={len(listings)}, links={len(hrefs)}, pagination={pagination}; previous snapshot preserved')
    write_json(CACHE/'discovery.json',{'checkedAt':response['checkedAt'],'source':INDEX,'declaredCount':declared,'listings':list(listings.values())})
    return list(listings.values()),response['checkedAt']

def detail(listing):
    response=fetch(listing['url'],args.refresh)
    if not response['ok']: return {**listing,'error':response['error']}
    graphs=ldjson(response['body']); code=next((g for g in graphs if g.get('@type')=='SoftwareSourceCode'),{})
    if not code: return {**listing,'error':'No SoftwareSourceCode metadata in discovered listing'}
    # This extraction is only factual metadata. No mirrored instruction text is stored in the public snapshot.
    return {**listing,'sourceUrl':code.get('discussionUrl'),'repoUrl':code.get('codeRepository'),'description':code.get('description',''),'directoryLicense':code.get('license'), 'stale':response.get('stale',False)}


def main():
    DATA.mkdir(exist_ok=True); CACHE.mkdir(parents=True,exist_ok=True)
    listings,snapshot=discovery(); print(f'Discovery complete: {len(listings)} unique listings',flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        details=[]
        for i,d in enumerate(pool.map(detail,listings)):
            details.append(d)
            if (i+1)%50==0: print(f'Resolved listing metadata {i+1}/{len(listings)}',flush=True)
    write_json(CACHE/'details.json',details)
    print(f'Metadata complete: {sum(bool(d.get("sourceUrl")) for d in details)} source URLs',flush=True)
    if args.details_only: return
    build(details,snapshot)


def github_payload(s):
    for raw in re.findall(r'<script type="application/json"[^>]*>(.*?)</script>',s,re.S):
        try:
            obj=json.loads(raw)
            if 'codeViewRepoRoute' in obj.get('payload',{}): return obj['payload']
        except json.JSONDecodeError: pass
    return {}

def repo_metadata(url):
    response=fetch(url,args.refresh)
    out={'url':url,'available':response['ok'],'stale':response.get('stale',False),'error':response.get('error'),'revision':None,'tree':None,'license':None,'licensePath':None,'licenseText':None,'readme':'','readmePath':None}
    if not response['ok']: return out
    payload=github_payload(response['body']); route=payload.get('codeViewRepoRoute',{})
    out['revision']=route.get('refInfo',{}).get('currentOid')
    out['branch']=payload.get('codeViewLayoutRoute',{}).get('repo',{}).get('defaultBranch','HEAD')
    out['rootFiles']=route.get('tree',{}).get('items',[])
    out['fork']=payload.get('codeViewLayoutRoute',{}).get('repo',{}).get('isFork',False)
    repository=url.removeprefix('https://github.com/').rstrip('/')
    ref=out['revision'] or 'HEAD'
    for item in out['rootFiles']:
        p=item['path']
        if re.fullmatch(r'licen[sc]e(?:\.(?:md|txt|rst))?',p,re.I):
            r=fetch(f'https://raw.githubusercontent.com/{repository}/{ref}/{quote(p)}',args.refresh)
            if r.get('stale'): out['stale']=True
            if not r['ok']: out['licenseError']=r.get('error','License fetch failed')
            if r['ok']:
                identifier=identify_license(r['body'])
                if identifier: out.update(license=identifier,licensePath=p,licenseText=r['body'])
        if re.fullmatch(r'readme(?:\.(?:md|txt|rst))?',p,re.I):
            r=fetch(f'https://raw.githubusercontent.com/{repository}/{ref}/{quote(p)}',args.refresh)
            if r['ok']: out.update(readme=r['body'],readmePath=p)
    return out

def identify_license(text):
    if 'Permission is hereby granted, free of charge' in text and 'THE SOFTWARE IS PROVIDED "AS IS"' in text: return 'MIT'
    if 'Apache License' in text and 'Version 2.0' in text: return 'Apache-2.0'
    if 'Redistribution and use in source and binary forms' in text and 'Neither the name' in text: return 'BSD-3-Clause'
    if 'Redistribution and use in source and binary forms' in text: return 'BSD-2-Clause'
    if 'Creative Commons' in text and ('Attribution 4.0' in text or 'creativecommons.org/licenses/by/4.0' in text): return 'CC-BY-4.0'
    if 'GNU AFFERO GENERAL PUBLIC LICENSE' in text: return 'AGPL-3.0'
    if 'GNU GENERAL PUBLIC LICENSE' in text: return 'GPL'
    return None

def tree_for(repo):
    ref=repo['revision'] or repo.get('branch','HEAD'); name=repo['url'].removeprefix('https://github.com/')
    r=fetch(f'https://api.github.com/repos/{name}/git/trees/{ref}?recursive=1',args.refresh)
    if r['ok']:
        try:
            tree=json.loads(r['body'])
            if not tree.get('truncated') and isinstance(tree.get('tree'),list): return tree
        except json.JSONDecodeError: pass
    return None

def safe_path(value):
    return bool(value) and not value.startswith(('/','\\')) and '\\' not in value and all(x not in ('.','..','') for x in value.split('/'))

def source_parts(url):
    m=re.fullmatch(r'https://github\.com/([^/]+)/([^/]+)/(?:blob|tree)/([^/]+)/(.+)',url or '')
    return (*m.groups()[:3],unquote(m.group(4))) if m else None

def frontmatter(text,key):
    if not text.startswith('---'): return ''
    fm=text.split('---',2)[1]
    m=re.search(r'^'+re.escape(key)+r':\s*(.*?)(?=\n\S|\Z)',fm,re.M|re.S)
    if not m: return ''
    value=m.group(1).strip().strip('"\'')
    if value.startswith(('>','|')): value=value[1:].strip()
    return re.sub(r'\s+',' ',value).strip()

def excluded_reason(d):
    # Every override was reviewed against the listing description and primary files when needed.
    # Ambiguous adjacent workflows stay discoverable; keywords alone never exclude an entry.
    override=read_json(DATA/'relevance-overrides.json',{}).get(d['url'],{})
    return override['reason'] if override.get('action')=='exclude' else None


def editorial_summary(d,title):
    # Factual short description, newly phrased; do not republish a directory's generated prose.
    original=d.get('description','')
    lead=re.split(r'\.(?:\s|$)',original,1)[0].strip()
    task=re.sub(r'^(?:When (?:the )?user wants to|Use (?:this skill )?when (?:the )?user (?:wants to|asks to)|A skill (?:for|to))\s+','',lead,flags=re.I)
    task=re.split(r',?\s+(?:or asks|Also use|It gives|It helps)',task,1)[0].strip(' .')
    if task!=lead and 15<len(task)<210:
        return 'Helps your agent '+task[0].lower()+task[1:]+'.'
    lead=re.sub(r'^(?:This skill |A skill that |This agent )','',lead,flags=re.I)
    lead=re.sub(r'^(?:Guides|Provides guidance for|Guidance for)\s+','Work through ',lead,flags=re.I)
    lead=re.sub(r'^Provides a structured\s+','Follow a ',lead,flags=re.I)
    replacements={'Track ':'Monitor ','Analyze ':'Review ','Generate ':'Produce ','Create ':'Build ','Manage ':'Organize ','Automates ':'Helps automate '}
    for before,after in replacements.items():
        if lead.startswith(before): lead=after+lead[len(before):];break
    if lead.lower().startswith('provides '): lead='Use '+lead[9:]
    if lead.lower().startswith(('install ','reads:','do not ','foundation skill')) or len(lead)<20:
        topic=title.lower()
        special={'newsletter curation':'Select and organize material for a newsletter.','social media carousel':'Plan and produce a sequence of social media carousel slides.','growth strategy':'Develop a plan for acquiring, activating, and retaining customers.','product marketing context global':'Build shared product and audience context for related marketing tasks.'}
        lead=special.get(topic,'Use '+topic+' to work through the documented '+next(iter(d['categories']),'marketing').lower()+' task.')
    if len(lead)>235: lead=lead[:232].rsplit(' ',1)[0]+'…'
    return lead.rstrip(' .')+'.'


def build_record(d,repos,previous):
    override=read_json(DATA/'source-overrides.json',{}).get(d['url'])
    if override: d={**d,'sourceUrl':override['sourceUrl'],'repoUrl':override.get('repoUrl',d.get('repoUrl'))}
    reason=excluded_reason(d)
    if reason: return None,{'url':d['url'],'title':d['name'],'status':'excluded','reason':reason}
    prior=next((r for r in previous.values() if d['url'] in r['listingUrls']),None)
    if d.get('error') and prior:
        return prior,{'url':d['url'],'title':d['name'],'entryId':prior['id'],'status':'included-content' if prior['instructions']['availability']=='included' else 'included-source-only','reason':'Previous valid record retained because discovery listing metadata could not be refreshed.','refreshWarning':d['error']}
    parts=source_parts(d.get('sourceUrl'))
    if not parts:
        return None,{'url':d['url'],'title':d['name'],'status':'unresolved','reason':d.get('error','Original repository file not resolved from listing metadata')}
    owner,name,listed_ref,path=parts
    if not safe_path(path): return None,{'url':d['url'],'title':d['name'],'status':'unresolved','reason':'Unsafe source-relative path rejected'}
    repo_url=f'https://github.com/{owner}/{name}'; repo=repos.get(repo_url,{})
    identity=repo_url+'/'+path; stable_id=prior['id'] if prior else 'skill-'+digest(identity)[:16]
    slug=d['url'].rsplit('/',1)[-1]  # Keep the observed source-qualified listing slug stable.
    old=previous.get(stable_id)
    revision=repo.get('revision'); ref=revision or listed_ref
    source=f'{repo_url}/blob/{ref}/{quote(path)}'; raw=f'https://raw.githubusercontent.com/{owner}/{name}/{ref}/{quote(path)}'
    response=fetch(raw,args.refresh)
    if ((not response['ok'] and not response.get('permanent')) or response.get('stale') or d.get('stale')) and old and old['sourceStatus']=='available':
        old={**old}; return old,{'url':d['url'],'title':d['name'],'entryId':old['id'],'status':'included-content' if old['instructions']['availability']=='included' else 'included-source-only','reason':'Previous valid record retained after a transient refresh failure','refreshWarning':response.get('error') or response.get('refreshError') or 'Directory refresh failure'}
    if old and old['instructions']['availability']=='included' and (repo.get('stale') or repo.get('licenseError') or repo.get('treeError') or (not repo.get('available') and repo.get('error') not in (None,'HTTP 404','HTTP 410'))):
        return old,{'url':d['url'],'title':d['name'],'entryId':old['id'],'status':'included-content','reason':'Previous valid instructions retained because repository or license metadata could not be refreshed.','refreshWarning':repo.get('licenseError') or repo.get('treeError') or repo.get('error') or 'Stale repository metadata'}
    content=response.get('body',''); available=response['ok']
    tree=repo.get('tree'); entries=tree.get('tree',[]) if tree else []
    parent=path.rsplit('/',1)[0] if '/' in path else ''
    files=[x['path'] for x in entries if x.get('type')=='blob' and (x['path'].startswith(parent+'/') if parent else True)] if tree else None
    # Root-level skill files do not imply the whole repository is the package.
    if files is not None and not parent: files=None
    if files is not None:
        tree_blobs={x['path'] for x in entries if x.get('type')=='blob'}
        for linked in re.findall(r'(?<!!)\[[^\]]*\]\(([^\s)]+)',content):
            target=linked.split('#',1)[0].split('?',1)[0]
            if target and not urlparse(target).scheme and not target.startswith('/'):
                resolved=posixpath.normpath(posixpath.join(parent,target))
                if safe_path(resolved) and resolved in tree_blobs and resolved not in files: files.append(resolved)
        files.sort()
    files=files or None
    license_id=repo.get('license'); license_path=repo.get('licensePath'); license_text=repo.get('licenseText')
    nested_license_error=None
    if tree:
        ancestors=parent.split('/') if parent else []
        for depth in range(1,len(ancestors)+1):
            folder='/'.join(ancestors[:depth])
            for x in entries:
                p=x['path']
                if p.rsplit('/',1)[0]==folder and re.fullmatch(r'licen[sc]e(?:\.(?:md|txt|rst))?',p.rsplit('/',1)[-1],re.I):
                    r=fetch(f'https://raw.githubusercontent.com/{owner}/{name}/{ref}/{quote(p)}',args.refresh)
                    if r['ok'] and not r.get('stale'): license_id=identify_license(r['body']);license_path=p;license_text=r['body']
                    else:
                        nested_license_error=r.get('error') or r.get('refreshError') or 'Nested license fetch failed'
                        license_id=None;license_path=p;license_text=None
    declared_license=frontmatter(content,'license')
    # An explicit file-level license differing from the repository is unresolved.
    normalized_declaration={'mit license':'MIT','mit':'MIT','apache 2.0':'Apache-2.0','apache-2.0':'Apache-2.0','bsd-2-clause':'BSD-2-Clause','bsd-3-clause':'BSD-3-Clause'}.get(declared_license.lower(),declared_license)
    license_conflict=bool(declared_license and normalized_declaration!=license_id and not declared_license.lower().startswith('see license'))
    if nested_license_error and old and old['instructions']['availability']=='included':
        return old,{'url':d['url'],'title':d['name'],'entryId':old['id'],'status':'included-content','reason':'Previous valid record retained after nested license refresh failure.','refreshWarning':nested_license_error}
    extra_notices=[]; notice_error=None
    if license_id=='Apache-2.0' and tree:
        folders={''}|{'/'.join(parent.split('/')[:i]) for i in range(1,len(parent.split('/'))+1)}
        for x in entries:
            p=x['path']; folder=p.rsplit('/',1)[0] if '/' in p else ''
            if folder in folders and re.fullmatch(r'NOTICE(?:\.(?:txt|md))?',p.rsplit('/',1)[-1],re.I):
                r=fetch(f'https://raw.githubusercontent.com/{owner}/{name}/{ref}/{quote(p)}',args.refresh)
                if r['ok'] and not r.get('stale'): extra_notices.append((p,r['body']))
                else: notice_error=r.get('error') or r.get('refreshError') or 'Required notice unavailable'
    if notice_error and old and old['instructions']['availability']=='included':
        return old,{'url':d['url'],'title':d['name'],'entryId':old['id'],'status':'included-content','reason':'Previous valid record retained after required notice refresh failure.','refreshWarning':notice_error}
    permitted=available and bool(tree) and path in {x['path'] for x in entries if x.get('type')=='blob'} and not notice_error and license_id in ('MIT','Apache-2.0','BSD-2-Clause','BSD-3-Clause') and not license_conflict
    local_path=None; notice_paths=[]; content_hash=None
    if permitted:
        local_path=f'data/instructions/{stable_id}-{digest(content)[:16]}.md'; target=ROOT/local_path;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(content)
        content_hash=digest(content)
        notice_path=f'data/notices/{digest(repo_url+"/"+(license_path or "LICENSE")+"/"+ref+"/"+(license_text or ""))[:16]}.txt';(ROOT/notice_path).parent.mkdir(parents=True,exist_ok=True);(ROOT/notice_path).write_text(license_text or '')
        notice_paths.append(notice_path)
        for p,notice_text in extra_notices:
            np=f'data/notices/{digest(repo_url+"/"+p+"/"+ref+"/"+notice_text)[:16]}.txt';(ROOT/np).write_text(notice_text);notice_paths.append(np)
    display=(override.get('displayTitle') if override else None) or d['name'].strip()
    if display.lower() in ('usage','overview','instructions','skill') or display.startswith('Claude instructions'):
        display=path.split('/')[-2].replace('-',' ').capitalize() if '/' in path else display
    source_description=frontmatter(content,'description')
    summary=editorial_summary({**d,'description':source_description or d.get('description','')},display)
    if permitted and source_description:
        summary=re.split(r'(?<=\.)\s+(?:Also|Use|It|This)',source_description,1)[0]
        if len(summary)>260: summary=summary[:257].rsplit(' ',1)[0]+'…'
    methods=[];readme=repo.get('readme','');readme_path=repo.get('readmePath')
    # Only exact commands present as stand-alone documented lines, never generated CLI syntax.
    for line in readme.splitlines():
        command=line.strip().removeprefix('$ ').strip()
        if re.fullmatch(r'npx (?:-y )?(?:skills add|skillkit install) '+re.escape(owner+'/'+name)+r'(?:@[^\s]+)?',command):
            methods.append({'label':'Install repository package','command':command,'documentationUrl':f'{repo_url}/blob/{ref}/{readme_path}','verifiedAt':snapshot_date})
            break
    requirements=[]
    if methods: requirements.append('Node.js with npx is needed for the documented installation command.')
    if files and len(files)>1: requirements.append('Keep the supporting files with SKILL.md; copying the instructions alone is not a complete installation.')
    record={'id':stable_id,'slug':slug,'title':display,'originalTitle':d['name'],'summary':summary,'summaryOrigin':'source' if source_description else 'editorial','categories':[CATEGORY_MAP[x] for x in d['categories']] or read_json(DATA/'category-overrides.json',{}).get(d['url'],{}).get('categories',['strategy-gtm']),'originalCategories':d['categories'],'tags':list(dict.fromkeys([path.split('/')[-2] if '/' in path else path,*d['categories']])),'aliases':[d['name']] if display!=d['name'] else [],'author':{'name':'Corey Haines' if owner=='coreyhaines31' else owner,'url':f'https://github.com/{owner}','role':'maintainer' if owner=='coreyhaines31' else 'publisher'},'listingUrls':[d['url']],'sourceUrl':source,'repository':{'url':repo_url,'owner':owner,'name':name,'skillPath':path,'revision':revision,'stars':None,'starsCheckedAt':None},'sourceStatus':('moved' if override else 'available') if available else 'unavailable','instructions':{'availability':'included' if permitted else 'source-only','localPath':local_path,'sourceUrl':source,'contentHash':content_hash},'package':{'kind':('multi-file' if len(files)>1 else 'single-file') if files else 'unknown','files':files,'requirements':requirements},'installMethods':methods,'license':{'identifier':license_id,'url':f'{repo_url}/blob/{ref}/{license_path}' if license_path else None,'status':'identified' if license_id else 'unknown','redistribution':'permitted' if permitted else 'unresolved','noticePaths':notice_paths},'relationships':[],'sourceUpdatedAt':None,'checkedAt':snapshot_date}
    explanation='Original instructions fetched; applicable license and package inventory verified.' if permitted else ('Source unavailable: '+response.get('error','unknown failure') if not available else ('File-level license differs from repository; reuse needs review.' if license_conflict else ('Repository package inventory not verified; original instructions remain upstream.' if not tree else 'Applicable reuse terms unresolved; original instructions remain upstream.')))
    return record,{'url':d['url'],'title':d['name'],'entryId':stable_id,'status':'included-content' if permitted else 'included-source-only','reason':explanation,**({'reviewRequired':True} if record['categories']==['strategy-gtm'] and not d['categories'] else {})}

def build(details,snapshot):
    global snapshot_date
    snapshot_date=snapshot
    overrides=read_json(DATA/'source-overrides.json',{})
    details=[{**d,'sourceUrl':overrides[d['url']]['sourceUrl'],'repoUrl':overrides[d['url']].get('repoUrl',d.get('repoUrl'))} if d['url'] in overrides else d for d in details]
    previous_list=read_json(DATA/'catalog.json',[]);previous={r['id']:r for r in previous_list}
    prior_manifest=read_json(DATA/'import-manifest.json',{})
    prior_complete=prior_manifest.get('resolutionComplete',False)
    same_snapshot=prior_complete and prior_manifest.get('snapshotDate')==snapshot
    baseline=previous if prior_complete and not same_snapshot else {}
    repo_urls=sorted({d['repoUrl'].rstrip('/') for d in details if (d.get('repoUrl') or '').startswith('https://github.com/')})
    print(f'Inspecting {len(repo_urls)} original repositories',flush=True)
    repos={}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for i,r in enumerate(pool.map(repo_metadata,repo_urls)):
            repos[r['url']]=r
            if (i+1)%20==0: print(f'Repository metadata {i+1}/{len(repo_urls)}',flush=True)
    # Public unauthenticated GitHub API has a strict hourly budget. Inspect complete trees for
    # the repositories covering the most listings; remaining packages stay explicitly unknown.
    counts={u:sum(d.get('repoUrl','').rstrip('/')==u for d in details) for u in repo_urls}
    candidates=sorted((r for r in repos.values() if r.get('revision')),key=lambda r:(-counts[r['url']],r['url']))[:48]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for r,tree in zip(candidates,pool.map(tree_for,candidates)):
            r['tree']=tree
            if tree is None: r['treeError']='Complete Git tree unavailable'
    for r in repos.values():
        if r.get('tree'): continue
        key=f'https://api.github.com/repos/{r["url"].removeprefix("https://github.com/")}/git/trees/{r.get("revision") or r.get("branch","HEAD")}?recursive=1'
        cached=read_json(CACHE/(digest(key)+'.json'))
        if cached and cached.get('ok'):
            try:
                tree=json.loads(cached['body'])
                if not tree.get('truncated') and isinstance(tree.get('tree'),list): r['tree']=tree
            except json.JSONDecodeError: pass
    print(f'Complete package trees: {sum(bool(r.get("tree")) for r in repos.values())}/{len(repos)} repositories',flush=True)
    records=[];accounts=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for i,(record,account) in enumerate(pool.map(lambda d:build_record(d,repos,previous),details)):
            if record: records.append(record)
            accounts.append(account)
            if (i+1)%100==0: print(f'Original source checks {i+1}/{len(details)}',flush=True)
    # Only exact original source identities are aliases; same names or content never merge packages.
    canonical={};byid={}
    for record in records:
        key=record['repository']['url']+'/'+record['repository']['skillPath']
        if key in canonical:
            target=canonical[key];target['listingUrls']=sorted(set(target['listingUrls']+record['listingUrls']));target['categories']=list(dict.fromkeys(target['categories']+record['categories']));target['originalCategories']=list(dict.fromkeys(target['originalCategories']+record['originalCategories']));target['aliases']=sorted(set(target['aliases']+[record['originalTitle']]))
            for a in accounts:
                if a['url'] in record['listingUrls']: a.update(status='alias',entryId=target['id'],reason='Same verified repository and skill path as canonical entry.')
        else: canonical[key]=record;byid[record['id']]=record
    records=sorted(canonical.values(),key=lambda r:r['id'])
    categories=[{'id':x[0],'label':x[1]} for x in CATEGORIES]
    counts={status:sum(a['status']==status for a in accounts) for status in ('included-content','included-source-only','alias','excluded','unresolved')}
    manifest={'snapshotDate':snapshot,'discoverySources':[INDEX],'traversalComplete':True,'resolutionComplete':True,'traversalEvidence':{'declaredIndexCount':len(details),'distinctListingUrls':len(details),'jsonLdMatchesRenderedLinks':True,'paginationLinks':0},'discoveredCount':len(details),'includedCount':len(records),'counts':counts,'sourceOnlyCount':counts['included-source-only'],'aliasCount':counts['alias'],'excludedCount':counts['excluded'],'unresolvedCount':counts['unresolved'],'unavailableSourceCount':sum(r['sourceStatus']=='unavailable' for r in records),'sourceResolutions':read_json(DATA/'source-overrides.json',{}),'categoryAssignments':read_json(DATA/'category-overrides.json',{}),'refreshWarnings':[a for a in accounts if a.get('refreshWarning')],'reviewRequired':[{'url':d['url'],'reason':read_json(DATA/'relevance-overrides.json',{}).get(d['url'],{}).get('reason')} for d in details if read_json(DATA/'relevance-overrides.json',{}).get(d['url'],{}).get('action')=='review'],'packageInventory':{'repositories':len(repos),'completeTrees':sum(bool(r.get('tree')) for r in repos.values()),'unknownPackages':sum(r['package']['kind']=='unknown' for r in records)},'changes':{'added':sorted(set(r['id'] for r in records)-set(baseline)),'removed':sorted(set(baseline)-set(r['id'] for r in records)),'updated':sorted(r['id'] for r in records if r['id'] in baseline and r!=baseline[r['id']])},'listings':accounts}
    if same_snapshot and prior_manifest.get('changes'): manifest['changes']=prior_manifest['changes']
    assert sum(counts.values())==len(details)
    write_json(DATA/'catalog.json',records);write_json(DATA/'categories.json',categories);write_json(DATA/'import-manifest.json',manifest)
    search=[{k:r[k] for k in ('id','slug','title','summary','author','categories','tags','aliases')}|{'sourceOnly':r['instructions']['availability']!='included'} for r in records]
    write_json(DATA/'search-index.json',search)
    report=['# Catalog import report','',f'Snapshot: {snapshot}',f'Discovery: {INDEX}','',f'Traversal complete. The public index declares {len(details)} records, its JSON-LD lists {len(details)} distinct URLs, and the rendered index links match. No pagination links were found.','',f'Visible canonical entries: **{len(records)}**.','', '| Listing-level status | Count |','| --- | ---: |']
    report += [f'| {k} | {v} |' for k,v in counts.items()]
    report += ['',f'Accounting total: {sum(counts.values())} / {len(details)}.', '', '## Resolution limits', '', f'{len(manifest["reviewRequired"])} ambiguous marketing-adjacent entries are preserved for review. {manifest["unavailableSourceCount"]} visible records have unavailable original files. {manifest["packageInventory"]["unknownPackages"]} packages lack a complete inspected inventory and remain marked unknown. Complete Git trees were inspected for {manifest["packageInventory"]["completeTrees"]} of {len(repos)} repositories, prioritized by listing coverage within the unauthenticated API budget.','', 'Only MIT, Apache-2.0, and BSD instructions with verified applicable license files and inspected package trees are redistributed. Other entries retain factual metadata, short editorial descriptions, and source links. Collection owners are labelled publishers, not assumed authors. Stars and source update dates are unknown and remain null. Commands are exact stand-alone commands observed in original repository README files; package-wide commands are labelled accordingly.','', 'Deduplication uses the exact original repository and skill path only. Equal titles and matching Markdown never collapse distinct packages. Current-source renames are not inferred without evidence. No downloaded scripts or skill instructions are executed.','', '## Changes since previous snapshot','',f'Added: {len(manifest["changes"]["added"])}. Removed: {len(manifest["changes"]["removed"])}. Updated: {len(manifest["changes"]["updated"])}.','', '## Exceptions and source-only entries','', '| Listing | Status | Reason |','| --- | --- | --- |']
    report += [f'| [{a["title"].replace("|","/")}]({a["url"]}) | {a["status"]} | {a["reason"]} |' for a in accounts if a['status']!='included-content']
    (ROOT/'docs').mkdir(exist_ok=True);(ROOT/'docs/import-report.md').write_text('\n'.join(report)+'\n')
    referenced={r['instructions']['localPath'] for r in records if r['instructions']['localPath']}|{p for r in records for p in r['license']['noticePaths']}
    for folder in ('instructions','notices'):
        for file in (DATA/folder).glob('*'):
            if file.is_file() and str(file.relative_to(ROOT)) not in referenced: file.unlink()
    print(json.dumps({k:manifest[k] for k in ('discoveredCount','includedCount','counts','unavailableSourceCount','packageInventory')},indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh',action='store_true',help='Revalidate cached public responses; transient failures retain previous records')
    parser.add_argument('--offline',action='store_true',help='Rebuild exactly from cached source responses, without network')
    parser.add_argument('--details-only',action='store_true')
    parser.add_argument('--date',default=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
    args=parser.parse_args()
    main()
