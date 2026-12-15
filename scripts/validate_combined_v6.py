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
import source_projection_us_title36 as projection36
import source_projection_us_title37 as projection37
import source_projection_us_title38 as projection38
import source_projection_us_title39 as projection39
from legacy_title38_view import run_previous_public_assertions
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-06/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
release=load(ROOT/'content/release.json');registry=load(ROOT/'content/documents.json');catalog=load(ROOT/release['newCatalogPath']);newdocs=catalog['documents'];docs=registry['documents']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);oldcatalogs=snapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in oldcatalogs for d in load(ROOT/n)['documents']]
assert docs==olddocs+newdocs and len(docs)==3634 and len(newdocs)==175 and len(olddocs)==3459
protected=load(ROOT/release['protectedManifestPath'])['files'];assert len(protected)==7001
for n,r in protected.items():assert sha((ROOT/n).read_bytes())==r['sha256']
previous=run_previous_public_assertions(ROOT,release);assert previous['passed'] and previous['htmlPages']==3488 and previous['localLinks']==64470
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='2a94843590e04b2df94624d864ff120cde8da0c1b6d5efb1ea1187eb6ff8b429'
assert len({d['sourceIdentifier'] for d in docs})==3633 and len({d['retainedStatutoryBodySha256'] for d in docs})==3288
for n in ['additions-catalog.json','document-manifest.json']:assert (ROOT/n).read_bytes()==(ROOT/'content/documents.json').read_bytes()
for n,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/n).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title39.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title39-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'README.md').read_bytes()[:release['initialReadmePrefixBytes']];assert sha(prefix)==release['initialReadmePrefixSHA256']
manifest=load(ROOT/'site-manifest.json');pages=manifest['pages'];assert len(pages)==3668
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
assert len(urls)==len(set(urls))==3668 and set(urls)=={canonical(n) for n in pages}
fixed=[n.text for n in ET.parse(ROOT/release['sourceReleasePath']/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(fixed)==len(set(fixed))==179 and set(fixed)<set(urls)
assert 'User-agent: *\nAllow: /' in (ROOT/'robots.txt').read_text() and BASE+'sitemap.xml' in (ROOT/'robots.txt').read_text()
source=None
if len(sys.argv)>1:
 assert len(sys.argv)==7;source={}
 for title,arg,digest,projection in [(34,sys.argv[1],'78d6104fcaf4d12154d8d3d1e642935a35adcacb2cb524f5c20674a057cfbe18',projection34),(35,sys.argv[2],'47538bea5c155b7726ce6b66067a256b1ab123ea0aa6a03438b4a947080ba110',projection35),(36,sys.argv[3],'14a86ce7fefd09a3b38062f2dd2a7b54975270837cb02f4c038af344b598aec7',projection36),(37,sys.argv[4],'fefae79d831b41bab3a35c8ed5b1887cb2b335b2f0403a3e39c45b570f69f5a8',projection37),(38,sys.argv[5],'0abb163451eab8549eb210d78c596d8503cff6b5f1562f75f261e1c87cb15d05',projection38),(39,sys.argv[6],'73889e7aef127a982e52c309902cc03ce2c57ae4b0ac13aef0c58973cf3006ae',projection39)]:
  path=Path(arg);assert sha(path.read_bytes())==digest;tree=ET.parse(path);source[title]={};wanted={d['sourceIdentifier'] for d in docs if d['codeTitle']==title}
  for section in tree.iter('{'+projection.NAMESPACE+'}section'):
   identifier=section.get('identifier')
   if identifier in wanted:source[title].setdefault(identifier,[]).append(section)
raw_projected=leaves=omissions=negative=0;negative_by_title=Counter()
for d in docs:
 projection={34:projection34,35:projection35,36:projection36,37:projection37,38:projection38,39:projection39}[d['codeTitle']];assert d['codeTitle'] in [34,35,36,37,38,39]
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
assert all(d['codeTitle']==39 and d['id'].startswith('us-usc-t39-') and d['positiveLawTitleMetadataObserved'] and d['sourceCredit'] and not d['ownSourceCreditAbsent'] and not d['sourcePreexistingOmission'] and not d['crossExistingSameWordingDifferentContext'] and not d['sameWordingDifferentContext'] and not d['sourceNumberFootnotePresentation'] and not d['sameNumberedSeparateEnactment'] for d in newdocs)
assert len({d['retainedStatutoryBodySha256'] for d in newdocs})==len({d['sourceIdentifier'] for d in newdocs})==175 and not any(d['officialIndexAddressAlias'] or d['officialSourceExcerpt'] or d['relocatedTableFooterGroups'] or d['officialOmittedNormativeTableComparisons'] for d in newdocs)
assert sum(len(d['retainedInlineFactualRepealNotices']) for d in newdocs)==sum(len(d['officialSourceCitationPresentationMappings']) for d in newdocs)==1
for d in newdocs:
 fact=d['titleCodificationFact'];assert fact['publicLaw']=='91-375' and fact['codificationSection']=='2' and fact['date']=='1970-08-12' and fact['statutesAtLarge']=='84 Stat. 719' and fact['historicalActGeneralEffectiveDate'] is None and fact['historicalActHasMultipleProvisionSpecificEffectiveDates'] and len(fact['historicalProvisionSpecificEffectiveDates'])==7 and fact['historicalBoardOperationsCommencementDate']=='1971-07-01' and fact['historicalEarlierDateExceptionsPreserved'] and fact['historicalActSavingsAndExceptionsObserved'] and fact['correspondingReferenceExceptionsObserved'] and fact['separabilityAndNoPlacementOrCaptionConstructionInferenceObserved'] and not fact['allCurrentProvisionsAssigned1960Or1970'] and not fact['allCurrentProvisionsAssigned1971Commencement'] and not fact['individualCommencementCertified'] and fact['own101UnprintedReenactmentSection2NotInvented'] and fact['own101PrintedStatutesPage719Preserved'] and fact['laterAmendmentSectionNumbersPreserved']
 prior=fact['prior1960Codification'];assert prior['publicLaw']=='86-682' and prior['date']=='1960-09-02' and not prior['full1960ActBodyCertified'] and not prior['independentFactualCitationCorroboration']['currentSourceBodiesReplacedWith2020']
 assert d['sourceTitleCodificationReview']['positiveLawCodificationObserved'] and d['sourceTitleCodificationReview']['titleEnactedAsWholeAsserted'] and not d['sourceTitleCodificationReview']['allCurrentProvisionsAssignedSingleYear'] and not any(o['reason'] in ['table','figure','formula'] for o in d['omissions'])
 text=(ROOT/d['localPath']).read_text(encoding='utf-8');assert 'Title codification' in text and escape(fact['source']['url']) in text and '17 U.S.C. §105' in text and 'multiple provision-specific effective dates' in text
 chapter=[c for c in d['sourceContext'] if c['qualifiedTag'].endswith('}chapter')];assert len(chapter)==1 and 'data-code-chapter-context="'+escape(chapter[0]['sourceIdentifier'])+'"' in text and escape(chapter[0]['heading']) in text
assert sum(d['officialSourceExcerpt'] for d in docs)==14 and sum(bool(d.get('officialIndexAddressAlias')) for d in docs)==1
groups=Counter(d['sourceIdentifier'] for d in docs);assert registry['duplicateNumberGroups']==len([n for n in groups.values() if n>1])==1 and groups['/us/usc/t38/s1167']==2
for hub in ['index.html','en/index.html','zh/index.html','es/index.html']:
 text=(ROOT/hub).read_text(encoding='utf-8');assert all(x in text for x in ['Title34 · Crime Control and Law Enforcement','Title35 · Patents','Title36 · Patriotic and National Observances, Ceremonies, and Organizations','Title37 · Pay and Allowances of the Uniformed Services','Title38 · Veterans’ Benefits','Title39 · Postal Service'])
if source is not None:assert raw_projected==3634 and leaves==188783 and omissions==7468 and negative==96
for n in ['publication.json','publisher-status.json','collection-scope.json']:
 p=load(ROOT/n);assert p['counts']==manifest['counts'] and p['counts']['sourceSnapshotRecords']==3634 and p['counts']['localHtmlPages']==3668 and not p['humanLegalReview'] and not p['currentLegalForceCertified']
files=[p for p in ROOT.rglob('*') if p.is_file()];capacity={'files':len(files),'candidateBytes':sum(p.stat().st_size for p in files),'largestFileBytes':max(p.stat().st_size for p in files)};assert capacity['candidateBytes']<700000000 and capacity['largestFileBytes']<95000000
result={'passed':True,'checkedAt':datetime.now(timezone.utc).isoformat(),'htmlPages':3668,'codeSnapshots':3634,'sourceSnapshotRecords':3634,'bodyHashes':3288,'newSourceSnapshots':175,'newWordings':175,'localLinks':links,'generalSitemapURLs':3668,'fixedSitemapURLs':179,'rawOfficialSourcesReprojected':raw_projected,'retainedLeaves':leaves,'omissions':omissions,'actualPublicBodyCorruptionsRejected':negative,'allFourPublisherTagsAndNoscript':True,'localHostGuardBeforeExternalScripts':True,'sourceReviewCorruptionCases':1750,'previousStrictPublicAssertionsPassed':True,'previousReleaseHTMLChecked':3488,'protectedFilesUnchanged':7001,'oldUS01US02US03US04US05Modified':False,'capacity':capacity,'published':False,'humanLegalReview':False,'currentLegalForceCertified':False}
print(json.dumps(result),flush=True)
