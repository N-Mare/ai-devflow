"""Build a self-contained index. Only the authoring machine uses Mistune."""
from pathlib import Path
import re, json, html, hashlib, posixpath
import mistune

folder = Path(__file__).resolve().parent
package = folder.parent.parent
docs = package / "docs"
files = dict(flows="workflows.md", prompts="prompts.md", sop="engineering-sop.md",
             decisions="decisions-matrix.md", learn="handbook.md")
routes = {v:k for k,v in files.items()}
texts = {}
for key, name in files.items():
    src = (docs/name).read_text(encoding="utf-8-sig").strip()
    print(name, hashlib.sha256(src.encode()).hexdigest()[:12])
    texts[key] = re.sub(r'<a id="\w+"></a>\s*', '', src)

resources = ["QUICKSTART.md","docs/installation.md","reports/validation.md","reports/install-preview.md",
             "examples/organizer/README.md","examples/notes/README.md","docs/troubleshooting.md","README.md"]
links = {name:f"#files/F{n:02}" for n,name in enumerate(resources,1)}
links.update({"docs/"+name:"#"+key for name,key in routes.items()})
links["START.html"]="#home"
origin="docs/workflows.md"

class BookRenderer(mistune.Renderer):
    def link(self, link, title, text):
        name, _, anchor = link.partition('#')
        if name.startswith(("http://","https://")):
            return text
        target=posixpath.normpath(posixpath.join(posixpath.dirname(origin),name)) if name else origin
        if target in links:
            to=links[target]+("/"+anchor.upper() if anchor else "")
            return f'<a href="{to}">{text}</a>'
        assert not target.startswith("../") and (package/target).exists(),target
        return f'<a href="{html.escape(target)}" target="_blank" rel="noopener">{text}</a>'

    def table(self, header, body):
        return '<div class="table" tabindex="0" role="region" aria-label="文档表格">'+super().table(header,body)+'</div>'

md = mistune.Markdown(renderer=BookRenderer(escape=True))
data, intro = {}, {}
topics = []
for key, src in texts.items():
    origin="docs/"+files[key]
    front, *chapters = src.split("\n## ")
    raw = front.split("\n", 1)[1].strip()
    if key == 'prompts': raw = raw.split("\n\n")[0]
    intro[key] = md(raw).strip()
    data[key] = rows = []
    for num, section in enumerate(chapters, 1):
        label, body = section.split("\n",1)
        ident,title = label.split(maxsplit=1)
        if key == "decisions":
            topics.append(title)
            for row in body.splitlines():
                if not row.startswith("| Q"): continue
                q, choice, rule, sop, related = [t.strip() for t in row.strip("|").split("|")]
                s = re.search(r'\[(S\d+)\]', sop)[1]
                rows.append(dict(id=q, choice=choice, title=rule, cat=title, section=s,
                                 related=md(related).strip().removeprefix("<p>").removesuffix("</p>")))
        elif key == "prompts":
            text = re.fullmatch(r'```text\n(.*?)\n```', body.strip(), flags=re.S)[1]
            cat = next(desc for limit,desc in [(2,"第一次接触项目"),(7,"从想法到计划"),(12,"开发、故障和协作"),
                                                   (19,"质量检查和交付"),(25,"长期维护与接力")] if num<=limit)
            rows.append(dict(id='P'+ident,title=title,cat=cat,body=text))
        else:
            text = md(body.strip()).strip()
            if key=="learn": ident='H%02d'%num
            rows.append(dict(id=ident,title=title,body=text))

for key, prefix, count in [('flows','W',8),('sop','S',18),('prompts','P',25),('learn','H',6),('decisions','Q',223)]:
    expected = [prefix+(str(i) if prefix=="Q" else "%02d"%i) for i in range(1,count+1)]
    assert [r['id'] for r in data[key]] == expected, key
    print(key, count)
assert len(topics)==18
assert all(r["section"] in {t["id"] for t in data["sop"]} for r in data["decisions"])

data["files"]=[]
intro["files"]="<p>从试用到安装，以下说明和本次验收记录均可离线查阅。</p>"
for origin in resources:
    title,body=(package/origin).read_text(encoding="utf-8-sig").strip().split("\n",1)
    data["files"].append(dict(id=links[origin].split("/")[-1],title=title.lstrip("# "),body=md(body)))
template = (folder/"shell.html").read_text(encoding="utf-8")
state = json.dumps(dict(rows=data,intro=intro,files=files),ensure_ascii=False,separators=(',',':')).replace("</", "<\\/")
out = template.replace("%%CSS%%", (folder/"book.css").read_text(encoding="utf-8")).replace("%%JS%%", (folder/"book.js").read_text(encoding="utf-8"))
out = out.replace("%%VERSION%%", (package/"VERSION").read_text(encoding="utf-8").strip()).replace("%%DATA%%", state)
assert "%%" not in out
(package/"START.html").write_bytes(out.encode())
print(len(out.encode()))
