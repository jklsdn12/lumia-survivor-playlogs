"""GitHub Actions scheduled mirror; allowlisted public data only. No third-party packages."""
import json, pathlib, re, urllib.request
ROOT=pathlib.Path.cwd()
URL='https://lumia-survivor-playlogs.maranggumi.chatgpt.site/v1/feed?after='
HEROES='hyunwoo bianca blair aiden vanya tia katja haze twins eva magnus'.split()
BASE={'seq','hero','outcome','seconds','kills'}
BUILD={'buildVersion','buildSequence'}
def validate_row(r,last):
    if type(r) is not dict or set(r) not in (BASE,BASE|BUILD):raise ValueError('Unexpected fields')
    if not all(type(r[k]) is int for k in ('seq','seconds','kills')):raise ValueError('Invalid integers')
    if not(last<r['seq']<=10**12 and r['hero'] in HEROES and r['outcome'] in ('win','loss','withdraw') and 0<=r['seconds']<=86400 and 0<=r['kills']<=1000000):raise ValueError('Invalid row')
    if 'buildVersion' in r and not(type(r['buildVersion']) is str and len(r['buildVersion'])<=40
        and re.fullmatch(r'[0-9]{1,5}(?:\.[0-9]{1,6}){1,3}(?:-(?:r|hotfix\.)[1-9][0-9]{0,3})?',r['buildVersion'])
        and type(r['buildSequence']) is int and 1<=r['buildSequence']<=2147483647):raise ValueError('Invalid build')
def main():
    cursor=ROOT/'mirror-cursor.json'
    start=int(json.loads(cursor.read_text())['after']) if cursor.exists() else 0
    last=start
    for _ in range(12):
        req=urllib.request.Request(URL+str(last),headers={'Accept':'application/json','User-Agent':'LumiaSummaryMirror/1'})
        with urllib.request.urlopen(req,timeout=20) as response:
            if response.url!=req.full_url: raise ValueError('Unexpected feed redirect')
            raw=response.read(64001)
        if len(raw)>64000:raise ValueError('Feed too large')
        data=json.loads(raw);rows=data['runs']
        if set(data)!={'schema','version','runs'} or type(data['schema']) is not int or data['schema']!=1 or data['version']!='0.01-alpha' or type(rows)!=list or len(rows)>200:raise ValueError('Schema mismatch')
        if not rows:break
        for r in rows:
            validate_row(r,last)
            last=r['seq']
        dest=ROOT/'summaries'/f"{rows[0]['seq']:012d}-{last:012d}.json"
        dest.parent.mkdir(exist_ok=True)
        with dest.open('x',encoding='utf8') as f:json.dump(data,f,ensure_ascii=False,separators=(',',':'));f.write('\n')
        if len(rows)<200:break
    if last>start:cursor.write_text(json.dumps({'after':last})+'\n',encoding='utf8')
    print(f'{start} -> {last}')
if __name__=='__main__':main()
