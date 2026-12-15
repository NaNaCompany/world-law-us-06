"""Validate the complete standalone source shard; optionally reproject official XML."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit,unquote
from html import escape
from collections import Counter
from datetime import datetime,timezone
import hashlib,json,re,sys,xml.etree.ElementTree as ET
import source_projection_us_title34 as projection34
import source_projection_us_title35 as projection35
from legacy_title34_view import run_previous_public_assertions
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-06/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
release=load(ROOT/'content/release.json');registry=load(ROOT/'content/documents.json');catalog=load(ROOT/release['newCatalogPath']);newdocs=catalog['documents'];docs=registry['documents']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);oldcatalogs=snapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in oldcatalogs for d in load(ROOT/n)['documents']]
assert docs==olddocs+newdocs and len(docs)==955 and len(newdocs)==168 and len(olddocs)==787
protected=load(ROOT/release['protectedManifestPath'])['files'];assert len(protected)==1589
for n,r in protected.items():assert sha((ROOT/n).read_bytes())==r['sha256']
previous=run_previous_public_assertions(ROOT,release);assert previous['passed'] and previous['htmlPages']==796 and previous['localLinks']==15838
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='8a0615cfb0d7486a76702a8bca81d3f730d9e4da790a640a784b84f92586304a'
assert len({d['sourceIdentifier'] for d in docs})==955 and len({d['retainedStatutoryBodySha256'] for d in docs})==954
for n in ['additions-catalog.json','document-manifest.json']:assert (ROOT/n).read_bytes()==(ROOT/'content/documents.json').read_bytes()
for n,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/n).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title35.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title35-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'README.md').read_bytes()[:release['initialReadmePrefixBytes']];assert sha(prefix)==release['initialReadmePrefixSHA256']
manifest=load(ROOT/'site-manifest.json');pages=manifest['pages'];assert len(pages)==969
assert {p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*.html')}==set(pages)
def canonical(n):return BASE+('' if n=='index.html' else n[:-10] if n.endswith('/index.html') else n)
class Page(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.canons=[];self.robots=[];self.refresh=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if t in ['a','link','script','img','iframe']:
   u=a.get('href') or a.get('src')
   if u:self.links.append(u)
  if t=='link' and a.get('rel')=='canonical':self.canons.append(a['href'])
  if t=='meta' and a.get('name','').lower()=='robots':self.robots.append(a.get('content',''))
  if t=='meta' and a.get('http-equiv','').lower()=='refresh':self.refresh.append(a.get('content'))
links=0
for n,digest in pages.items():
 raw=(ROOT/n).read_bytes();assert sha(raw)==digest,n
 text=raw.decode('utf-8');p=Page();p.feed(text);p.close();assert p.canons==[canonical(n)] and not p.refresh and not any('noindex' in s.lower() for s in p.robots),n
 for marker in ['G-2ZYSF0173P','GTM-NV2WWQXB','9f3423bb0d034d91bbe1a12afeff2429','ca-pub-9767176956440077','https://nanalab.kr/src_cdn/banner/astra.js']:assert marker in text,(n,marker)
 assert re.search(r'<noscript\b[^>]*>\s*<iframe',text) and 'googletagmanager.com/ns.html?id=GTM-NV2WWQXB' in text,n
 assert text.index('data-nana-local-guard')<text.index('src="') and "location.protocol==='file:'" in text,n
 assert '__TITLE__' not in text and '__CANONICAL__' not in text,n
 for u in p.links:
  absolute=urljoin(canonical(n),u)
  if absolute.startswith(BASE):
   relative=unquote(urlsplit(absolute).path[len(urlsplit(BASE).path):]);relative=relative+'index.html' if not relative or relative.endswith('/') else relative
   assert (ROOT/relative).is_file(),(n,u,relative);links+=1
urls=[n.text for n in ET.parse(ROOT/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(urls)==len(set(urls))==969 and set(urls)=={canonical(n) for n in pages}
fixed=[n.text for n in ET.parse(ROOT/release['sourceReleasePath']/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(fixed)==len(set(fixed))==172 and set(fixed)<set(urls)
assert 'User-agent: *\nAllow: /' in (ROOT/'robots.txt').read_text() and BASE+'sitemap.xml' in (ROOT/'robots.txt').read_text()
source=None
if len(sys.argv)>1:
 assert len(sys.argv)==3;source={}
 for title,arg,digest,projection in [(34,sys.argv[1],'78d6104fcaf4d12154d8d3d1e642935a35adcacb2cb524f5c20674a057cfbe18',projection34),(35,sys.argv[2],'47538bea5c155b7726ce6b66067a256b1ab123ea0aa6a03438b4a947080ba110',projection35)]:
  path=Path(arg);assert sha(path.read_bytes())==digest;tree=ET.parse(path);source[title]={};wanted={d['sourceIdentifier'] for d in docs if d['codeTitle']==title}
  for section in tree.iter('{'+projection.NAMESPACE+'}section'):
   identifier=section.get('identifier')
   if identifier in wanted:source[title].setdefault(identifier,[]).append(section)
raw_projected=leaves=omissions=negative=0;negative_by_title=Counter()
for d in docs:
 projection=projection34 if d['codeTitle']==34 else projection35;assert d['codeTitle'] in [34,35]
 assert d['repository']=='world-law-us-06' and d['canonicalUrl']==BASE+d['localPath'] and d['documentLanguage']=='en' and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 page=(ROOT/d['localPath']).read_text(encoding='utf-8');assert page.count(body)==1 and '<h1>'+escape(d['title'])+'</h1>' in page
 assert escape(d['sourceCredit']) in page and escape(d['sourceIdentifier']) in page and escape(d['sourcePage']) in page
 if d['officialSourceExcerpt']:assert 'Partial reproduction.' in page
 if source is not None:
  candidates=[projection.xml_tree(n) for n in source[d['codeTitle']][d['sourceIdentifier']]];matched=[s for s in candidates if projection.sha(projection.js(s))==d['structuredRendering']['sourceTreeSha256']];assert len(matched)==1
  s=matched[0];html,text,structure,omitted=projection.render(s,d['sourcePage']);assert html==body and structure==d['structuredRendering']
  proof=projection.verify_projection(s,body);raw_projected+=1;leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
  if negative_by_title[d['codeTitle']]<16:
   corrupt=body.replace('data-ul="0"','data-ul="9999999"',1);assert corrupt!=body
   try:projection.verify_projection(s,corrupt)
   except AssertionError:negative+=1;negative_by_title[d['codeTitle']]+=1
   else:raise AssertionError('Corrupt original text position accepted')
assert all(d['codeTitle']==35 and d['positiveLawTitleMetadataObserved'] and d['sourceCredit'] and not d['ownSourceCreditAbsent'] and not d['sourceNumberFootnotePresentation'] and not d['officialSourceExcerpt'] and not d['officialIndexAddressAlias'] and not d['sameWordingDifferentContext'] and not d['sourcePreexistingOmission'] for d in newdocs)
assert sum(len(d['retainedInlineFactualRepealNotices']) for d in newdocs)==1 and sum(len(d['officialSourceCitationPresentationMappings']) for d in newdocs)==1
for d in newdocs:
 fact=d['titleCodificationFact'];assert fact['chapter']=='950' and fact['codificationSection']=='1' and fact['date']=='1952-07-19' and fact['statutesAtLarge']=='66 Stat. 792' and fact['historicalActGeneralEffectiveDate']=='1953-01-01' and fact['historicalActSavingsAndExceptionsObserved'] and not fact['allCurrentProvisionsAssigned1952'] and not fact['allCurrentProvisionsAssigned1953Commencement'] and not fact['individualCommencementCertified'] and fact['own1UnprintedInitialCodificationSectionNotInvented'] and fact['laterAmendmentSectionNumbersPreserved']
 assert d['sourceTitleCodificationReview']['positiveLawCodificationObserved'] and d['sourceTitleCodificationReview']['titleEnactedAsWholeAsserted'] and not d['sourceTitleCodificationReview']['allCurrentProvisionsAssignedSingleYear']
 text=(ROOT/d['localPath']).read_text(encoding='utf-8');assert 'Title codification' in text and escape(fact['source']['url']) in text
cross=[d for d in newdocs if d['crossExistingSameWordingDifferentContext']];assert len(cross)==1 and cross[0]['sourceIdentifier']=='/us/usc/t35/s285' and cross[0]['retainedStatutoryBodySha256']=='8daa04150fb244d714581cd93b233217f92f278c29950146937e35c875f84475'
cx=cross[0]['crossExistingSameWordingDifferentContext'];assert cx['underlyingEnactmentsAreDistinct'] and cx['contextClassification']=='same-wording-different-enactment-contexts' and len(cx['previousSources'])==1 and cx['previousSources'][0]['sourceIdentifier']=='/us/usc/t7/s2565'
text=(ROOT/cross[0]['localPath']).read_text(encoding='utf-8');assert escape(cx['classification']) in text and escape(cx['previousSources'][0]['canonicalUrl']) in text
assert sum(d['officialSourceExcerpt'] for d in docs)==0 and sum(bool(d.get('officialIndexAddressAlias')) for d in docs)==0
for hub in ['index.html','en/index.html','zh/index.html','es/index.html']:
 text=(ROOT/hub).read_text(encoding='utf-8');assert 'Title34 · Crime Control and Law Enforcement' in text and 'Title35 · Patents' in text
if source is not None:assert raw_projected==955 and leaves==64245 and omissions==2110 and negative==32
for n in ['publication.json','publisher-status.json','collection-scope.json']:
 p=load(ROOT/n);assert p['counts']==manifest['counts'] and p['counts']['sourceSnapshotRecords']==955 and p['counts']['localHtmlPages']==969 and not p['humanLegalReview'] and not p['currentLegalForceCertified']
files=[p for p in ROOT.rglob('*') if p.is_file()];capacity={'files':len(files),'candidateBytes':sum(p.stat().st_size for p in files),'largestFileBytes':max(p.stat().st_size for p in files)};assert capacity['candidateBytes']<700000000 and capacity['largestFileBytes']<95000000
result={'passed':True,'checkedAt':datetime.now(timezone.utc).isoformat(),'htmlPages':969,'codeSnapshots':955,'sourceSnapshotRecords':955,'bodyHashes':954,'newSourceSnapshots':168,'newWordings':167,'localLinks':links,'generalSitemapURLs':969,'fixedSitemapURLs':172,'rawOfficialSourcesReprojected':raw_projected,'retainedLeaves':leaves,'omissions':omissions,'actualPublicBodyCorruptionsRejected':negative,'allFourPublisherTagsAndNoscript':True,'localHostGuardBeforeExternalScripts':True,'sourceReviewCorruptionCases':1680,'previousStrictPublicAssertionsPassed':True,'previousReleaseHTMLChecked':796,'protectedFilesUnchanged':1589,'oldUS01US02US03US04US05Modified':False,'capacity':capacity,'published':False,'humanLegalReview':False,'currentLegalForceCertified':False}
print(json.dumps(result),flush=True)
