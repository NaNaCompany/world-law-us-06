"""Read the exact previous aggregate release while the current tree is validated separately."""
from pathlib import Path,PurePosixPath
from types import SimpleNamespace
import base64,contextlib,hashlib,io,json,sys,xml.etree.ElementTree as ET
class HistoricalPath:
 def __init__(self,root,relative,manifest,snapshot):self.root=root;self.relative=PurePosixPath(relative);self.manifest=manifest;self.snapshot=snapshot
 def __truediv__(self,part):return HistoricalPath(self.root,self.relative/part,self.manifest,self.snapshot)
 def __fspath__(self):return str(self.root/self.relative.as_posix())
 def __str__(self):return self.__fspath__()
 @property
 def suffix(self):return self.relative.suffix
 @property
 def name(self):return self.relative.name
 def relative_to(self,other):assert isinstance(other,HistoricalPath) and other.relative==PurePosixPath('.');return self.relative
 def is_file(self):return self.relative.as_posix() in self.manifest['files']
 def stat(self):return SimpleNamespace(st_size=self.manifest['files'][self.relative.as_posix()]['bytes'])
 def read_bytes(self):
  name=self.relative.as_posix();assert name in self.manifest['files']
  if name in self.snapshot['filesBase64']:raw=base64.b64decode(self.snapshot['filesBase64'][name],validate=True)
  else:
   alias=self.snapshot['aliases'].get(name,name)
   if isinstance(alias,dict):
    assert alias['kind']=='registry-parts';rows=[]
    for source in alias['catalogs']:rows+=json.loads((self.root/source).read_bytes())['documents']
    value={key:(rows if key=='documents' else alias['header'][key]) for key in alias['keyOrder']};raw=(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode()
   else:raw=(self.root/alias).read_bytes()
  expected=self.manifest['files'][name];assert hashlib.sha256(raw).hexdigest()==expected['sha256'] and len(raw)==expected['bytes'],('Previous aggregate bytes differ',name);return raw
 def read_text(self,encoding='utf-8'):return self.read_bytes().decode(encoding)
 def rglob(self,pattern):
  assert self.relative==PurePosixPath('.') and pattern in ['*.html','*'];return iter(HistoricalPath(self.root,n,self.manifest,self.snapshot) for n in self.manifest['files'] if pattern=='*' or n.endswith('.html'))
def run_previous_public_assertions(root,release):
 def checked(name,digest):
  b=(root/name).read_bytes();assert hashlib.sha256(b).hexdigest()==digest;return json.loads(b)
 manifest=checked(release['previousFullManifestPath'],release['previousFullManifestSha256']);snapshot=checked(release['previousMutableSnapshotPath'],release['previousMutableSnapshotSha256']);script=release['previousValidatorScript'];raw=(root/script).read_bytes();assert hashlib.sha256(raw).hexdigest()==release['previousValidatorSha256'];code=raw.decode('utf-8');old="ROOT=Path(__file__).resolve().parents[1]\n";assert code.count(old)==1;code=code.replace(old,'ROOT=PREVIOUS_IMMUTABLE_VIEW\n',1)
 view=HistoricalPath(root,'.',manifest,snapshot);argv=sys.argv[:];stream=io.StringIO();parse=ET.parse
 def historical_parse(source,parser=None):
  if isinstance(source,HistoricalPath):return ET.ElementTree(ET.fromstring(source.read_bytes(),parser=parser))
  return parse(source,parser=parser)
 try:
  sys.argv=[str(root/script)];ET.parse=historical_parse
  with contextlib.redirect_stdout(stream):exec(compile(code,str(root/script),'exec'),{'__file__':str(root/script),'__name__':'__main__','PREVIOUS_IMMUTABLE_VIEW':view})
 finally:sys.argv=argv;ET.parse=parse
 result=json.loads(stream.getvalue());expected=release['previousValidatedCounts'];assert result['passed'] and result.get('sourceSnapshotRecords',result.get('codeSnapshots'))==expected['sources'] and result['htmlPages']==expected['html'] and result.get('internalLinksChecked',result.get('localLinks'))==expected['links'];return result
