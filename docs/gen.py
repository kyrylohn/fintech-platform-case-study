#!/usr/bin/env python3
"""Generates architecture.svg for the fintech case study (icons embedded as data URIs)."""
import base64, pathlib

D = pathlib.Path(__file__).parent
W, H = 1600, 1080
BG, CARD, LINE, TXT, SUB = "#0d1117", "#161b22", "#30363d", "#e6edf3", "#8b949e"
ACC = {"pub": "#f38020", "adm": "#f0605d", "int": "#58a6ff", "dmz": "#d29922", "obs": "#a371f7", "aws": "#ff9900"}
DARK = {"mikrotik", "minio", "portainer", "aws"}
out = []; a = out.append


def icon(n):
    for ext, mime in (("svg", "image/svg+xml"), ("png", "image/png")):
        p = D / "icons" / f"{n}.{ext}"
        if p.exists():
            return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()
    raise FileNotFoundError(n)


def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")


def text(x, y, s, size=15, color=TXT, weight=400, anchor="start"):
    a(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{esc(s)}</text>')


def box(x, y, w, h, stroke=LINE, fill=CARD, r=14, dash=None, sw=1.5):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def put_icon(n, x, y, s):
    if n in DARK:
        a(f'<rect x="{x - 3}" y="{y - 3}" width="{s + 6}" height="{s + 6}" rx="{s / 4}" fill="#e6edf3"/>')
    a(f'<image href="{icon(n)}" x="{x}" y="{y}" width="{s}" height="{s}"/>')


def node(x, y, w, h, ico, title, sub=None, sub2=None, accent=LINE, isz=40):
    box(x, y, w, h, stroke=accent)
    icons = ico if isinstance(ico, list) else [ico]
    ix, iy = x + 16, y + (h - isz) / 2
    if icons[0] == "terminal":
        terminal(ix, iy, isz)
    else:
        put_icon(icons[0], ix, iy, isz)
    if len(icons) > 1:
        bx, by = ix + isz - 12, iy + isz - 12
        a(f'<circle cx="{bx + 10}" cy="{by + 10}" r="13" fill="{CARD}" stroke="{LINE}"/>')
        a(f'<image href="{icon(icons[1])}" x="{bx}" y="{by}" width="20" height="20"/>')
    tx = x + 16 + isz + 18
    lines = [l for l in (sub, sub2) if l]
    ty = y + h / 2 - len(lines) * 9 + 5
    text(tx, ty, title, 16.5, TXT, 600)
    for i, l in enumerate(lines):
        text(tx, ty + 20 + i * 18, l, 13, SUB)


def terminal(x, y, s):
    a(f'<g transform="translate({x},{y}) scale({s / 44})" fill="none" stroke="{TXT}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
      '<rect x="3" y="6" width="38" height="32" rx="5"/><path d="M11 17l6 5-6 5M21 29h10"/></g>')


def glyph(x, y, kind, color):
    g = f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    if kind == "globe":
        g += '<circle cx="22" cy="22" r="18"/><ellipse cx="22" cy="22" rx="8" ry="18"/><path d="M4 22h36M7 12h30M7 32h30"/>'
    else:
        g += '<rect x="7" y="8" width="30" height="21" rx="2"/><path d="M2 36h40l-4-7H6z"/>'
    a(g + "</g>")


def client(x, y, kind, title, sub, color):
    box(x, y, 220, 92, stroke=color)
    glyph(x + 16, y + 24, kind, color)
    text(x + 76, y + 42, title, 16.5, TXT, 600)
    text(x + 76, y + 63, sub, 13, SUB)


def arrow(d, color, label=None, lx=0, ly=0, dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.5" marker-end="url(#m-{color[1:]})"{ds}/>')
    if label:
        w = len(label) * 7.4 + 12
        a(f'<rect x="{lx - w / 2}" y="{ly - 14}" width="{w}" height="19" rx="5" fill="{BG}"/>')
        text(lx, ly, label, 12.5, color, 600, "middle")


a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
  'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Inter, Helvetica, Arial, sans-serif">')
a("<defs>" + "".join(
    f'<marker id="m-{c[1:]}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
    f'<path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for c in set(ACC.values())) + "</defs>")
a(f'<rect width="{W}" height="{H}" rx="20" fill="{BG}"/>')

text(40, 60, "Fintech platform", 32, TXT, 700)
text(306, 60, "· on-prem reference architecture (NDA, sanitized)", 19, SUB)
for i, (c, l) in enumerate([(ACC["pub"], "customer traffic"), (ACC["adm"], "admin access"),
                            (ACC["dmz"], "NAT / DMZ segment"), (ACC["int"], "internal network")]):
    x = 880 + i * 172
    a(f'<rect x="{x}" y="46" width="14" height="14" rx="3" fill="{c}"/>')
    text(x + 22, 58, l, 13, SUB)

text(40, 128, "CLIENTS", 13, SUB, 700)
text(300, 128, "EDGE", 13, SUB, 700)
client(40, 165, "globe", "Customers", "web + API", ACC["pub"])
client(40, 440, "laptop", "Engineers", "remote or office", ACC["adm"])
node(300, 155, 260, 112, "cloudflare", "Cloudflare", "DNS · CDN · WAF", "security alerts", ACC["pub"])
node(300, 430, 260, 112, "openvpn", "OpenVPN", "own client network", "no VMs in it", ACC["adm"])

# Cluster
box(590, 100, 970, 790, stroke="#484f58", fill="#0f141a", r=20, sw=2)
put_icon("vmware-esxi", 612, 116, 30)
text(652, 138, "VMware vSphere cluster", 18.5, TXT, 700)
text(884, 138, "4 ESXi hosts · vCenter · HA + vMotion · separate management network", 13.5, SUB)

# DMZ
box(614, 162, 290, 700, stroke=ACC["dmz"], fill="#14130d", r=16, dash="6 5")
text(630, 188, "NAT / DMZ SEGMENT", 12.5, ACC["dmz"], 700)
node(630, 205, 258, 96, "mikrotik", "MikroTik", "router · firewall", "VPN endpoint", ACC["dmz"])
node(630, 320, 258, 96, "nginx", "nginx edge proxy", "TLS · load balancing", "auth gate for dev/stage", ACC["pub"])
node(630, 435, 258, 96, "terminal", "SSH proxy", "single audited gateway", "to Linux VMs", ACC["adm"])
node(630, 550, 258, 96, "terminal", "RDP proxy", "single audited gateway", "to desktop VMs", ACC["adm"])
for i, l in enumerate(["The only way in or out.", "No direct route from outside", "to the internal network.", "",
                       "Admin sessions are logged", "and shipped to Loki."]):
    text(642, 690 + i * 20, l, 13, SUB)

# Internal
box(928, 162, 608, 700, stroke=ACC["int"], fill="#0d1520", r=16, dash="6 5")
c1, c2, nw, nh = 944, 1240, 280, 84
text(c1, 188, "PRODUCTION", 12.5, ACC["int"], 700)
node(c1, 200, nw, nh, "linux", "Backend API", "transactions · Vault secrets", accent=LINE)
node(c2, 200, nw, nh, "nginx", "Frontend", "customer web app", accent=LINE)
node(c1, 294, nw, nh, "postgresql", "PostgreSQL", "primary + sync replica", "replication lag watched", accent=LINE)
node(c2, 294, nw, nh, "redis", "Redis", "cache · sessions · queues", accent=LINE)
text(c1, 412, "DEV / STAGE · FULL-STACK MIRRORS OF PROD", 12.5, ACC["int"], 700)
node(c1, 424, nw, nh, "vmware", "Dev stack VM", "own backend, DB, Redis", accent=LINE)
node(c2, 424, nw, nh, "vmware", "Stage stack VM", "QA / UAT before release", accent=LINE)
text(c1, 542, "PLATFORM", 12.5, ACC["int"], 700)
node(c1, 554, nw, nh, "gitlab", "GitLab", "CI/CD · MR approvals", "runner on each host", accent=LINE)
node(c2, 554, nw, nh, "hashicorp-vault", "Vault", "policy per service", "tokens rotated monthly", accent=LINE)
node(c1, 648, nw, nh, "minio", "MinIO", "S3: backups, static files", accent=LINE)
node(c2, 648, nw, nh, "portainer", "Portainer", "quick test containers", accent=LINE)
node(c1, 742, 576, nh, ["grafana", "prometheus"], "Observability: Prometheus · Loki · Grafana",
     "node_exporter + promtail on every VM · separate Prometheus for nginx metrics", accent=ACC["obs"])

# Flows
arrow("M260 211 H296", ACC["pub"], "HTTPS", 278, 201)
arrow("M560 211 H596 Q606 211 606 223 V356 Q606 368 618 368 H626", ACC["pub"])
arrow("M888 368 H908 Q916 368 916 356 V254 Q916 242 928 242 H940", ACC["pub"])
arrow("M260 486 H296", ACC["adm"], "VPN", 278, 476)
arrow("M560 483 H626", ACC["adm"])
arrow("M888 466 H940", ACC["adm"])

# Bottom: outside the cluster
text(40, 930, "OUTSIDE THE CLUSTER", 13, SUB, 700)
node(40, 945, 270, 100, "veeam", "Veeam", "full-VM backup", "of the primary DB", ACC["dmz"])
node(326, 945, 270, 100, "grafana", "Grafana Cloud", "access analytics", "by country", ACC["obs"])
node(612, 945, 270, 100, "uptime-kuma", "Uptime Kuma", "independent", "uptime alerts", ACC["obs"])
box(906, 915, 654, 130, stroke=ACC["aws"], fill="#16120b", dash="6 5")
put_icon("aws", 926, 935, 40)
put_icon("teleport", 926, 990, 36)
text(986, 944, "LATER (2025–2026): NEW PRODUCTS ON AWS", 12.5, ACC["aws"], 700)
for i, l in enumerate(["Prod for each product in its own isolated AWS account",
                       "Teleport (Zero Trust access) · OPA policies · Trivy + Snyk in CI",
                       "This cluster kept dev/stage · MikroTik tunnel on-prem ↔ AWS"]):
    text(986, 970 + i * 22, l, 14, TXT if i == 0 else SUB)

text(W - 40, H - 12, "Sanitized: names, hosts and addresses removed", 12, "#6e7681", 400, "end")
a("</svg>")
(D / "architecture.svg").write_text("\n".join(out), encoding="utf-8")
print("ok")
