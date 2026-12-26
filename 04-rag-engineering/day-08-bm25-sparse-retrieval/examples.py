"""Sparse retrieval, positioned inverted index, TF-IDF, BM25, dense comparison.
Synthetic records and static trusted scope; not production search/auth.
"""
from collections import Counter,defaultdict
from dataclasses import dataclass
import math,re,json
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

def analyze(text):
    """Simple Unicode word tokens + lowercase; punctuation/hyphens split.
    Exact artifact IDs kept separately as structured keyword fields.
    """
    return re.findall(r"(?u)\w+",text.casefold())

@dataclass(frozen=True)
class Doc:
    id:str
    title:str
    body:str
    artifact:str=""
    tenant:str="A"
    role:str="engineering"
    revision:str="r1"
    @property
    def text(self):return self.title+" "+self.body

@dataclass(frozen=True)
class Scope:
    tenant:str="A"
    roles:tuple=("engineering",)
    revision:str="r1"

def idf_bm25(N,df):
    if not 0<=df<=N or N<=0:raise ValueError("need 0<=df<=N and N>0")
    return math.log1p((N-df+.5)/(df+.5))

def tf_factor(f,dl,avgdl,k1=1.2,b=.75):
    if not all(math.isfinite(x) for x in (f,dl,avgdl,k1,b)) or f<0 or dl<0 or avgdl<=0 or k1<0 or not 0<=b<=1:
        raise ValueError("bad BM25 parameters")
    return 0. if f==0 else f*(k1+1)/(f+k1*(1-b+b*dl/avgdl))

class InvertedIndex:
    def __init__(self,docs):
        self.docs={};self.length={};self.postings=defaultdict(dict)
        for d in docs:
            if d.id in self.docs:raise ValueError("duplicate IDs")
            self.docs[d.id]=d
            words=analyze(d.text);self.length[d.id]=len(words)
            pos=defaultdict(list)
            for i,w in enumerate(words):pos[w].append(i)
            for w,p in pos.items():self.postings[w][d.id]=tuple(p)
    def allowed(self,scope,artifact=None):
        # Scope represents authenticated server-side inputs, never user-supplied role.
        return {i for i,d in self.docs.items() if d.tenant==scope.tenant and d.role in scope.roles
                and d.revision==scope.revision and (artifact is None or d.artifact==artifact)}
    def stats(self,scope):
        # Collection stats of authorized snapshot, BEFORE extra artifact filter.
        eligible=self.allowed(scope);N=len(eligible)
        avg=sum(self.length[i] for i in eligible)/N if N else 0.
        return eligible,N,avg
    def term_ids(self,term,scope=Scope()):
        words=analyze(term)
        if len(words)!=1:raise ValueError("single analyzed token required")
        return sorted(set(self.postings.get(words[0],{}))&self.allowed(scope))
    def keyword_lookup(self,artifact,scope=Scope()):
        return sorted(self.allowed(scope,artifact))
    def phrase(self,query,scope=Scope()):
        tokens=analyze(query)
        if not tokens:return []
        eligible=self.allowed(scope)
        postings=[self.postings.get(t,{}) for t in tokens]
        common=eligible.intersection(*(set(p) for p in postings))
        hits=[]
        for i in sorted(common):
            end=set(postings[0][i])
            for j,p in enumerate(postings[1:],1):end&={x-j for x in p[i]}
            if end:hits.append(i)
        return hits
    def search(self,query,scope=Scope(),k=5,k1=1.2,b=.75,operator="or",artifact=None):
        if not math.isfinite(k1) or k1<0 or not math.isfinite(b) or not 0<=b<=1 or operator not in ("and","or"):raise ValueError("bad BM25 config")
        if k<0:raise ValueError("negative k")
        eligible,N,avg=self.stats(scope)
        if not N or not avg or not k:return []
        candidates=eligible if artifact is None else eligible&self.allowed(scope,artifact)
        terms=list(dict.fromkeys(analyze(query))) # binary query term presence
        scores=defaultdict(float);matched=Counter()
        for w in terms:
            p=self.postings.get(w,{})
            df=len(eligible.intersection(p))
            if not df:continue
            idf=idf_bm25(N,df)
            for i in candidates.intersection(p):
                scores[i]+=idf*tf_factor(len(p[i]),self.length[i],avg,k1,b);matched[i]+=1
        ordered=sorted(((i,s) for i,s in scores.items() if operator=="or" or matched[i]==len(terms)),
                       key=lambda a:(-a[1],a[0]))
        return ordered[:k]
    def explain(self,query,doc_id,scope=Scope(),k1=1.2,b=.75):
        eligible,N,avg=self.stats(scope)
        if doc_id not in eligible:raise PermissionError("unavailable")
        if not avg:return []
        rows=[]
        for term in dict.fromkeys(analyze(query)):
            p=self.postings.get(term,{})
            df=len(eligible.intersection(p));f=len(p.get(doc_id,()))
            if not f:continue
            idf=idf_bm25(N,df);weight=tf_factor(f,self.length[doc_id],avg,k1,b)
            rows.append(dict(term=term,N=N,df=df,tf=f,dl=self.length[doc_id],avgdl=avg,
                             idf=idf,tf_factor=weight,contribution=idf*weight))
        return rows

def corpus():
    return [
      Doc("build","Build validation","Execute Maven clean verify with Java 21 and run automated tests before publishing."),
      Doc("tree","Dependency discovery","Inspect mvn dependency tree to trace the indirect artifact path for a transitive library."),
      Doc("pom","Parent managed version","Change the centrally managed dependency version in the parent POM dependencyManagement property."),
      Doc("pr","Pull request","A pull request requires reviewer approval before merge; attach validation report."),
      Doc("scan","Security advisory","Security scanner identifies vulnerable artifacts using library coordinates and advisory information."),
      Doc("rollback","Release rollback","For a failed release restore the previous deployment by reverting the change."),
      Doc("git","Git workflow","Clone approved repository, check out the branch and commit source changes."),
      Doc("logs","Failure diagnostics","After failure preserve the Maven build log and diagnostic stack trace."),
      Doc("core","Artifact: spring-security-core","Review dependency declaration for org.springframework.security:spring-security-core. Exact artifact scope matters.","org.springframework.security:spring-security-core"),
      Doc("web","Artifact: spring-security-web","Review dependency declaration for org.springframework.security:spring-security-web; web module documentation.","org.springframework.security:spring-security-web"),
      Doc("config","Artifact: spring-security-config","Review dependency declaration for org.springframework.security:spring-security-config; configuration module documentation.","org.springframework.security:spring-security-config"),
      Doc("jdk","Java runtime","Select Java 21 for the compatible build environment and compile code."),
      Doc("private","Private approval","reviewer approval pull request security override",role="security"),
      Doc("foreign","Foreign tenant","Maven dependency tree exact artifact spring-security-core",tenant="B"),
      Doc("stale","Old revision","Maven build verification Java compile tests",revision="old")
    ]

GOLD=[
 ("compile and validate Java tests","build","paraphrase"),
 ("which indirect library path","tree","paraphrase"),
 ("where change central version property","pom","paraphrase"),
 ("who must approve before merge","pr","paraphrase"),
 ("detect security advisory coordinates","scan","paraphrase"),
 ("how revert prior release","rollback","paraphrase"),
 ("retrieve diagnostic logs after failure","logs","paraphrase"),
 ("spring-security-core","core","identifier"),
 ("spring-security-web","web","identifier"),
 ("spring-security-config","config","identifier"),
 ("org.springframework.security:spring-security-core","core","identifier"),
]

def tfidf_search(index,query,scope=Scope(),k=5):
    ids=sorted(index.allowed(scope))
    if not ids:return []
    v=TfidfVectorizer(analyzer=analyze)
    try:X=v.fit_transform([index.docs[i].text for i in ids])
    except ValueError:return []
    scores=(X@v.transform([query]).T).toarray().ravel()
    return sorted([(i,float(s)) for i,s in zip(ids,scores) if s>0],key=lambda r:(-r[1],r[0]))[:k]

def dense_search(index,model,query,scope=Scope(),k=5):
    ids=sorted(index.allowed(scope))
    if not ids:return []
    q=model.encode([query],"contrastive","query")[0]
    D=model.encode([index.docs[i].text for i in ids],"contrastive","document")
    if np.linalg.norm(q)<=1e-12:return []
    scores=D@q
    return sorted([(i,float(s)) for i,s in zip(ids,scores) if s>0],key=lambda r:(-r[1],r[0]))[:k]

def evaluate(index,model):
    rows=[]
    methods={"BM25":lambda q:index.search(q,k=20),"TF-IDF":lambda q:tfidf_search(index,q,k=20),
             "Day04 tiny dense":lambda q:dense_search(index,model,q,k=20)}
    for method,run in methods.items():
        ranks=[]
        for q,g,kind in GOLD:
            ids=[i for i,_ in run(q)];rank=ids.index(g)+1 if g in ids else None
            ranks.append((kind,rank))
        scores={}
        for segment in ("all","paraphrase","identifier"):
            v=[r for cat,r in ranks if segment=="all" or cat==segment]
            scores[segment]=dict(n=len(v),recall1=sum(r==1 for r in v)/len(v),
                                 recall3=sum(r is not None and r<=3 for r in v)/len(v),mrr=sum(1/r if r else 0 for r in v)/len(v))
        rows.append(dict(method=method,segments=scores))
    return rows

if __name__=="__main__":
    from day04_encoder import Models
    index=InvertedIndex(corpus());model=Models().fit()
    print("Maven postings:",index.term_ids("Maven"))
    print("Exact artifact field:",index.keyword_lookup("org.springframework.security:spring-security-core"))
    print("Phrase:",index.phrase("dependency tree"))
    print("BM25:",index.search("Maven dependency tree",k=3))
    print("Explanation:",index.explain("Maven dependency tree","tree"))
    report=evaluate(index,model)
    for row in report:print(row)
    Path(__file__).with_name("benchmark-results.json").write_text(json.dumps(report,indent=2))
