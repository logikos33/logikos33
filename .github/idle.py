"""Gera assets/idle.svg com o histórico de contribuições do último ano.
Roda na Action diária (GITHUB_TOKEN) ou local: GITHUB_TOKEN=$(gh auth token) python3 .github/idle.py"""
import base64, json, os, pathlib, urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
USER = "logikos33"
Q = """{ user(login:"%s"){ contributionsCollection{ totalCommitContributions
  contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } } } }""" % USER

def dados():
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": Q}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    return json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]

def sequencias(dias):
    maior = atual = 0
    for d in dias:
        atual = atual + 1 if d["contributionCount"] else 0
        maior = max(maior, atual)
    # sequência atual: hoje sem commit ainda não quebra
    fim = dias[:-1] if dias and not dias[-1]["contributionCount"] else dias
    agora = 0
    for d in reversed(fim):
        if not d["contributionCount"]:
            break
        agora += 1
    return maior, agora

def fonte(nome, arq):
    b = base64.b64encode((RAIZ / "assets/fonts" / arq).read_bytes()).decode()
    return f"@font-face{{font-family:'{nome}';src:url(data:font/woff2;base64,{b}) format('woff2');font-weight:100 900}}"

def nivel(n, topo):
    if not n: return "#1C1C26"
    r = n / topo
    return "#0B3A45" if r < .15 else "#0A6577" if r < .35 else "#0091AD" if r < .65 else "#00E5FF"

def svg(c):
    cal = c["contributionCalendar"]
    semanas = cal["weeks"]
    dias = [d for w in semanas for d in w["contributionDays"]]
    # topo pelo percentil 95 para um dia fora da curva não apagar o resto
    vals = sorted(d["contributionCount"] for d in dias if d["contributionCount"])
    topo = vals[int(len(vals) * .95) - 1] if vals else 1
    maior, agora = sequencias(dias)
    ativos = sum(1 for d in dias if d["contributionCount"])
    ultimo = next((d["date"] for d in reversed(dias) if d["contributionCount"]), "—")
    W, H, X0, Y0, S = 1280, 252, 40, 92, 15
    PER = 5.0  # período da varredura, em loop
    cel = []
    for i, w in enumerate(semanas):
        col = "".join(f'<rect x="{X0+i*S}" y="{Y0+d_i*S}" width="12" height="12" rx="2" fill="{nivel(d["contributionCount"], topo)}"/>'
                      for d_i, d in enumerate(w["contributionDays"]))
        # varredura única em steps, coluna a coluna; termina em repouso
        cel.append(f'<g class="c" style="animation-delay:{i*PER/len(semanas):.2f}s">{col}</g>')
    fim_x = X0 + len(semanas) * S
    fmt = lambda n: f"{n:,}".replace(",", ".")
    stats = [(fmt(cal["totalContributions"]), "contribuições"), (fmt(c["totalCommitContributions"]), "commits"),
             (str(ativos), "dias com sinal"), (f"{maior}d", "maior sequência")]
    st = "".join(f'<text x="{fim_x+60}" y="{Y0+10+k*30}" class="m n">{v}</text>'
                 f'<text x="{fim_x+170}" y="{Y0+10+k*30}" class="m l">{t}</text>' for k, (v, t) in enumerate(stats))
    css = fonte("JB", "jetbrains-mono.woff2") + fonte("IN", "inter.woff2") + f"""
.m{{font-family:JB,monospace}} .n{{font-size:22px;fill:#F4F6F8;font-weight:500}} .l{{font-size:13px;fill:#8A8F98;letter-spacing:.06em}}
.t{{font-size:13px;letter-spacing:.14em;fill:#8A8F98}}
.c{{animation:liga {PER}s steps(1) infinite}}
.v{{animation:varre {PER}s steps({len(semanas)}) infinite}}
.rec{{animation:rec 1.2s steps(1) infinite}}
@keyframes liga{{0%{{opacity:.35}}3%,100%{{opacity:1}}}}
@keyframes varre{{0%{{transform:translateX(0)}}100%{{transform:translateX({len(semanas)*S}px)}}}}
@keyframes rec{{0%{{opacity:1}}50%{{opacity:0}}}}
"""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>{css}</style>
<rect width="{W}" height="{H}" rx="6" fill="#14141C"/>
<rect width="64" height="3" fill="#00E5FF"/>
<circle class="rec" cx="46" cy="44" r="4" fill="#00E5FF"/>
<text x="60" y="49" class="m t">CAM 03 · STANDBY · HISTÓRICO GIT · 12 MESES</text>
<text x="{W-40}" y="49" class="m t" text-anchor="end">ÚLTIMO SINAL {ultimo}</text>
{"".join(cel)}
<rect class="v" x="{X0-3}" y="{Y0-8}" width="2" height="{7*S+12}" fill="#00E5FF"/>
<path d="M{fim_x+30} {Y0-6}V{Y0+7*S}" stroke="#24242E"/>
{st}
<text x="{X0}" y="{H-30}" class="m t">SEQUÊNCIA ATUAL {agora}d</text>
<text x="{W-40}" y="{H-30}" class="m t" text-anchor="end">menos <tspan fill="#1C1C26">■</tspan><tspan fill="#0B3A45">■</tspan><tspan fill="#0A6577">■</tspan><tspan fill="#0091AD">■</tspan><tspan fill="#00E5FF">■</tspan> mais</text>
</svg>'''

if __name__ == "__main__":
    (RAIZ / "assets/idle.svg").write_text(svg(dados()))
    print("ok")
