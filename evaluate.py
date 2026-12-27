import ctypes as ct, os, json, time, sys
from assistant import ROOT, engine, ask

def peak(pid):
    k=ct.windll.kernel32
    k.OpenProcess.restype=ct.c_void_p
    h=ct.c_void_p(k.OpenProcess(0x410,False,pid))
    counters=(ct.c_uint32*2)()
    class Info(ct.Structure):
        _fields_=[('cb',ct.c_uint32),('faults',ct.c_uint32),('peak',ct.c_size_t),('rest',ct.c_size_t*7)]
    m=Info()
    m.cb=ct.sizeof(m)
    try:
        if not ct.windll.psapi.GetProcessMemoryInfo(h,ct.byref(m),m.cb): raise OSError('Memory counter unavailable')
        return m.peak/1048576
    finally: k.CloseHandle(h)
method=sys.argv[1]
assert method in ('before','after')
rows=[]
with engine() as (port,pid):
    for line in (ROOT/'questions.tsv').read_text(encoding='utf8').splitlines():
        q,gold=line.split('\t')
        start=time.perf_counter()
        answer,source=ask(q,port,method)
        ms=(time.perf_counter()-start)*1000
        rows.append([q,gold,answer,source,round(ms,3)])
        print(len(rows),answer[:65],round(ms),flush=True)
    memory=[peak(pid),peak(os.getpid())] if os.name=='nt' else None
    print(memory)
    (ROOT/(method+'.json')).write_text(json.dumps(dict(rows=rows,peak_MiB=memory),indent=2),encoding='utf8')
