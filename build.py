from pathlib import Path
from itertools import groupby
import re,os
os.chdir(Path(__file__).resolve().parent)
def read(f):return (Path('source')/f).read_text().splitlines()
def write(f,rows):Path(f).write_text('\n'.join(rows)+'\n')
def rules(f):
    return [l for l in read(f) if l.startswith(('DOMAIN,','DOMAIN-SUFFIX,','GEOIP,'))]
base=read('base.txt')
assert base[0]=='[Rule]' and base[-1]=='FINAL,✈️Final' and not any(',Apple' in l for l in base)
ai=rules('AppleAI.sgmodule')
siri=[l.split('{{{')[0]+'AI' for l in ai if l.endswith('{{{固定出口}}}')]
apple=[l.split('{{{')[0]+'Apple' for l in ai if l.endswith('{{{Apple出口}}}')]
assert len(siri)+len(apple)==len(ai) and min(len(siri),len(apple))>10
# Loon-only additions survive refreshes of the upstream files.
extra_apple = """DOMAIN-SUFFIX,vertexsmb.com
DOMAIN,upload.appleschoolcontent.com
DOMAIN,icons.axm-usercontent-apple.com
DOMAIN,crl3.digicert.com
DOMAIN,crl4.digicert.com
DOMAIN,ocsp.digicert.com
""".splitlines()
apple.extend(line + ',Apple' for line in extra_apple)
wallet=[l[2:] for l in read('wallet-auto.stoverride') if l.startswith('- DOMAIN')]
ad=rules('AdBlockLite.sgmodule')
cn=rules('ChinaDirect.sgmodule')
assert all(l.endswith(',wallet') for l in wallet) and len(wallet)>=26
assert len(ad)>9000 and all(l.endswith(',REJECT') for l in ad)
assert len(cn)>4000 and all(',DIRECT' in l for l in cn)
# Keep specific routes ahead of broad .cn and mainland IP matches.
chunks=[('Siri-OpenAI',siri),('Wallet',wallet),('Push',base[1:2]),('Apple-custom',apple),('Ads',ad),('CN',cn[:-1]),('Base',base[2:-2]),('CN-IP',cn[-1:]),('Fallback',base[-2:])]
assert base[1]=='DOMAIN-SUFFIX,push.apple.com,Proxies' and cn[-1]=='GEOIP,CN,DIRECT,no-resolve' and base[-2]=='GEOIP,CN,🎯Direct'
seen={};rows=[];report=['source\tignored\tfirst_match']
for section,ls in chunks:
    for l in ls:
        if not l or l.startswith('#'):continue
        fields=l.split(',')
        assert fields[0] in ('DOMAIN','DOMAIN-SUFFIX','DOMAIN-WILDCARD','DOMAIN-KEYWORD','IP-CIDR','IP-CIDR6','GEOIP','FINAL')
        assert len(fields) in (2,3,4) and '://' not in l and '{{' not in l
        key=tuple(fields[:2])+tuple(fields[3:])
        if key in seen:
            report.append('\t'.join([section,l,seen[key]]))
            continue
        seen[key]=l
        rows.append(l)
# Match TikTok CDN hosts before Microsoft's shared edgesuite.net suffix.
tiktok = [line for line in rows if line.endswith(',Tiktok')]
rows = [line for line in rows if not line.endswith(',Tiktok')]
pos = next(i for i, line in enumerate(rows) if line.endswith(',Microsoft'))
module = read('TikTok.srmodule')
entries = [s.strip() for s in module[module.index('[Rule]')+1:] if s.strip() and not s.strip().startswith('#')]
assert len(entries) >= 40 and all(s.endswith(',{{{固定出口}}}') for s in entries)
extra = [s.rsplit(',', 1)[0] for s in entries]
assert 'DOMAIN-SUFFIX,tiktok.com' in extra
assert all(re.fullmatch(r'DOMAIN(?:-SUFFIX)?,[a-z0-9.-]+', line) for line in extra)
rows[pos:pos] = list(dict.fromkeys([line + ',Tiktok' for line in extra] + tiktok))
assert rows[-1]=='FINAL,✈️Final'
write('Loon-Rule.txt',['[Rule]']+rows)
write('duplicates.tsv',report)
write('Add-Group.txt',['wallet = select,ALL_Filter'])
def match(host):
    for l in rows[:-1]:
        t,k,p,*_=l.split(',')
        if (t=='DOMAIN' and host==k) or (t=='DOMAIN-SUFFIX' and (host==k or host.endswith('.'+k))) or (t=='DOMAIN-KEYWORD' and k in host):return p
for host,p in [('guzzoni.apple.com','AI'),('mask-api.icloud.com','AI'),('chatgpt.com','AI'),('www.apple.com','Apple'),('push.apple.com','Proxies'),('krak.app','wallet'),('api.bybit.com','wallet'),('bitkeep.io','wallet'),('www.baidu.com','DIRECT'),('003store.com','REJECT')]:
    assert match(host)==p,(host,match(host))
for host in ('apple-relay.apple.com', 'apple-relay.cloudflare.com', 'apple-relay.fastly-edge.com', 'cp4.cloudflare.com', 'test.smoot.apple.com', 'api.openai.com'):
    assert match(host) == 'AI', host
for rule in extra_apple:
    assert match(rule.split(',')[1]) == 'Apple', rule
for line in extra:
    host = line.split(',')[1]
    assert match(host) == 'Tiktok', host
assert match('example.edgesuite.net') == 'Microsoft'
folder=Path('rules')
folder.mkdir(exist_ok=True)
for f in folder.glob('*.list'):f.unlink()
remote=['[Rule]',rows[-1],'','[Remote Rule]']
check=[]
for i,(p,group) in enumerate(groupby(rows[:-1],key=lambda l:l.split(',')[2]),1):
    # Keep existing subscription URLs even when the match order changes.
    number = {'Tiktok': 26, 'Microsoft': 25}.get(p, i)
    name=f"{number:02d}-"+re.sub('[^A-Za-z0-9]','',p)
    f=folder/(name+'.list')
    items=[]
    for l in group:
        a=l.split(',')
        items.append(','.join(a[:2]+a[3:]))
    write(f,items)
    for x in f.read_text().splitlines():
        a=x.split(',')
        check.append(','.join(a[:2]+[p]+a[2:]))
    remote.append(f'https://raw.githubusercontent.com/qjw951215-collab/Loon-Rules/main/{f},policy={p},tag={name},enabled=true')
assert check==rows[:-1]
write('Remote.txt',remote)
src=read('AdBlockLite.sgmodule')
patterns=[l.split(' - reject')[0] for l in src if l.startswith('^https') and l.endswith(' - reject')]
assert len(patterns)==6
write('Optional-Ads.plugin',['#!name=可选接口去广告','#!desc=需要复写和对应域名的 MitM','[Rewrite]']+['request if ${url} ~= /'+x.replace('/','\\/')+'/ then reject_dict(200)' for x in patterns]+['','[MitM]', 'hostname = '+src[-1].split('%APPEND% ')[1]])
print(len(rows),len(report)-1,len(siri),len(apple),len(wallet),len(ad),len(cn),i)
