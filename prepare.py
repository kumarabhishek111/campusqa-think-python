"""Extract prose and glossary entries from Allen Downey's LaTeX source."""
import re, sys, json
from pathlib import Path
s=Path(sys.argv[1]).read_text(encoding="utf8")
s=re.sub(r"(?m)^ *%.*","",s)
s=re.sub(r"\\begin\{(verbatim|code|figure|tabular|quote)\*?\}.*?\\end\{\1\*?\}","\n\n",s,flags=re.S)
s=re.sub(r"\\(?:index|label|includegraphics|url|vspace|pageref|ref|newcommand|setcounter)\{[^{}]*\}","",s)
s=re.sub(r"\\(?:begin|end)\{.*?\}","\n\n",s)
s=re.sub(r"\\item\[(.*?)\]",r"\n\n\1 ",s)
def clean(t):
    t=re.sub(r'\\verb(.)(.*?)\1',r'\2',t)
    t=t.replace(r'\_','_').replace("''",'"').replace(chr(96)*2,'"')
    t=re.sub(r'\\[a-zA-Z]+\*?','',t)
    return ' '.join(re.sub(r'[{}$\\~]',' ',t).split()).replace(' .','.').replace(' ,',',').replace(' :',':')
out=[]
for i,chapter in enumerate(re.split(r'\\chapter\{',s)[2:],1):
    name,body=chapter.split('}',1)
    for sec in re.split(r'\\(?:sub)?section\*?\{', 'Introduction}'+body):
        if '}' not in sec: continue
        title,body=sec.split('}',1)
        for para in re.split(r'\n\s*\n',body):
            p=clean(para)
            if 38<=len(p)<=550 and not any(x in p for x in ['>>>','http','@','[width','Section .','Figure .','Exercise .','Chapter .','%','&&','includegraphics']):
                out.append([f"{i if i<=19 else chr(45+i)} · {clean(name)} / {clean(title)}",p])
print(len(out),'passages')
Path('passages.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')

