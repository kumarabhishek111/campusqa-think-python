# CampusQA | Think Python, second edition

An offline, extractive study assistant for a campus programming lab. SmolLM2-135M-Instruct (Q4_K_M) chooses between passages on the CPU. The answer is the selected text itself, followed by its chapter, section and stable passage ID. No inference API key, account or hosted model.

## Run in two commands

On Windows x64 with Python 3.10+ installed, download the repository ZIP, extract it and open a terminal inside the extracted folder.

~~~shell
python setup_local.py
python assistant.py
~~~

Setup downloads about 134 MB once and checks SHA-256 digests. Allow about 2–5 minutes on a typical broadband connection. After setup, turn off Wi-Fi if desired. Ask **What happens if a recursion never reaches a base case?** Then try **What is the tuition fee for Python at LPU in 2027?** Press Enter on an empty line to exit. On macOS or Linux, first install llama-server from llama.cpp on PATH and use python3.

If a network blocks a download, use the URLs in setup_local.py and save the assets as book.tex, model.gguf and cpu.zip beside the script. Rerun setup. Preserve the filenames. Only the Windows runtime is bundled by setup. Windows CPU is the tested platform.

## How answers are chosen

1. prepare.py extracts 1,971 prose and glossary passages from the textbook. Code blocks, figures and some short or long paragraphs are excluded. Text formatting is simplified. P0001 means the first entry in passages.json, not a PDF page.
2. The default retriever uses BM25 with glossary and phrase bonuses. Two candidates go to a loopback-only llama.cpp server. At least 34% of distinct content terms must match a candidate. Low coverage leads to an abstention.
3. Greedy constrained decoding returns A or B. An exact glossary headword among the candidates takes priority over the model vote. The selected passage must pass the same coverage rule. No free-form text generation or chat logging. End the session to stop the server. This is a prototype for a trusted single-user laptop.

## Reproduce the comparison

~~~shell
python evaluate.py before
python evaluate.py after
~~~

Each command starts a separate model process. Compare the output JSON rows against questions.tsv. The baseline ranks by raw query term counts. Only retrieval changes. Both runs use identical token normalization, evidence threshold, glossary override, model and prompt. Timing covers the entire ask call, including abstentions, excluding startup. Windows memory is reported as separate peak working sets in MiB for server and Python. Other platforms return null for memory. Score 1 only for a complete supported answer or a correct refusal on an absent question. A relevant but incomplete quote earns 0. These are development questions, not a blind test.

## Sources and disclosure

- [Think Python, 2e](https://greenteapress.com/wp/think-python-2e/) by Allen B. Downey, [source](https://github.com/AllenDowney/ThinkPython2/tree/cf3d99c002933e1829e4aa89109d2e1dae809de0), [CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/). Local extracts are for this noncommercial educational demonstration. Use separately authorised content for commercial deployment.
- [SmolLM2-135M-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct), Apache 2.0, [GGUF from LM Studio Community](https://huggingface.co/lmstudio-community/SmolLM2-135M-Instruct-GGUF). [llama.cpp b13368](https://github.com/ggml-org/llama.cpp/releases/tag/b13368), MIT.
- ChatGPT Codex assisted with code, test questions, grading and documentation. Only SmolLM2 runs during question answering.
