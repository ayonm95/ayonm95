#!/usr/bin/env python3
"""
Generates the on-chain themed README cards in assets/cards/.

  ledger-strip.svg   scrolling chain-status ticker under the header
  contract.svg       AyonMoitra.sol: the stack written as a Solidity contract
  block-*.svg        one "block explorer" card per project, hash-linked in a chain
  hire-tx.svg        pending hire() transaction awaiting a signature
  btn-*.svg          custom "sign with" buttons for the contact links
  divider.svg        hash-chain section divider

Run:  python3 scripts/generate_cards.py
No dependencies: Keccak-256 is implemented below so selectors and hashes are real.
"""
import os
import re
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "cards")
ICONS = os.path.join(ROOT, "assets", "icons")

MONO = "'SF Mono','JetBrains Mono',Menlo,Consolas,'Liberation Mono',monospace"
SANS = "ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,sans-serif"

BG = "#0a0e14"
PANEL = "#0f141c"
EDGE = "#212836"
DIM = "#8b949e"
WHITE = "#f0f6fc"
BLUE = "#58a6ff"
GREEN = "#3fb950"
VIOLET = "#a78bfa"
GOLD = "#d29922"
CYAN = "#38bdf8"
PINK = "#f472b6"
ORANGE = "#ff9e64"


# ---------------------------------------------------------------- keccak-256
_RC = [
    0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000,
    0x000000000000808B, 0x0000000080000001, 0x8000000080008081, 0x8000000000008009,
    0x000000000000008A, 0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
    0x000000008000808B, 0x800000000000008B, 0x8000000000008089, 0x8000000000008003,
    0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A,
    0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008,
]
_ROT = [[0, 36, 3, 41, 18], [1, 44, 10, 45, 2], [62, 6, 43, 15, 61],
        [28, 55, 25, 21, 56], [27, 20, 39, 8, 14]]
_M = (1 << 64) - 1


def _rol(x, n):
    return ((x << n) | (x >> (64 - n))) & _M if n else x


def _f(s):
    for rc in _RC:
        c = [s[x][0] ^ s[x][1] ^ s[x][2] ^ s[x][3] ^ s[x][4] for x in range(5)]
        d = [c[(x - 1) % 5] ^ _rol(c[(x + 1) % 5], 1) for x in range(5)]
        s = [[s[x][y] ^ d[x] for y in range(5)] for x in range(5)]
        b = [[0] * 5 for _ in range(5)]
        for x in range(5):
            for y in range(5):
                b[y][(2 * x + 3 * y) % 5] = _rol(s[x][y], _ROT[x][y])
        s = [[b[x][y] ^ ((~b[(x + 1) % 5][y]) & b[(x + 2) % 5][y]) for y in range(5)] for x in range(5)]
        s[0][0] ^= rc
    return s


def keccak256(data: bytes) -> str:
    rate = 136
    data = bytearray(data) + b"\x01"
    while len(data) % rate:
        data += b"\x00"
    data[-1] |= 0x80
    s = [[0] * 5 for _ in range(5)]
    for off in range(0, len(data), rate):
        blk = data[off:off + rate]
        for i in range(rate // 8):
            s[i % 5][i // 5] ^= int.from_bytes(blk[8 * i:8 * i + 8], "little")
        s = _f(s)
    out = b"".join(s[i % 5][i // 5].to_bytes(8, "little") for i in range(4))
    return out.hex()


assert keccak256(b"") == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"


def selector(sig: str) -> str:
    return "0x" + keccak256(sig.encode())[:8]


def short(h: str, a=6, b=4) -> str:
    h = h if h.startswith("0x") else "0x" + h
    return f"{h[:a + 2]}…{h[-b:]}"


# ---------------------------------------------------------------- helpers
def svg(w, h, body, style="", defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" fill="none">\n<defs>{defs}<style><![CDATA[{style}\n'
        "@media (prefers-reduced-motion: reduce){*{animation:none!important}}\n]]></style></defs>\n"
        f"{body}\n</svg>\n"
    )


def t(x, y, s, fill=WHITE, size=11, weight=400, font=MONO, anchor="start", cls="", extra=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{c}{extra}>{s}</text>')


def tspans(parts):
    return "".join(f'<tspan fill="{c}">{escape(s)}</tspan>' for s, c in parts)


def icon_inner(name, prefix):
    """Inline an existing icon's content (camo blocks external refs inside <img> SVGs)."""
    raw = open(os.path.join(ICONS, name)).read()
    inner = re.sub(r"^.*?<svg[^>]*>", "", raw, flags=re.S)
    inner = re.sub(r"</svg>\s*$", "", inner)
    ids = re.findall(r'id="([^"]+)"', inner)
    for i in ids:
        inner = inner.replace(f'id="{i}"', f'id="{prefix}{i}"').replace(f"#{i})", f"#{prefix}{i})")
    return inner


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write(content)
    print("wrote", name)


def window(w, h, title, right=""):
    return (
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{BG}" stroke="{EDGE}"/>'
        f'<path d="M0.5 12.5a12 12 0 0 1 12-12h{w - 25}a12 12 0 0 1 12 12v22h-{w - 1}z" fill="{PANEL}"/>'
        f'<line x1="1" y1="34.5" x2="{w - 1}" y2="34.5" stroke="{EDGE}"/>'
        f'<circle cx="20" cy="17.5" r="5.5" fill="#ff5f56"/><circle cx="38" cy="17.5" r="5.5" fill="#ffbd2e"/>'
        f'<circle cx="56" cy="17.5" r="5.5" fill="#27c93f"/>'
        + t(78, 21.5, title, DIM, 11, 600) + right
    )


# ---------------------------------------------------------------- 1. ledger strip
def ledger_strip():
    W, H = 800, 44
    items = [
        ("BLOCK", "#2026", BLUE),
        ("SEPOLIA", "0x3f8E34B3…01007Cc · verified", GREEN),
        ("HARDHAT", "89/89 passing", GREEN),
        ("POLYGON AMOY", "merkle payouts · GAAP ledger", VIOLET),
        ("SOLC", "^0.8.24", CYAN),
        ("SIG", "EIP-712 typed data", PINK),
        ("STATUS", "open to roles: smart contract · backend · SWE", GOLD),
        ("LOC", "Bengaluru, IN", BLUE),
    ]
    x = 0
    chunk = []
    for k, v, c in items:
        chunk.append(f'<g transform="translate({x},0)"><circle cx="4" cy="-4" r="3" fill="{c}" class="blink"/>'
                     + t(14, 0, escape(k), DIM, 10.5, 700, extra=' letter-spacing="1.2"')
                     + t(14 + len(k) * 7.6 + 8, 0, escape(v), c, 11, 600) + "</g>")
        x += 14 + len(k) * 7.6 + 8 + len(v) * 6.8 + 34
    period = x
    row = "".join(chunk)
    style = (f"@keyframes slide{{from{{transform:translateX(0)}}to{{transform:translateX(-{period:.0f}px)}}}}"
             ".track{animation:slide 38s linear infinite}"
             "@keyframes bl{0%,100%{opacity:1}50%{opacity:.25}}.blink{animation:bl 1.6s ease-in-out infinite}")
    defs = (f'<clipPath id="lc"><rect x="96" y="1" width="{W - 97}" height="{H - 2}"/></clipPath>'
            f'<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{BG}"/><stop offset=".06" stop-color="{BG}" stop-opacity="0"/>'
            f'<stop offset=".94" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>')
    body = (
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{BG}" stroke="{EDGE}"/>'
        f'<rect x="0.5" y="0.5" width="96" height="{H - 1}" rx="10" fill="{PANEL}"/>'
        f'<line x1="96.5" y1="1" x2="96.5" y2="{H - 1}" stroke="{EDGE}"/>'
        f'<circle cx="18" cy="22" r="4" fill="{GREEN}" class="blink"/>'
        + t(28, 26, "MAINLOG", WHITE, 10.5, 800, extra=' letter-spacing="1.5"')
        + f'<g clip-path="url(#lc)"><g class="track" transform="translate(0,0)">'
        f'<g transform="translate(112,26)">{row}</g><g transform="translate({112 + period:.0f},26)">{row}</g></g></g>'
        f'<rect x="96" y="1" width="{W - 97}" height="{H - 2}" fill="url(#fade)"/>'
    )
    write("ledger-strip.svg", svg(W, H, body, style, defs))


# ---------------------------------------------------------------- 2. contract
def contract():
    KW, TY, ST, CM, FN, NUM, PU, P = PINK, CYAN, "#a5d6ff", "#6e7681", BLUE, ORANGE, VIOLET, WHITE

    def arr(name, vals):
        q = [("    ", P), ("string", TY), ("[] ", P), ("public ", KW), (f"{name:<8}", WHITE), ("= [", P)]
        for i, v in enumerate(vals):
            q.append((f'"{v}"', ST))
            if i < len(vals) - 1:
                q.append((", ", P))
        q.append(("];", P))
        return q

    hire_sig = "hire(bytes32)"
    lines = [
        [("// SPDX-License-Identifier: MIT", CM)],
        [("pragma ", KW), ("solidity ", P), ("^0.8.24", NUM), (";", P)],
        [],
        [("/// @title  ", CM), ("Ayon Moitra", GREEN), (" · backend & smart-contract engineer", CM)],
        [("/// @notice ", CM), ("Bengaluru, IN · shipping on Sepolia & Amoy", CM)],
        [("contract ", KW), ("AyonMoitra ", GOLD), ("is ", KW), ("Engineer", TY), (", ", P), ("Builder ", TY), ("{", P)],
        arr("web3", ["Solidity", "Hardhat", "Ethers.js", "EIP-712", "Merkle proofs"]),
        arr("backend", ["Java", "TypeScript", "Node.js", "PostgreSQL", "MongoDB", "Python"]),
        arr("systems", ["Swift 5.9", "SwiftUI", "IOKit", "AppleSMC"]),
        arr("mobile", ["Flutter", "Dart", "Firebase", "Firestore"]),
        arr("ai", ["Agentic swarms", "Groq 120B CoT", "Vector stores"]),
        arr("devops", ["Docker", "GitHub Actions", "Google Cloud"]),
        [],
        [("    ", P), ("Degree", TY), ("[", P), ("3", NUM), ("] ", P), ("public ", KW), ("education ", WHITE), ("= [", P)],
        [("        ", P), ("Degree", TY), ("(", P), ('"MSc CSA"', ST), (", ", P), ('"Christ University"', ST), (", ", P), ("IN_PROGRESS", PU), ("),", P)],
        [("        ", P), ("Degree", TY), ("(", P), ('"MCA"    ', ST), (", ", P), ('"Amity University" ', ST), (", ", P), ("IN_PROGRESS", PU), ("),", P)],
        [("        ", P), ("Degree", TY), ("(", P), ('"BCA"    ', ST), (", ", P), ('"Christ University"', ST), (", ", P), ("2024", NUM), (")", P)],
        [("    ];", P)],
        [],
        [("    ", P), ("function ", KW), ("hire", FN), ("(", P), ("bytes32 ", TY), ("role", WHITE), (") ", P),
         ("external ", KW), ("returns ", KW), ("(", P), ("bool", TY), (") {", P)],
        [("        ", P), ("require", FN), ("(", P), ("role ", WHITE), ("!= ", KW), ("bytes32", TY), ("(", P), ("0", NUM),
         ("), ", P), ('"tell me the problem first"', ST), (");", P)],
        [("        ", P), ("emit ", KW), ("Handshake", GOLD), ("(", P), ("msg", PU), (".", P), ("sender", WHITE), (", ", P),
         ("role", WHITE), (");", P)],
        [("        ", P), ("return ", KW), ("true", NUM), (";", P)],
        [("    }", P)],
        [("}", P)],
    ]
    W = 800
    LH = 17.2
    top = 56
    H = int(top + len(lines) * LH + 62)
    code_x = 52
    body = window(W, H, "AyonMoitra.sol — ~/mesh/contracts",
                  f'<rect x="{W - 150}" y="9" width="134" height="18" rx="9" fill="#101923" stroke="#238636"/>'
                  + t(W - 83, 21.5, "solc ^0.8.24 · ok", GREEN, 9.5, 700, anchor="middle"))
    style = (".ln{opacity:0;animation:in .35s ease-out forwards}"
             "@keyframes in{from{opacity:0;transform:translateX(-6px)}to{opacity:1;transform:none}}"
             "@keyframes cur{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:cur 1s step-end infinite}"
             "@keyframes scan{0%{transform:translateY(0);opacity:0}5%{opacity:.5}95%{opacity:.5}100%{transform:translateY(" + str(H - 100) + "px);opacity:0}}"
             ".scan{animation:scan 5.5s ease-in-out 1 forwards;animation-delay:.2s}")
    body += f'<rect x="1" y="35" width="38" height="{H - 36 - 40}" fill="#0c1118"/>'
    body += f'<line x1="39.5" y1="35" x2="39.5" y2="{H - 41}" stroke="{EDGE}"/>'
    for i, parts in enumerate(lines):
        y = top + i * LH
        delay = 0.12 + i * 0.11
        g = f'<g class="ln" style="animation-delay:{delay:.2f}s">'
        g += t(30, y, str(i + 1), "#3d4654", 10.5, anchor="end")
        if parts:
            g += t(code_x, y, tspans(parts), size=11.6, extra=' xml:space="preserve"')
        g += "</g>"
        body += g
    # highlight the hire() function block
    hi = next(i for i, l in enumerate(lines) if len(l) > 1 and l[1][0] == "function ")
    body += (f'<rect x="41" y="{top + hi * LH - 12.5}" width="{W - 42}" height="{LH * 5}" fill="{GOLD}" opacity="0.05"/>'
             f'<rect x="41" y="{top + hi * LH - 12.5}" width="2" height="{LH * 5}" fill="{GOLD}" opacity="0.8"/>')
    body += f'<rect x="41" y="40" width="{W - 42}" height="2" fill="{CYAN}" class="scan" opacity="0"/>'
    # footer: compile output
    fy = H - 40
    body += f'<line x1="1" y1="{fy + 0.5}" x2="{W - 1}" y2="{fy + 0.5}" stroke="{EDGE}"/>'
    body += f'<path d="M1 {fy + 1}h{W - 2}v{39 - 12}a11 11 0 0 1-11 11H12a11 11 0 0 1-11-11z" fill="{PANEL}"/>'
    sel = selector(hire_sig)
    bc = "0x" + keccak256(b"AyonMoitra.sol")[:14]
    foot = tspans([("✔ compiled ", GREEN), ("· ", DIM), ("selector ", DIM), (f"{hire_sig} → {sel}", GOLD),
                   ("  · ", DIM), ("event ", DIM), ("Handshake(address,bytes32)", PU), ("  · ", DIM), ("bytecode ", DIM),
                   (f"{bc}…", CYAN)])
    body += f'<g class="ln" style="animation-delay:{0.12 + len(lines) * 0.11 + .2:.2f}s">' + t(20, fy + 24, foot, size=10.6, extra=' xml:space="preserve"') + "</g>"
    body += f'<rect x="{W - 26}" y="{fy + 14}" width="7" height="13" fill="{GREEN}" class="cur"/>'
    write("contract.svg", svg(W, H, body, style))
    return sel


# ---------------------------------------------------------------- 3. project blocks
PROJECTS = [
    # name, repo, icon, accent, tagline (2 lines), stack, metric label, metric
    ("FitMe", "fitme-mobile-app", "fitness-pulse.svg", PINK,
     ["Health & workout tracker with live sync."],
     "Flutter · Dart · Firebase", "auth", "Firebase Auth"),
    ("Student ERP", "student-erp", "student-cap.svg", CYAN,
     ["Academic ERP with role-based portals."],
     "Node.js · Express · MongoDB · React", "auth", "JWT · RBAC"),
    ("Nightowler", "nightowler", "night-owl.svg", GOLD,
     ["Keeps AI agents alive with the lid closed."],
     "Swift 5.9 · SwiftUI · IOKit · AppleSMC", "kernel", "IOKit · zero-sleep"),
    ("QuizGenius", "quizgenius-extension", "lightning-ai.svg", ORANGE,
     ["Reasons through MCQs on Moodle LMS."],
     "JavaScript · Manifest V3 · Groq API", "model", "Groq 120B CoT"),
    ("Sonder", "sonder-web3-fintech", "music-wave.svg", VIOLET,
     ["Royalty engine with GAAP ledger and Merkle payouts."],
     "TypeScript · Merkle Trees · Polygon Amoy", "sig", "EIP-712 · Merkle"),
    ("PharmaTree", "pharmatree", "pharma-capsule.svg", GREEN,
     ["Pharma supply chain with QR anti-counterfeit."],
     "Solidity · Hardhat · Next.js · EVM", "tests", "89/89 tests passing"),
]


def blocks():
    W, H = 400, 150
    out = []
    for n, (name, repo, ic, acc, tag, stack, mk, mv) in enumerate(PROJECTS, start=1):
        style = ("@keyframes shine{from{stroke-dashoffset:520}to{stroke-dashoffset:-120}}"
                 ".shine{stroke-dasharray:90 430;animation:shine 4.5s linear infinite}"
                 "@keyframes glow{0%,100%{opacity:.45}50%{opacity:1}}.glow{animation:glow 3s ease-in-out infinite}"
                 "@keyframes dash{to{stroke-dashoffset:-20}}.link{animation:dash 1.2s linear infinite}")
        defs = (f'<linearGradient id="gb" x1="0" y1="0" x2="1" y2="1">'
                f'<stop offset="0" stop-color="{acc}"/><stop offset=".55" stop-color="{VIOLET}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>'
                f'<linearGradient id="gf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{acc}" stop-opacity=".22"/>'
                f'<stop offset=".6" stop-color="{VIOLET}" stop-opacity=".06"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
                f'<linearGradient id="gc" x1="0" x2="1"><stop offset="0" stop-color="{acc}" stop-opacity=".35"/>'
                f'<stop offset="1" stop-color="{acc}" stop-opacity=".9"/></linearGradient>'
                f'<clipPath id="cp"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14"/></clipPath>'
                f'<radialGradient id="gr" cx="1" cy="0" r="1"><stop offset="0" stop-color="{acc}" stop-opacity=".35"/>'
                f'<stop offset="1" stop-color="{acc}" stop-opacity="0"/></radialGradient>')
        b = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{BG}"/>'
             f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="url(#gf)"/>'
             f'<g clip-path="url(#cp)"><circle cx="{W - 30}" cy="20" r="110" fill="url(#gr)"/></g>'
             f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" stroke="url(#gb)" stroke-opacity=".45" stroke-width="1.5" class="glow"/>'
             f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" stroke="#ffffff" stroke-opacity=".8" stroke-width="1.5" class="shine"/>')
        head = "HEAD" if n == len(PROJECTS) else "finalized"
        b += t(20, 30, tspans([("BLOCK ", DIM), (f"#{n:06d}", acc)]), size=10, weight=700, extra=' letter-spacing="1.2"')
        pw = 16 + len(head) * 6.4
        b += (f'<rect x="{W - 20 - pw}" y="16" width="{pw}" height="18" rx="9" fill="{acc}" fill-opacity=".12" stroke="{acc}" stroke-opacity=".6"/>'
              + t(W - 20 - pw / 2, 28.5, head, acc, 9, 700, anchor="middle"))
        b += f'<svg x="18" y="44" width="36" height="36" viewBox="0 0 32 32" overflow="visible">{icon_inner(ic, f"b{n}")}</svg>'
        b += t(64, 63, escape(name), WHITE, 18, 800, SANS)
        b += t(64, 78, escape(stack), DIM, 10)
        b += t(20, 104, escape(tag[0]), "#c9d1d9", 12, 400, SANS)
        # metric chip with gradient fill
        cw = 18 + len(mv) * 6.2
        b += (f'<rect x="20" y="{H - 34}" width="{cw:.0f}" height="20" rx="10" fill="url(#gc)" fill-opacity=".18" stroke="{acc}" stroke-opacity=".5"/>'
              + t(20 + cw / 2, H - 20, escape(mv), acc, 10.5, 700, anchor="middle"))
        b += (f'<line x1="0" y1="{H / 2}" x2="8" y2="{H / 2}" stroke="{acc}" stroke-width="2" stroke-dasharray="4 6" class="link"/>'
              f'<line x1="{W - 8}" y1="{H / 2}" x2="{W}" y2="{H / 2}" stroke="{acc}" stroke-width="2" stroke-dasharray="4 6" class="link"/>')
        fname = f"block-{repo}.svg"
        write(fname, svg(W, H, b, style, defs))
        out.append((name, repo, fname))
    return out


# ---------------------------------------------------------------- 4. hire tx
def hire_tx(sel):
    W, H = 800, 238
    style = ("@keyframes c{0%{width:0}85%,100%{width:" + str(W - 64) + "px}}.prog{animation:c 6s cubic-bezier(.4,.1,.2,1) infinite}"
             "@keyframes p{0%,100%{opacity:1}50%{opacity:.3}}.pulse{animation:p 1.3s ease-in-out infinite}"
             "@keyframes spin{to{transform:rotate(360deg)}}.spin{transform-box:fill-box;transform-origin:center;animation:spin 1.2s linear infinite}")
    defs = (f'<linearGradient id="pg" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="{VIOLET}"/>'
            f'<stop offset="1" stop-color="{GREEN}"/></linearGradient>')
    b = window(W, H, "mempool · tx 0x" + keccak256(b"hire ayonm95")[:12] + "…",
               t(W - 110, 21.5, "awaiting signature", GOLD, 10, 700, anchor="end", cls="pulse"))
    b += (f'<circle cx="{W - 99}" cy="17.5" r="5" stroke="{GOLD}" stroke-width="2" stroke-dasharray="22 10" stroke-linecap="round" fill="none" '
          f'class="spin"/>')
    rows = [
        ("from", [("0xYOU", WHITE), ("  // recruiter · founder · eng manager", "#6e7681")]),
        ("to", [("AyonMoitra.sol", GOLD), ("  @ github.com/ayonm95", "#6e7681")]),
        ("input", [(f"{sel} ", GOLD), ("hire(", BLUE), ("bytes32 ", CYAN), ("role", WHITE), (")", BLUE)]),
        ("role", [('"SMART_CONTRACT_ENGINEER"', "#a5d6ff"), (" | ", DIM), ('"BACKEND_ENGINEER"', "#a5d6ff"), (" | ", DIM), ('"SWE"', "#a5d6ff")]),
        ("where", [("Bengaluru · remote · hybrid", WHITE)]),
        ("value", [("a hard problem worth solving", GREEN)]),
    ]
    for i, (k, parts) in enumerate(rows):
        y = 64 + i * 21
        b += t(32, y, k, DIM, 11.5) + t(110, y, tspans(parts), size=11.8, weight=500, extra=' xml:space="preserve"')
    # confirmations
    y0 = H - 46
    b += t(32, y0, tspans([("confirmations ", DIM), ("0 → 12", WHITE), ("   · signing happens below ↓", "#6e7681")]), size=10.5, extra=' xml:space="preserve"')
    b += f'<rect x="32" y="{y0 + 12}" width="{W - 64}" height="6" rx="3" fill="#161b22"/>'
    b += f'<rect x="32" y="{y0 + 12}" width="{W - 64}" height="6" rx="3" fill="url(#pg)" class="prog"/>'
    for i in range(13):
        x = 32 + (W - 64) * i / 12
        b += f'<line x1="{x:.1f}" y1="{y0 + 10}" x2="{x:.1f}" y2="{y0 + 20}" stroke="{BG}" stroke-width="2"/>'
    write("hire-tx.svg", svg(W, H, b, style, defs))


# ---------------------------------------------------------------- 5. buttons
def buttons():
    specs = [
        ("btn-linkedin.svg", "sign with linkedin", "in/ayon-moitra", "#0A66C2"),
        ("btn-email.svg", "sign with email", "ayonmoitra57@gmail.com", "#EA4335"),
        ("btn-github.svg", "inspect on github", "ayonm95", "#c9d1d9"),
    ]
    W, H = 244, 54
    for fn, verb, handle, c in specs:
        style = "@keyframes sh{0%{transform:translateX(-120px)}60%,100%{transform:translateX(" + str(W + 40) + "px)}}.sh{animation:sh 3.6s ease-in-out infinite}"
        defs = (f'<linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                f'<stop offset=".5" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                f'<clipPath id="k"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10"/></clipPath>')
        size = 11.4 if len(handle) > 16 else 13
        b = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{BG}" stroke="{c}" stroke-opacity=".7"/>'
             f'<rect x="0.5" y="0.5" width="5" height="{H - 1}" rx="2" fill="{c}"/>'
             + t(20, 21, escape(verb.upper()), DIM, 9, 700, extra=' letter-spacing="1.3"')
             + t(W - 16, 21, "→", c, 14, 700, anchor="end")
             + t(20, 40, escape(handle), WHITE, size, 800)
             + f'<g clip-path="url(#k)"><rect x="0" y="0" width="80" height="{H}" fill="url(#s)" class="sh"/></g>')
        write(fn, svg(W, H, b, style, defs))


# ---------------------------------------------------------------- 6. divider
def divider():
    W, H = 800, 28
    n = 15
    gap = (W - 40) / (n - 1)
    b = f'<line x1="20" y1="14" x2="{W - 20}" y2="14" stroke="{EDGE}" stroke-width="1.5"/>'
    for i in range(n):
        x = 20 + i * gap
        b += f'<rect x="{x - 5:.1f}" y="9" width="10" height="10" rx="2" fill="{BG}" stroke="#30363d" stroke-width="1.5"/>'
    b += (f'<g class="pk"><rect x="-15" y="9" width="10" height="10" rx="2" fill="{CYAN}"/>'
          f'<rect x="-60" y="13" width="45" height="2" fill="url(#tr)"/></g>')
    style = "@keyframes go{from{transform:translateX(15px)}to{transform:translateX(" + str(W + 60) + "px)}}.pk{animation:go 7s linear infinite}"
    defs = f'<linearGradient id="tr" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>'
    write("divider.svg", svg(W, H, b, style, defs))


if __name__ == "__main__":
    ledger_strip()
    sel = contract()
    blocks()
    hire_tx(sel)
    buttons()
    divider()
