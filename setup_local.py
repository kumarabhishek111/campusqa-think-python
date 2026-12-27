"""One-time download of public assets. Never sends a user question."""
from pathlib import Path
import hashlib, os, sys, subprocess, urllib.request, zipfile
os.chdir(Path(__file__).resolve().parent)

def fetch(name,url,digest):
    path=Path(name)
    def valid():
        if not path.is_file(): return False
        data=path.read_bytes()
        if name=='book.tex': data=data.replace(b'\r\n',b'\n')
        return hashlib.sha256(data).hexdigest()==digest
    if not valid():
        print('Fetching',name,flush=True)
        urllib.request.urlretrieve(url,name)
        if not valid(): raise ValueError('Unexpected file digest: '+name)

fetch('book.tex','https://raw.githubusercontent.com/AllenDowney/ThinkPython2/cf3d99c002933e1829e4aa89109d2e1dae809de0/book/book.tex',
      'f7db910748bd78b916824231f28568a3abd85c648e8a6b2920f81a20d2c5e945')
subprocess.run([sys.executable,'prepare.py','book.tex'],check=True)
fetch('model.gguf','https://huggingface.co/lmstudio-community/SmolLM2-135M-Instruct-GGUF/resolve/main/SmolLM2-135M-Instruct-Q4_K_M.gguf',
      'bda484992f9655d22504b14e57985257fa6a86937c61f957cf99c10a3bcae169')
if os.name=='nt':
    fetch('cpu.zip','https://github.com/ggml-org/llama.cpp/releases/download/b13368/llama-b13368-bin-win-cpu-x64.zip',
          '6ddc1b22f4d41c191097cb1474e6ccc64d76f006c2b178cb04c61e64cddc103f')
    with zipfile.ZipFile('cpu.zip') as z: z.extractall('runtime')
print('Ready. Run python assistant.py')
