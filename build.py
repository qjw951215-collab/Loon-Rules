from pathlib import Path
from itertools import groupby
from fnmatch import fnmatchcase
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
ad_keywords=[line for line in read('AdBlockLite.sgmodule') if line.startswith('DOMAIN-KEYWORD,')]
# Allow only these reviewed, narrow ad families. Accept the old list during
# the upstream rollout; unknown keyword rules still stop publication.
reading_ad = 'DOMAIN-KEYWORD,-reading-ad.qznovelvod.com,REJECT'
sign_ad = 'DOMAIN-KEYWORD,-ad-sign.byteimg.com,REJECT'
if ad_keywords not in ([reading_ad], [reading_ad, sign_ad]):
    raise ValueError('Unexpected or missing ad keyword; review before publishing')
ad.extend(ad_keywords)
# Restrict rotating names to the observed ad labels on shared platforms.
# Use only * and ? so Stash and Mihomo can consume the same list.
drama_patterns = ('v*-reading-ad.dizgslb.com', 'ads3-normal-*.zijieapi.com',
                  'ads5-normal-*.zijieapi.com', 'pangolin-??.snssdk.com')
ad.extend('DOMAIN-WILDCARD,' + pattern + ',REJECT' for pattern in drama_patterns)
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
# Insert reviewed domestic suffixes at the end of 06-DIRECT only.
# Resolve overlaps against the complete routing table, including 11-AI.
def parents(host):
    parts=host.split('.')
    return {'.'.join(parts[i:]) for i in range(len(parts))}

reserved=set()
keywords=set()
ai_checks=set()
for line in rows[:-1]:
    kind,host,policy,*_=line.split(',')
    if kind=='DOMAIN-KEYWORD':
        keywords.add(host)
    if kind not in ('DOMAIN','DOMAIN-SUFFIX'):
        continue
    reserved.add(host)
    if policy not in ('DIRECT','REJECT'):
        reserved.update(x for x in parents(host) if "." in x)
    if policy=='AI':
        ai_checks.add(host)
        if kind=='DOMAIN-SUFFIX':
            ai_checks.add('probe.'+host)
protected=set('apple icloud siri openai chatgpt oaistatic oaiusercontent cloudflare fastly akamai apple-dns aaplimg mzstatic livekit auth0 workos statsig'.split())
supplement=[]
for host in read('ChinaExtra.list'):
    if not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?[.][a-z]{2,12}',host):
        raise ValueError('Invalid domestic hostname: '+host)
    if parents(host)&reserved or any(k in host for k in keywords|protected):
        continue
    supplement.append('DOMAIN-SUFFIX,'+host+',DIRECT')
    reserved.add(host)
start=next(i for i,rule in enumerate(rows) if rule.endswith(',DIRECT'))
end=next(i for i in range(start,len(rows)) if not rows[i].endswith(',DIRECT'))
# Nexitally's official login documentation requires ordinary direct access:
# https://nexitally-1.gitbook.io/nexitally-wen-dang-zhong-xin/nexitally-wen-dang-dao-hang/shadowrocket-xiao-huo-jian
# Use only the two documented web hostnames, not other service/subscription
# domains or a keyword/wildcard. Keep the existing 06-DIRECT segment and URLs.
website_direct = ('DOMAIN,nxonearth.com,DIRECT', 'DOMAIN,www.nxonearth.com,DIRECT')
website_additions = []
for route in website_direct:
    existing = seen.get(tuple(route.split(',')[:2]))
    if existing and existing != route:
        raise ValueError('Review conflicting official website route: ' + existing)
    if not existing:
        website_additions.append(route)
rows[start:start] = website_additions
rows[end+len(website_additions):end+len(website_additions)]=supplement
print('Domestic additions:',len(supplement))
assert rows[-1]=='FINAL,✈️Final'
write('Loon-Rule.txt',['[Rule]']+rows)
write('duplicates.tsv',report)
write('Add-Group.txt',['wallet = select,ALL_Filter'])
def match(host):
    for l in rows[:-1]:
        t,k,p,*_=l.split(',')
        if ((t=='DOMAIN' and host==k)
                or (t=='DOMAIN-SUFFIX' and (host==k or host.endswith('.'+k)))
                or (t=='DOMAIN-KEYWORD' and k in host)
                or (t=='DOMAIN-WILDCARD' and fnmatchcase(host,k))):
            return p
for host in ('nxonearth.com', 'www.nxonearth.com'):
    assert match(host) == 'DIRECT', (host,match(host))
for host in ('notnxonearth.com', 'nxonearth.com.example.org', 'unrelated.nxonearth.com'):
    assert match(host) is None, (host,match(host))
for host,p in [('guzzoni.apple.com','AI'),('mask-api.icloud.com','AI'),('chatgpt.com','AI'),('www.apple.com','Apple'),('push.apple.com','Proxies'),('krak.app','wallet'),('api.bybit.com','wallet'),('bitkeep.io','wallet'),('www.baidu.com','DIRECT'),('003store.com','REJECT')]:
    assert match(host)==p,(host,match(host))
# Exercise the wallet provider before Crypto, domestic and ad rules.
for host in ('bopenapi.bgwapi.io', 'cdn.bitkeep.vip', 'newshare.bwb.global',
             'api.bybit.kz', 'stream.bybit.tr', 'bybit.onelink.me',
             'id.kraken.com', 'm.krak.app', 'support.krak.app', 'www.payward.com', 'test.sub.payward.com'):
    assert match(host) == 'wallet', (host, match(host))
for host in ('other.onelink.me', 'other.cloudfront.net', 'notpayward.com', 'payward.com.example.org',
             'krak.app.example.org', 'notbybit.com'):
    assert match(host) != 'wallet', host
for host in ('apple-relay.apple.com', 'apple-relay.cloudflare.com', 'apple-relay.fastly-edge.com', 'cp4.cloudflare.com', 'test.smoot.apple.com', 'api.openai.com'):
    assert match(host) == 'AI', host
ai_checks.update(('guzzoni.apple.com','api-siri-prod.apple.com','mask-api.icloud.com',
                  'gateway.icloud.com','api.openai.com','chatgpt.com','auth.openai.com',
                  'chat.openai.com','cdn.oaistatic.com','files.oaiusercontent.com',
                  'challenges.cloudflare.com','chatgpt.livekit.cloud'))
for host in sorted(ai_checks):
    if match(host)!='AI':
        raise ValueError('AI route changed: '+host)
print('AI hosts verified:',len(ai_checks))
for rule in extra_apple:
    assert match(rule.split(',')[1]) == 'Apple', rule
for line in extra:
    host = line.split(',')[1]
    assert match(host) == 'Tiktok', host
for host in ('v5-reading-ad.qznovelvod.com','v999-zone-reading-ad.qznovelvod.com',
             'v3-reading-ad.qznovelvod.com.230b2a2545cfa773.queniubg.com'):
    assert match(host)=='REJECT', host
if sign_ad in ad_keywords:
    for host in ('p6-ad-sign.byteimg.com','p99-ad-sign.byteimg.com',
                 'p9-ad-sign.byteimg.com.edge.example.net'):
        assert match(host) == 'REJECT', host
for host in ('v5-reading-video.qznovelvod.com','p3-novel-sign.byteimg.com',
             'p99-novel-sign.byteimg.com','is.snssdk.com',
             'api3-normal-sinfonlinea.fqnovel.com',
             'api5-normal-sinfonlinea.fqnovel.com'):
    assert match(host)!='REJECT', host
# New SDK hosts must be rejected before any broad domestic direct match.
for host in ('open.e.kuaishou.com', 'open.e.kuaishou.cn', 'api.iegadp.qq.com',
             'lf99-ad-union-sdk.pglstatp-toutiao.com', 'v70.adkwai.com',
             'api-access.pangolin-sdk-toutiao3.com', 'test.pgdt.gtimg.cn',
             'test.wmzfylgdsz.com'):
    assert match(host) == 'REJECT', (host, match(host))
for host in ('gecko.snssdk.com', 'www.kuaishou.com', 'foo.notadkwai.com',
             'api3-normal.zijieapi.com', 'v9-reading-video.qznovelvod.com',
             'p6-novel-sign.byteimg.com', 'example.gtimg.cn'):
    assert match(host) != 'REJECT', host
# Include synthetic rotation probes and neighboring legitimate host names.
for host in ('v5-se-sjy-daily-reading-ad.dizgslb.com','v99-other-reading-ad.dizgslb.com',
             'ads3-normal-test.zijieapi.com','ads5-normal-test.zijieapi.com',
             'pangolin-zz.snssdk.com','ads3-normal-hl.zijieapi.com.w.cdngslb.com',
             'gromore.pangolin-sdk-toutiao.com.bytedns1.com','api.e.kuaishou.com'):
    assert match(host) == 'REJECT', (host, match(host))
for host in ('v5-se-sjy-daily-reading-video.dizgslb.com','dizgslb.com',
             'api5-normal-test.zijieapi.com','ads3-normal-test.zijieapi.com.example.net',
             'pangolin-zz.snssdk.com.example.net','is-lq.snssdk.com','security.snssdk.com',
             'image.w.cdngslb.com','static.bytedns1.com','p6-novel-sign.byteimg.com.w.kunluncan.com'):
    assert match(host) != 'REJECT', host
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
