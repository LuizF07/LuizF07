"""Gera assets/terminal.svg: terminal animado em loop.
Edite a lista BLOCKS e rode:  python3 scripts/terminal.py
"""
from html import escape
from pathlib import Path

ACC, TXT, DIM, BLUE = "#38bdf8", "#e6edf3", "#8b949e", "#a5b4fc"
FONT = "ui-monospace,SFMono-Regular,'JetBrains Mono','Fira Code',Consolas,'Liberation Mono',Menlo,monospace"
W, FS, CW, LH, PADX, TOP = 880, 14, 8.4, 22, 28, 66
TYPE, HOLD = 0.055, 5.0

BLOCKS = [
    ("whoami", [
        [("Luiz Fernando", TXT)],
        [("estudante de Segurança Cibernética · técnico em Desenvolvimento de Sistemas (SENAI)", DIM)],
    ]),
    ("nmap -sV luiz.local", [
        [("PORT       STATE   SERVICE", DIM)],
        [("80/tcp     ", TXT), ("open    ", ACC), ("html · css · javascript · bootstrap", TXT)],
        [("5000/tcp   ", TXT), ("open    ", ACC), ("python · flask", TXT)],
        [("3306/tcp   ", TXT), ("open    ", ACC), ("mysql", TXT)],
        [("22/tcp     ", TXT), ("open    ", ACC), ("linux · bash · redes de computadores", TXT)],
        [("2375/tcp   ", TXT), ("open    ", ACC), ("docker", TXT)],
        [("443/tcp    ", TXT), ("open    ", ACC), ("aws · segurança em cloud", TXT)],
    ]),
    ("ls ~/estudos", [
        [("recon  osint  socmint  shodan  censys  enumeracao  snmp  pentest  vulns", BLUE)],
    ]),
    ("cat objetivo.txt", [
        [("aprender na prática: montar o lab, quebrar, consertar e documentar.", TXT)],
    ]),
]

PROMPT = "luiz@kali:~$"
CMD_X = PADX + (len(PROMPT) + 1) * CW


def width(s):
    return len(s) * CW


def text_line(x, y, segs, extra=""):
    total = sum(len(s) for s, _ in segs)
    spans = "".join(f'<tspan fill="{c}">{escape(s)}</tspan>' for s, c in segs)
    return (f'<text x="{x:.1f}" y="{y:.1f}" textLength="{total * CW:.1f}" lengthAdjust="spacing" '
            f'xml:space="preserve"{extra}>{spans}</text>')


def main():
    events = []          # (tipo, dados)
    cursor = []          # (t, x, y)
    t, y = 0.7, TOP
    cmds = BLOCKS + [("clear", [])]
    for cmd, outs in cmds:
        events.append(("prompt", t, y))
        cursor.append((t, CMD_X, y))
        t0 = t + (HOLD if cmd == "clear" else 0.35)  # pausa para ler antes do clear
        events.append(("cmd", t0, y, cmd))
        for i in range(1, len(cmd) + 1):
            cursor.append((t0 + i * TYPE, CMD_X + i * CW, y))
        t = t0 + len(cmd) * TYPE + 0.45
        y += LH
        for line in outs:
            events.append(("out", t, y, line))
            t += 0.06
            y += LH
        if outs:
            t += 0.55
            y += LH * 0.6
    T = t + 0.4
    H = int(y - LH + 26)

    def kt(x):
        return f"{min(max(x / T, 0), 1):.4f}"

    def appear(at):
        return (f'<animate attributeName="opacity" values="0;1" keyTimes="0;{kt(at)}" '
                f'dur="{T:.2f}s" repeatCount="indefinite" calcMode="discrete"/>')

    defs, body = [], []
    n = 0
    for ev in events:
        if ev[0] == "prompt":
            _, at, yy = ev
            body.append(text_line(PADX, yy, [("luiz@kali", ACC), (":", DIM), ("~", BLUE), ("$", DIM)],
                                  ' opacity="0"').replace("</text>", appear(at) + "</text>"))
        elif ev[0] == "cmd":
            _, at, yy, cmd = ev
            cid = f"c{n}"; n += 1
            vals = ["0"] + [f"{i * CW:.1f}" for i in range(1, len(cmd))] + [f"{width(cmd) + 200:.1f}"]
            keys = ["0"] + [kt(at + i * TYPE) for i in range(1, len(cmd) + 1)]
            defs.append(f'<clipPath id="{cid}"><rect x="{CMD_X:.1f}" y="{yy - FS - 3:.1f}" width="0" height="{LH}">'
                        f'<animate attributeName="width" values="{";".join(vals)}" keyTimes="{";".join(keys)}" '
                        f'dur="{T:.2f}s" repeatCount="indefinite" calcMode="discrete"/></rect></clipPath>')
            body.append(f'<g clip-path="url(#{cid})">{text_line(CMD_X, yy, [(cmd, TXT)])}</g>')
        else:
            _, at, yy, line = ev
            body.append(text_line(PADX, yy, line, ' opacity="0"').replace("</text>", appear(at) + "</text>"))

    # cursor que segue a digitação
    keys = ["0"] + [kt(c[0]) for c in cursor]
    xs = [f"{cursor[0][1]:.1f}"] + [f"{c[1]:.1f}" for c in cursor]
    ys = [f"{cursor[0][2] - FS + 1:.1f}"] + [f"{c[2] - FS + 1:.1f}" for c in cursor]
    body.append(
        f'<rect width="{CW:.1f}" height="{FS + 3}" fill="{ACC}" opacity="0">'
        f'<animate attributeName="x" values="{";".join(xs)}" keyTimes="{";".join(keys)}" dur="{T:.2f}s" repeatCount="indefinite" calcMode="discrete"/>'
        f'<animate attributeName="y" values="{";".join(ys)}" keyTimes="{";".join(keys)}" dur="{T:.2f}s" repeatCount="indefinite" calcMode="discrete"/>'
        f'<animate attributeName="opacity" values="0;.9;0" keyTimes="0;.5;1" dur="1s" begin="0.7s" repeatCount="indefinite" calcMode="discrete"/>'
        f'</rect>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{"".join(defs)}
<linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="{ACC}" stop-opacity="0"/><stop offset=".5" stop-color="{ACC}" stop-opacity=".7"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></linearGradient>
<clipPath id="win"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/></clipPath></defs>
<g clip-path="url(#win)">
<rect width="{W}" height="{H}" fill="#0b0f14"/>
<rect width="{W}" height="38" fill="#11161d"/>
<line x1="0" y1="38.5" x2="{W}" y2="38.5" stroke="#21262d"/>
<circle cx="22" cy="19" r="6" fill="#ff5f57"/><circle cx="42" cy="19" r="6" fill="#febc2e"/><circle cx="62" cy="19" r="6" fill="#28c840"/>
<text x="{W / 2}" y="23" text-anchor="middle" fill="{DIM}" font-family="{FONT}" font-size="12">luiz@kali: ~</text>
<rect x="0" y="39" width="{W}" height="1.5" fill="url(#scan)" opacity=".45"><animate attributeName="y" values="39;{H - 3};39" dur="8s" repeatCount="indefinite"/></rect>
<g font-family="{FONT}" font-size="{FS}">
{chr(10).join(body)}
</g></g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="none" stroke="#21262d"/>
</svg>
'''
    out = Path(__file__).resolve().parent.parent / "assets" / "terminal.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"ok: {out} ({H}px, loop {T:.1f}s)")


if __name__ == "__main__":
    main()
