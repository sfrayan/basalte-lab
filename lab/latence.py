import json, time, urllib.request, os, sys
ame = open(os.path.expandvars(r"%LOCALAPPDATA%\hermes\profiles\architecte\SOUL.md"), encoding="utf-8").read()
sys_prompt = ame + "\n\n# En réunion vocale\nTu parles à voix haute en réunion. Réponds en une à trois phrases courtes, en français parlé, sans liste ni markdown."
def essai(modele):
    corps = {"model": modele, "think": False, "stream": False, "keep_alive": "10m",
             "options": {"num_ctx": 8192, "temperature": 0.7},
             "messages": [{"role": "system", "content": sys_prompt},
                          {"role": "user", "content": "Le fondateur : Athéna, tu penses quoi de faire une appli de suivi de candidatures pour le Lab ?"}]}
    t = time.time()
    r = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:11434/api/chat", data=json.dumps(corps).encode(), headers={"Content-Type": "application/json"}), timeout=600))
    total = time.time() - t
    pe = r.get("prompt_eval_count", 0); pd = r.get("prompt_eval_duration", 1) / 1e9
    ec = r.get("eval_count", 0); ed = r.get("eval_duration", 1) / 1e9
    print(f"{modele}: {total:.1f} s au total (chargement {r.get('load_duration',0)/1e9:.1f} s, lecture {pe} jetons en {pd:.1f} s, écriture {ec} jetons à {ec/ed:.1f}/s)")
    print("   ", r["message"]["content"][:300].replace("\n", " "))
for m in sys.argv[1:]:
    essai(m)
