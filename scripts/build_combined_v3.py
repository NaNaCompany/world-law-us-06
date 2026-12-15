"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-06/'
RELEASE='source-releases/us-title36-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);parts=snapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in parts for d in load(ROOT/n)['documents']]
assert len(docs)==1172 and len(olddocs)==955 and registry['documents']==olddocs+docs and registry['totalDocuments']==2127 and registry['distinctRetainedBodyHashes']==1781
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='dcb50947a64a630e98727ebf82d013e3a911de5451943b2563862949dc0e78e5'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title36.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title36-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
protected=load(ROOT/release['protectedManifestPath'])['files'];assert len(protected)==1942
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256']
oldmanifest=json.loads(base64.b64decode(snapshot['filesBase64']['site-manifest.json']))
pages={n:(ROOT/n).read_text(encoding='utf-8') for n in oldmanifest['pages'] if n not in ['index.html','en/index.html','zh/index.html','es/index.html']}
for j,d in enumerate(docs):
 assert d['codeTitle']==36 and d['repository']=='world-law-us-06' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 36 source release</a>'
 if j:nav+='<a rel="prev" href="'+docs[j-1]['canonicalUrl']+'">Previous section</a>'
 if j+1<len(docs):nav+='<a rel="next" href="'+docs[j+1]['canonicalUrl']+'">Next section</a>'
 nav+='</nav>'
 facts={'Official source':d['sourcePage'],'Source edition':d['sourceReleaseIdentifier'],'Release current-through label':d['releasePointPublicLaw']+' ('+d['releasePointDate']+')','Source publisher':d['sourcePublisher'],'Original legislative citation':d['sourceCredit'],'XML created (metadata, not commencement)':d['sourceXMLCreatedMetadata'],'XML retrieved':d['retrievedAt'],'Official XML SHA-256':d['sourceSha256'],'Retained code body SHA-256':d['retainedStatutoryBodySha256']}
 metadata='<details class="source-facts"><summary>Source and edition</summary><dl>'+''.join('<dt>'+escape(k)+'</dt><dd>'+('<a href="'+escape(v)+'">'+escape(v)+'</a>' if k=='Official source' else escape(v))+'</dd>' for k,v in facts.items())+'</dl></details>'
 context='<p class="scope">'+escape(d['ownSectionEnactmentScope'])+'</p><details class="source-facts"><summary>Statutory context</summary><ul>'+''.join('<li>'+escape(str(c['heading'] or c['sourceIdentifier']))+'</li>' for c in d['sourceContext'])+'</ul></details>'
 fact=d['titleCodificationFact'];assert fact['publicLaw']=='105-225' and fact['codificationSection']=='1' and fact['date']=='1998-08-12' and not fact['allCurrentProvisionsAssigned1998']
 context+='<details class="source-facts"><summary>Title codification</summary><p>PublicLaw105-225section1,August12,1998,112Stat1253codified earlier law. Section5restatement,supersession,continuing-effect and savings conditions do not establish every present provision’s enactment or commencement. Own101source credit prints112Stat1254and no codification section;neither is replaced or invented. <a href="'+escape(fact['source']['url'])+'">Official enacting and construction clauses</a>.</p></details>'
 chapter=[c for c in d['sourceContext'] if c['qualifiedTag'].endswith('}chapter')];assert len(chapter)==1
 context='<p class="scope" data-code-chapter-context="'+escape(chapter[0]['sourceIdentifier'])+'">'+escape(chapter[0]['heading'])+'</p>'+context
 if d['officialSourceExcerpt']:context+='<p class="scope"><strong>Partial reproduction.</strong> '+escape(d['sourceExcerptReason'])+' <a href="'+escape(d['sourcePage'])+'">Official source</a> · <a href="'+escape(d['sourceData'])+'">Official source XML</a>.</p>'
 if d['retainedInlineFactualRepealNotices']:context+='<details class="source-facts"><summary>Source annotations</summary><p>Original repeal labels are retained as factual source annotations. Operative clauses, siblings and tails remain preserved; an entire mixed container is not classified as a repeal notice.</p></details>'
 if d.get('retainedInlineFactualActIdentifierReferences'):context+='<details class="source-facts"><summary>Source identifier presentation</summary><p>The bracketed Act identifier retains its original XML dash. This identifier is not a repeal notice. A separately recorded official HTML presentation comparison does not change the original paragraph, source characters or operative text.</p></details>'
 if d.get('retainedInlineFactualAppendixRepealNotices'):context+='<details class="source-facts"><summary>Appendix notice</summary><p>The original bold Appendix A repeal notice and its dash are retained. Its separately bounded citation comparison does not reclassify the surrounding operative civil-liability definition or change source hierarchy, siblings or tails.</p></details>'
 if d.get('officialIndexAddressAlias'):context+='<p class="scope">The official source URL uses an ASCII hyphen; this page preserves the original en dash in the source identifier and section number. This is an address alias only.</p>'
 if d.get('sourceNumberFootnotePresentation'):context+='<p class="scope">The source number includes footnote marker 1. It is a separate note marker, not part of the Code section number. The editorial note is omitted at its original source position.</p>'
 previous=d.get('crossExistingSameWordingDifferentContext')
 if previous:
  label='The same legislative text is classified in more than one code title; this is not a separate enactment.' if previous['contextClassification']=='same-enactment-different-code-classification' else 'The same wording appears in other statutory contexts.'
  context+='<p class="scope">'+escape(previous['classification'])+' '+label+' '+', '.join('<a href="'+escape(r['canonicalUrl'])+'">'+escape(r['sourceIdentifier'])+'</a>' for r in previous['previousSources'])+'. Original identities, citations and context are retained; no extra unique wording is claimed.</p>'
 if d.get('sameWordingDifferentContext'):context+='<p class="scope">'+escape(d['sameWordingDifferentContext']['classification'])+' The same words occur in separately identified statutory contexts: '+', '.join('<a href="'+BASE+'world-laws/'+escape(peer)+'.html">'+escape(peer)+'</a>' for peer in d['sameWordingDifferentContext']['peerIDs'])+'. Original citations and context are preserved.</p>'
 article='<article lang="en" data-source-identifier="'+escape(d['sourceIdentifier'])+'"><h1>'+escape(d['title'])+'</h1><p class="edition">'+escape(d['versionLabel'])+'</p>'+metadata+context+body+'</article>'
 footer='<footer>Source: <a href="'+escape(d['sourcePage'])+'">Office of the Law Revision Counsel, U.S. House of Representatives</a>. Federal statutory government text: <a href="'+escape(d['rightsUrl'])+'">17 U.S.C. §105</a>. Original English; processed text-only reproduction. Notes and media are omitted at marked positions; factual citations are retained separately. No missing wording is reconstructed. No government endorsement. <a href="'+BASE+RELEASE+'license/">Source and reuse</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a>.</footer>'
 pages[d['localPath']]=page(d['title'],d['canonicalUrl'],'en',nav+article+footer)




languages={'ko':('','미국 법령'),'en':('en/','United States legal texts'),'zh':('zh/','美国法律资料'),'es':('es/','Textos jurídicos de Estados Unidos')}
scopes={'ko': 'Title36 영어 원문 조문·판본 1,172건, 본문 문구 827종. 동일 문구 66개 묶음은 단체·Code 장별 범위와 원래 인용을 보존합니다. 서로 다른 법률 수로 세지 않습니다. 1998년 편 제정·재편찬과 개별 조문 시행일을 구별합니다. 주석·그림·표·수식은 생략 표시하며 본문을 임의 복원하지 않습니다. 전수 수록·현재 효력·사람의 법률 검수 보증 없음.', 'en': '1,172original English Title36Code snapshots,827body wordings.66same-prose groups preserve distinct Codechapter/organisation referents,provided legislative credits and reciprocal links;not wholeActcounts or extra unique wording. The1998title codification,restatement,supersession and savings do not date every present provision. Notes and media are omitted at marked source positions;no absent wording is reconstructed. No completeness,currentforce or human legal-review certification.', 'zh': '第36编英语原文1,172份、正文文字827种。66组相同文字保留不同Code章、组织指代、原有立法引文及互链，不作为不同法律数量或额外独特文字。1998年整编、重述、替代及保留条件不确定所有现行条文的施行日。注释及图片、表格、公式在原位标记省略，不补造缺失文字。不保证完整收录、现行效力或人工法律审查。', 'es': '1.172textos originales en inglés delTítulo36,827formulaciones.66grupos idénticos conservan capítulos,organizaciones,citas y enlaces recíprocos;no son recuentos de leyes ni texto único adicional. La codificación,refundición,sustitución y reservas de1998no fechan cada disposición actual. Notas y material gráfico omitidos en su posición;sin reconstruir texto ausente. Sin garantía de cobertura,vigencia o revisión jurídica humana.'}
generalScopes={'ko': 'Title34·35·36 영어 원문 조문·판본 2,127건, 본문 문구 1,781종. 원문·판본·입법 인용·개별 시행일·단체별 법률 범위 보존. 메뉴 언어는 법문 번역이 아닙니다.', 'en': '2,127original English Code snapshots,1,781body wordings from Titles34,35and36. Preserve originals,editions,legislative citations,individual commencement and chapter/organisation contexts. Interface language does not translate legal bodies.', 'zh': '第34、35、36编英语原文2,127份、正文文字1,781种。保留原文、版本、立法引文、各条施行日及章/组织语境。界面语言不等于法条翻译。', 'es': '2.127textos originales en inglés,1.781formulaciones de losTítulos34,35y36. Se preservan originales,ediciones,citas,vigencia individual y contextos de capítulos/organizaciones. El idioma de interfaz no traduce los textos.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
oldDirectories=release['previousPublication']['immutableReleaseDirectories'];assert len(oldDirectories)==2
packages=[('source-releases/us-title34-pl119-154-20261215/','Title34 · Crime Control and Law Enforcement',787),('source-releases/us-title35-pl119-154-20261215/','Title35 · Patents',168),(RELEASE,'Title36 · Patriotic and National Observances, Ceremonies, and Organizations',1172)]
for lang,(path,label) in languages.items():
 general='<h1>'+escape(label)+'</h1><p class="scope">'+generalScopes[lang]+'</p><ol>'
 for rel,title,count in packages:general+='<li><div class="document"><a class="document-link" href="'+BASE+rel+path+'">'+escape(title)+'</a><p class="edition">'+str(count)+' original English snapshots · Online@119-154</p><a href="'+BASE+rel+'sitemap.xml">Release sitemap</a></div></li>'
 general+='</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us-05/">Titles26–33</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+RELEASE+'license/">Title36 source and reuse</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title36 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title36-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Original English bodies. XMLcreated2026-04-17T11:16:45;release current-through label2026-12-02. Neither certifies individual commencement. Editorial notes,including their tables,are omitted at marked source positions. No normative figures,tables or formulas are omitted in this package.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol></section>'
 pages[RELEASE+path+'index.html']=page(title,BASE+RELEASE+path,lang,archive)
licenseBody='<article><h1>Title36 source and reuse</h1><p>'+escape(release['sourceReuseScope'])+'</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17U.S.C.§105</a> · <a href="https://www.govinfo.gov/about/policies">Government publication policies</a>. Government hosting and transferred copyright do not license underlying private works.</p><p><a href="https://uscode.house.gov/us/usc/119-154/t36/frontmatter/">Official enactment and construction</a> · <a href="'+BASE+RELEASE+'">Fixed source directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S.Code Title36',BASE+RELEASE+'license/','en',licenseBody)
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(u)+'</loc></url>\n' for u in urls)+'</urlset>\n').encode()
urls=[canonical(n) for n in pages];assert len(urls)==len(set(urls))==2146;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+p for p,_ in languages.values()];assert len(set(fixed))==1176;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections':2127,'distinctSourceIdentifiers':2127,'sourceSnapshotRecords':2127,'sourceTitlePackages':3,'codeTitlePackages':3,'appendixPackages':0,'compiledActSections':0,'federalCourtRules':0,'localNormativeBodyDocuments':2127,'sourceExcerptDocuments':0,'tableExcerptDocuments':0,'figureExcerptDocuments':0,'localLawDocuments':2127,'localHtmlPages':2146,'sitemapUrls':2146,'immutableReleaseSitemapURLs':2139,'noteContainedSectionsNotCounted':172,'emptyStatusOnlySourceBlocksNotCounted':17,'ruleReferencePlaceholdersNotCounted':0,'externalScheduleReferencesNotCounted':0}
publication={**release['previousPublication'],'counts':counts,'asOf':release['asOf'],'immutableReleaseDirectories':oldDirectories+[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':1172,'codeSectionSnapshots':1172,'compiledActSections':0,'federalCourtRules':0,'sitemapURLs':1176}],'sourceFamily':registry['sourceFamily'],'sourceFamilies':registry['sourceFamilies'],'sourceScope':'2,127original English Code snapshots/1,781body wordings from Titles34,35and36. Preserve words,qualified hierarchy,source dates,credits,history,omission boundaries and distinct chapter/organisation referents. Positive-law codification and restatement do not date every current provision or prove distinct underlying Acts. Editorial notes/media omitted at marked positions;no missing wording reconstructed. No completeness,currentforce,humanreview,indexing orad-delivery certification.','newReleaseScope':release['sourceReuseScope'],'humanLegalReview':False,'currentLegalForceCertified':False}
for n in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/n,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-06','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256'],'Protected original changed:'+n
sizes=[f.stat().st_size for f in ROOT.rglob('*') if f.is_file()];assert len(pages)==2146 and sum(sizes)<700000000 and max(sizes)<95000000
print(json.dumps({'builtHTML':2146,'sourceSnapshots':2127,'newSourceSnapshots':1172,'newFixedSitemapURLs':1176,'protectedFilesUnchanged':1942,'candidateBytesBeforeNewValidator':sum(sizes),'largestFileBytes':max(sizes),'capacityApprovedForPublication':False,'machineTranslatedBodies':0}),flush=True)
