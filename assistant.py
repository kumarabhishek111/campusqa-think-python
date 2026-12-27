"""CPU-only extractive QA. Python 3.10+ standard library."""
from pathlib import Path
from collections import Counter
import json, math, re, subprocess, time, sys, socket, http.client, os
from contextlib import contextmanager
ROOT=Path(__file__).resolve().parent
docs=json.loads((ROOT/'passages.json').read_text(encoding='utf8'))
stop=set("what how the an and of are is a it does do that can in for on with to as be at why if its by which when this from who where while might through python".split())
def tokens(text):
    return [w[:-1] if len(w)>4 and w.endswith('s') and not w.endswith('ss') else w for w in re.findall(r'[a-z0-9_]+',text.lower()) if w not in stop]
bags=[Counter(tokens(p)) for _,p in docs]
df=Counter(w for bag in bags for w in bag)
idf={w:math.log(1+(len(docs)-n+.5)/(n+.5)) for w,n in df.items()}
avg=sum(b.total() for b in bags)/len(bags)
def retrieve(q,method):
    words=tokens(q)
    terms=set(words)
    hits=[]
    for i,b in enumerate(bags):
        common=terms.intersection(b)
        if not common: continue
        if method=='before':
            score=sum(b[w] for w in common)
        else:
            score=sum(idf[w]*b[w]*2.2/(b[w]+1.2*(.25+.75*b.total()/avg)) for w in common)
            title,p=docs[i]
            if title.endswith('Glossary') and tokens(p.partition(':')[0])==words:
                score+=20
            if title.endswith('Glossary') and set(tokens(p.partition(':')[0])) <= terms:
                score+=3
            if len(words)>1 and ' '.join(words) in ' '.join(tokens(p)):
                score+=4
        hits.append((score,-i,len(common)))
    hits.sort(reverse=True)
    return [(-i,n/len(terms)) for _,i,n in hits[:2]]

@contextmanager
def engine():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
    exe=ROOT/'runtime'/'llama-server.exe' if os.name=='nt' else 'llama-server'
    with subprocess.Popen([str(exe),'-m',str(ROOT/'model.gguf'),'--host','127.0.0.1','--port',str(port),
                           '-c','1024','-np','1','-ngl','0','-t','4','--no-webui'],
                           stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as proc:
        try:
            for _ in range(240):
                if proc.poll() is not None: raise RuntimeError('Check model.gguf and llama-server installation.')
                try:
                    c=http.client.HTTPConnection('127.0.0.1',port,timeout=2)
                    c.request('GET','/health')
                    if c.getresponse().status==200: break
                except OSError: pass
                time.sleep(.25)
            else: raise TimeoutError('Model load exceeded one minute')
            yield port,proc.pid
        finally:
            proc.terminate()

def ask(q,port,method='after'):
    picks=retrieve(q,method)[::-1]
    no=('No supporting passage found in Think Python.','')
    if len(picks)<2 or max(n for i,n in picks)<.34: return no
    options='\n'.join(f'{label}. {docs[i][1]}' for label,(i,n) in zip('AB',picks))
    prompt=('<|im_start|>system\nSelect the passage that best answers the question. '
            'Reply A or B only.<|im_end|>\n<|im_start|>user\n'+q[:300]+'\n'+options+
            '\nWhich passage answers the question?<|im_end|>\n<|im_start|>assistant\n')
    c=http.client.HTTPConnection('127.0.0.1',port,timeout=90)
    c.request('POST','/completion',json.dumps(dict(prompt=prompt,temperature=0,n_predict=1,
              grammar='root ::= "A" | "B"',cache_prompt=False)),{'Content-Type':'application/json'})
    result=json.load(c.getresponse())
    idx,coverage=picks['AB'.index(result['content'].strip())]
    # Exact glossary headwords have priority over a model's ambiguous choice.
    for candidate,ratio in picks:
        heading,text=docs[candidate]
        if heading.endswith('Glossary') and tokens(text.partition(':')[0])==tokens(q):
            idx,coverage=candidate,ratio
            break
    if coverage<.34: return no
    title,p=docs[idx]
    return p,f'Think Python 2e | {title} | P{idx+1:04}'

if __name__=='__main__':
    print('CampusQA  /  Think Python 2e  /  SmolLM2 135M  /  CPU')
    with engine() as (port,_):
        while True:
            try: q=input('\nAsk a question (Enter to exit) > ').strip()
            except (EOFError,KeyboardInterrupt): break
            if not q: break
            answer,source=ask(q,port)
            print(answer)
            if source: print(source)
