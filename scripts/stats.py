"""Gera dist/stats.svg e dist/projetos.svg com dados reais do GitHub.
Roda na Action (usa GITHUB_TOKEN). Localmente: python3 scripts/stats.py --demo
"""
import json, os, sys, urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

USER = os.environ.get("GH_USER", "LuizF07")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = Path(os.environ.get("OUT_DIR", "dist"))
ACC, TXT, DIM, BLUE, BORDER, BG = "#00e5a0", "#e6edf3", "#8b949e", "#58a6ff", "#21262d", "#0b0f14"
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Consolas,'Liberation Mono',Menlo,monospace"
SANS = "'Segoe UI',Inter,-apple-system,Helvetica,Arial,sans-serif"
LANG_COLORS = {
    "Python": "#3572A5", "JavaScript": "#f1e05a", "HTML": "#e34c26", "CSS": "#663399",
    "Shell": "#89e051", "TypeScript": "#3178c6", "Java": "#b07219", "C": "#555555",
    "C++": "#f34b7d", "C#": "#178600", "PHP": "#4F5D95", "Dockerfile": "#384d54",
    "Jupyter Notebook": "#DA5B0B", "PowerShell": "#012456", "Go": "#00ADD8", "SCSS": "#c6538c",
}
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def api(url, data=None):
    req = urllib.request.Request(url, data=data, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "profile-stats",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def collect():
    repos = [r for r in api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
             if not r["fork"] and r["name"].lower() != USER.lower()]
    langs = {}
    for r in repos:
        try:
            for k, v in api(r["languages_url"]).items():
                langs[k] = langs.get(k, 0) + v
        except Exception:
            pass
    contrib = commits = None
    try:
        q = {"query": "query($u:String!){user(login:$u){contributionsCollection{totalCommitContributions "
                      "contributionCalendar{totalContributions}}}}", "variables": {"u": USER}}
        d = api("https://api.github.com/graphql", json.dumps(q).encode())["data"]["user"]["contributionsCollection"]
        contrib = d["contributionCalendar"]["totalContributions"]
        commits = d["totalCommitContributions"]
    except Exception as e:
        print("graphql indisponível:", e, file=sys.stderr)
    recent = sorted(repos, key=lambda r: r["pushed_at"], reverse=True)[:5]
    return {
        "repos": len(repos),
        "stars": sum(r["stargazers_count"] for r in repos),
        "contrib": contrib, "commits": commits, "langs": langs,
        "recent": [{"name": r["name"], "lang": r["language"], "desc": r["description"] or "",
                    "date": r["pushed_at"]} for r in recent],
    }


def demo():
    return {"repos": 8, "stars": 3, "contrib": 214, "commits": 167,
            "langs": {"Python": 52000, "HTML": 21000, "JavaScript": 15000, "CSS": 9000, "Shell": 2500},
            "recent": [
                {"name": "port-scanner", "lang": "Python", "desc": "scanner de portas TCP com threads", "date": "2026-11-28T10:00:00Z"},
                {"name": "flask-crud", "lang": "Python", "desc": "sistema web com Flask e MySQL", "date": "2026-11-10T10:00:00Z"},
                {"name": "notas-pentest", "lang": None, "desc": "anotações de recon, enumeração e ferramentas", "date": "2026-10-02T10:00:00Z"},
                {"name": "site-senai", "lang": "HTML", "desc": "projeto do curso técnico", "date": "2026-06-15T10:00:00Z"},
            ]}


def frame(w, h, title, inner):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><clipPath id="win"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12"/></clipPath></defs>
<g clip-path="url(#win)">
<rect width="{w}" height="{h}" fill="{BG}"/>
<rect width="{w}" height="38" fill="#11161d"/><line x1="0" y1="38.5" x2="{w}" y2="38.5" stroke="{BORDER}"/>
<circle cx="22" cy="19" r="6" fill="#ff5f57"/><circle cx="42" cy="19" r="6" fill="#febc2e"/><circle cx="62" cy="19" r="6" fill="#28c840"/>
<text x="{w/2}" y="23" text-anchor="middle" fill="{DIM}" font-family="{MONO}" font-size="12">{escape(title)}</text>
{inner}
</g><rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="none" stroke="{BORDER}"/></svg>
'''


def fade(i, base=0.2, step=0.12):
    return (f'opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{base + i*step:.2f}s" '
            f'dur=".5s" fill="freeze"/')


def fmt(n):
    return "—" if n is None else f"{n:,}".replace(",", ".")


def stats_svg(d):
    W, H = 880, 250
    year = datetime.now(timezone.utc).year
    metrics = [
        (fmt(d["contrib"]), f"contribuições em {year}"),
        (fmt(d["commits"]), "commits no ano"),
        (fmt(d["repos"]), "repositórios públicos"),
        (fmt(d["stars"]), "estrelas recebidas"),
    ]
    g = [f'<text x="28" y="70" font-family="{MONO}" font-size="13" fill="{DIM}"><tspan fill="{ACC}">$</tspan> gh stats --user {USER}</text>']
    for i, (val, lab) in enumerate(metrics):
        x, y = 28 + (i % 2) * 200, 122 + (i // 2) * 74
        g.append(f'<g {fade(i)}>'
                 f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="32" font-weight="700" fill="{TXT}">{val}</text>'
                 f'<text x="{x}" y="{y+22}" font-family="{MONO}" font-size="12" fill="{DIM}">{escape(lab)}</text></g>')
    g.append(f'<line x1="440" y1="58" x2="440" y2="{H-24}" stroke="{BORDER}"/>')

    # linguagens
    X0, BW = 470, 380
    g.append(f'<text x="{X0}" y="70" font-family="{MONO}" font-size="13" fill="{DIM}"><tspan fill="{ACC}">$</tspan> linguagens --top</text>')
    total = sum(d["langs"].values())
    top = sorted(d["langs"].items(), key=lambda kv: kv[1], reverse=True)[:6]
    if not total:
        g.append(f'<text x="{X0}" y="120" font-family="{MONO}" font-size="13" fill="{DIM}">sem dados ainda</text>')
    else:
        g.append(f'<rect x="{X0}" y="92" width="{BW}" height="10" rx="5" fill="#161b22"/>')
        g.append(f'<clipPath id="bar"><rect x="{X0}" y="92" width="0" height="10" rx="5">'
                 f'<animate attributeName="width" from="0" to="{BW}" begin=".3s" dur="1.2s" fill="freeze" '
                 f'calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/></rect></clipPath><g clip-path="url(#bar)">')
        x = X0
        for name, v in top:
            w = BW * v / total
            g.append(f'<rect x="{x:.1f}" y="92" width="{w:.1f}" height="10" fill="{LANG_COLORS.get(name, ACC)}"/>')
            x += w
        g.append(f'<rect x="{x:.1f}" y="92" width="{X0+BW-x:.1f}" height="10" fill="#30363d"/></g>')
        for i, (name, v) in enumerate(top):
            cx, cy = X0 + (i % 2) * 195, 134 + (i // 2) * 32
            g.append(f'<g {fade(i, .6, .1)}><circle cx="{cx+5}" cy="{cy-4}" r="5" fill="{LANG_COLORS.get(name, ACC)}"/>'
                     f'<text x="{cx+18}" y="{cy}" font-family="{MONO}" font-size="13" fill="{TXT}">{escape(name)} '
                     f'<tspan fill="{DIM}">{100*v/total:.1f}%</tspan></text></g>')
    return frame(W, H, f"{USER}@github: ~/stats", "\n".join(g))


def projetos_svg(d):
    rows = d["recent"]
    W, LH = 880, 30
    H = 96 + max(len(rows), 1) * LH + 14
    g = [f'<text x="28" y="70" font-family="{MONO}" font-size="13" fill="{DIM}"><tspan fill="{ACC}">luiz@kali</tspan>:<tspan fill="{BLUE}">~</tspan>$ '
         f'<tspan fill="{TXT}">ls -lt ~/projetos</tspan></text>']
    if not rows:
        g.append(f'<text x="28" y="104" font-family="{MONO}" font-size="13" fill="{DIM}" {fade(0)}>'
                 f'total 0 · primeiros projetos chegando em breve</text>')
    for i, r in enumerate(rows):
        y = 104 + i * LH
        dt = datetime.fromisoformat(r["date"].replace("Z", "+00:00"))
        date = f"{dt.day:02d} {MESES[dt.month-1]} {dt.year}"
        lang = r["lang"] or "—"
        desc = r["desc"] if len(r["desc"]) <= 52 else r["desc"][:51] + "…"
        name = r["name"] if len(r["name"]) <= 24 else r["name"][:23] + "…"
        g.append(f'<g {fade(i, .3, .12)}>'
                 f'<text x="28" y="{y}" font-family="{MONO}" font-size="13" fill="{DIM}">drwxr-xr-x  {date}</text>'
                 f'<circle cx="216" cy="{y-4.5}" r="4.5" fill="{LANG_COLORS.get(r["lang"], "#30363d")}"/>'
                 f'<text x="228" y="{y}" font-family="{MONO}" font-size="13" fill="{DIM}">{escape(lang[:10])}</text>'
                 f'<text x="330" y="{y}" font-family="{MONO}" font-size="13" font-weight="600" fill="{BLUE}">{escape(name)}/</text>'
                 f'<text x="560" y="{y}" font-family="{MONO}" font-size="12" fill="{DIM}">{escape(desc[:40] + ("…" if len(desc) > 40 else ""))}</text></g>')
    return frame(W, H, f"{USER}@github: ~/projetos", "\n".join(g))


def main():
    d = demo() if "--demo" in sys.argv else collect()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "stats.svg").write_text(stats_svg(d), encoding="utf-8")
    (OUT / "projetos.svg").write_text(projetos_svg(d), encoding="utf-8")
    print("ok:", {k: v for k, v in d.items() if k != "recent"}, len(d["recent"]), "projetos")


if __name__ == "__main__":
    main()
