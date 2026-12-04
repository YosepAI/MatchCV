"""Build index.html from template.html + sample data. Usage: build.py [theme] [output_dir]"""
import json, pathlib, sys
here = pathlib.Path(__file__).parent
THEMES = {
    # name: ink, ink-soft, accent, second, soft surface, paper, line
    "plum":   None,  # first version (kept for reference)
    "marine": ("#1B2A4E", "#5B6785", "#FF7D6B", "#BCCBFF", "#E9EEFF", "#FAFAF7", "#E2E5EE"),
    "sapin":  ("#103D3A", "#56706C", "#FF9156", "#BDE8D6", "#E3F4EC", "#F8FAF5", "#DDE8E0"),
    "prune":  ("#34203F", "#70607A", "#EE5C8A", "#D2C2FF", "#F6E8F3", "#FFFAF8", "#EFE1EA"),
}
theme = sys.argv[1] if len(sys.argv) > 1 else "plum"
out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else here / "out"
src = pathlib.Path('/mnt/project-files/agent_rh/exemples/')
samples = json.loads((src / 'samples.json').read_text(encoding='utf-8'))
for s in samples:
    for e in s['exigences']:
        e.pop('preuves_rejetees', None)
texts = {f: (src / f).read_text(encoding='utf-8') for s in samples for f in (s['cv'], s['offre'])}
t = (here / 'template.html').read_text(encoding='utf-8')
css = ""
if THEMES[theme]:
    ink, soft, accent, second, surf, paper, line = THEMES[theme]
    css = (f":root{{--plum:{ink};--plum-soft:{soft};--coral:{accent};--butter:{second};"
           f"--peach:{surf};--paper:{paper};--line:{line}}}")
assert t.count('/*THEME*/') == 1
t = t.replace('/*THEME*/', css)
t = t.replace('/*SAMPLES*/', json.dumps(samples, ensure_ascii=False).replace('</', '<\\/'))
t = t.replace('/*TEXTS*/', json.dumps(texts, ensure_ascii=False).replace('</', '<\\/'))
out.mkdir(parents=True, exist_ok=True)
(out / 'index.html').write_text(t, encoding='utf-8')
print(theme, '->', out / 'index.html')
