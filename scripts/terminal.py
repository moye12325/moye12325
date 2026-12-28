"""Generate the profile's script-free terminal panels (Python standard library)."""
from math import hypot
from pathlib import Path


def panel(title, height, css, content):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {height}" width="1000" height="{height*5//4}" role="img">
<title>{title}</title>
<defs>
 <linearGradient id="ice" x2="1" y2="0.3"><stop stop-color="#4e8cff"/><stop offset="1" stop-color="#58f5ff"/></linearGradient>
 <radialGradient id="glow"><stop stop-color="#1354ad" stop-opacity=".37"/><stop offset="1" stop-color="#0a245c" stop-opacity="0"/></radialGradient>
 <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#213659" opacity=".45"/><circle r="1.5" fill="#305887"/></pattern>
</defs>
<style>
text {{font-family:'SFMono-Regular',Consolas,'Liberation Mono',monospace}}
{css}
@media (prefers-reduced-motion: reduce) {{* {{ animation: none !important }} }}
</style>
<rect x="1" y="1" width="798" height="{height-2}" rx="16" fill="#060d1a" stroke="#253c5c" stroke-width="2"/>
<g fill="#dceeff">{content}</g>
</svg>
'''


def text(x, y, size, value, color='#dceeff', attrs=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {attrs}>{value}</text>'


# A little terminal cat. Each column is a monospace cell; the eyes move separately.
CAT = [
    '   /+                   +\\   ',
    '   /##+               +##\\   ',
    '  /#==##+           +##==#\\  ',
    '  /#:.=###+++++++++###=.:#\\  ',
    '  |#:.=###############=.:#|  ',
    '  |#######################|  ',
    ' /######+++++++++++++######\\ ',
    ' +####/               \\####+ ',
    '[+###|                 |###+]',
    '[+###|                 |###+]',
    '[+###|                 |###+]',
    ' +####\\     +. .+     /####+ ',
    '  +####+++++++=+++++++####+  ',
    '   =+###################+=   ',
    '     :=+#############+=:     ',
    '        +===========+        ',
    '       +###[  &gt;_  ]###+      ',
    '      /###=+=====+=###\\      ',
]
LETTERS = [
    ['10001','11011','10101','10101','10001','10001','10001'],
    ['01110','10001','10001','10001','10001','10001','01110'],
    ['10001','10001','10001','01010','00100','00100','00100'],
    ['11111','10000','10000','11110','10000','10000','11111'],
]


def boot():
    css = '''
@keyframes scan {0%,100%{transform:translateY(0);opacity:0} 12%,75%{opacity:1} 90%{transform:translateY(236px);opacity:0}}
@keyframes blink {0%,45%,51%,100%{transform:scaleY(1)} 48%{transform:scaleY(.08)}}
@keyframes drift {0%,100%{transform:translateY(3px)} 50%{transform:translateY(-5px)}}
@keyframes pulse {50%{opacity:.16}}
@keyframes type {0%,4%,98%,100%{transform:scaleX(0)} 27%,93%{transform:scaleX(1)}}
@keyframes caret {0%,4%,98%,100%{transform:translateX(0)} 27%,93%{transform:translateX(214px)}}
@keyframes cycle {0%,29%{opacity:1;transform:translateY(0)} 32%,96%{opacity:0;transform:translateY(-4px)} 97%{opacity:0;transform:translateY(4px)} 100%{opacity:1;transform:translateY(0)}}
.caret {transform:translateX(214px);animation:caret 9s steps(13,end) infinite,pulse 1s steps(2,end) infinite}
.typing {transform-origin:342px 0;animation:type 9s steps(13,end) infinite}
.eyes {transform-origin:140px 180px;animation:blink 3.2s linear infinite}
.cat {animation:drift 4s ease-in-out infinite}
.scan {animation:scan 3.6s linear infinite}
.cursor {animation:pulse 1s steps(2,end) infinite}
.focus {animation:cycle 9s linear infinite}
'''
    body = ['''<defs><clipPath id="input"><rect class="typing" x="342" y="246" width="214" height="35"/></clipPath></defs>
<path fill="#101d30" d="M2 46V16Q2 2 16 2H784Q798 2 798 16V46Z"/>
<circle cx="25" cy="24" r="6" fill="#ff6d83"/><circle cx="46" cy="24" r="6" fill="#ffcf66"/><circle cx="67" cy="24" r="6" fill="#42e49a"/>
<rect x="3" y="47" width="794" height="296" rx="12" fill="url(#grid)"/>
<ellipse cx="136" cy="191" rx="200" ry="196" fill="url(#glow)"/>
<path d="M23 83V65H41M239 65H257V83M23 294V312H41M239 312H257V294" fill="none" stroke="#4485ef" stroke-width="2"/>
<circle class="cursor" cx="679" cy="23" r="5" fill="#4cf4b2"/>''',
            text(400, 31, 20, 'moye@github : ~', '#a4bedf', 'text-anchor="middle"'),
            text(694, 30, 18, 'MOYE OS', '#57f3af'), '<g class="cat">']
    for i, row in enumerate(CAT):
        body.append(text(24, 90 + i*12, 14, row, 'url(#ice)',
                         'xml:space="preserve" textLength="232" lengthAdjust="spacingAndGlyphs" font-weight="bold"'))
    body.append('''<g class="eyes" fill="#65ffff"><rect x="100" y="169" width="14" height="23" rx="5"/><rect x="166" y="169" width="14" height="23" rx="5"/></g></g>
<g class="scan"><path stroke="#55ecef" d="M31 76H252"/><rect x="31" y="76" width="221" height="5" fill="#50faff" opacity=".12"/></g>''')
    body.extend([text(303, 91, 26, '$', '#52efb3'), text(342, 91, 26, 'whoami'),
                 text(486, 91, 26, '@moye12325', '#8aa9d1'), '<path fill="url(#ice)" d="'])
    for k, letter in enumerate(LETTERS):
        for j, row in enumerate(letter):
            for i, cell in enumerate(row):
                if cell == '1':
                    body.append(f'M{305+17*(6*k+i)} {112+17*j}h15v15h-15Z')
    body.append('''"/><rect class="cursor" x="711" y="214" width="49" height="15" fill="#58efff"/>''')
    body.extend([text(303, 274, 26, '$', '#52efb3'), text(342, 274, 26, 'cat focus.txt',
                 attrs='clip-path="url(#input)" textLength="213" lengthAdjust="spacingAndGlyphs"')])
    body.append('<rect class="caret" x="344" y="253" width="3" height="26" fill="#52efb3"/>')
    for i, focus in enumerate(['AI agents + dev tools', 'Desktop apps + RAW', 'Vision + photography']):
        body.append(text(304, 317, 32, focus, '#67dfff',
                         f'class="focus" opacity="{int(not i)}" style="animation-delay:-{[0,6,3][i]}s"'))
    return panel('Moye OS · @moye12325 · AI, desktop apps and photography', 348, css, '\n'.join(body))


R, FLOOR = 41, 238
# Short labels stay upright, even on impact. Start in two rows with different velocities.
TOOLS = [('Py', '#ffd866'), ('TS', '#56bcff'), ('C#', '#c28bff'), ('Java', '#ff9575'),
         ('Git', '#ff766b'), ('CV', '#52edb5'), ('Rust', '#efb68a'), ('MCP', '#7eeaff'), ('AI', '#a1baff')]


def frames():
    balls = [[61 + 84*i, 56 + 89*(i % 2), vx, 0.0]
             for i, vx in enumerate([80, -40, -34, 52, -30, 70, 27, -126, 55])]
    dt = 1/60
    for step in range(241):
        if not step % 4:
            yield [(round(x, 1), round(y, 1)) for x, y, _, _ in balls]
        for b in balls:
            b[3] += 510*dt
            b[0] += b[2]*dt
            b[1] += b[3]*dt
        # Equal-mass normal impulses; multiple passes resolve clusters by the walls.
        for _ in range(6):
            for i, a in enumerate(balls):
                for b in balls[:i]:
                    dx, dy = a[0]-b[0], a[1]-b[1]
                    d = hypot(dx, dy)
                    if d >= 2*R:
                        continue
                    nx, ny = dx/d, dy/d
                    speed = (a[2]-b[2])*nx + (a[3]-b[3])*ny
                    for axis, normal in enumerate((nx, ny)):
                        offset = (R-d/2)*normal
                        kick = min(0, speed)*.93*normal
                        a[axis] += offset
                        b[axis] -= offset
                        a[axis+2] -= kick
                        b[axis+2] += kick
                for axis, limit in enumerate((800, FLOOR)):
                    if not R <= a[axis] <= limit-R:
                        a[axis] = max(R, min(a[axis], limit-R))
                        a[axis+2] *= -.88


def skills():
    css, body = [], ['''<rect x="2" y="2" width="796" height="244" rx="14" fill="url(#grid)"/>
<ellipse cx="400" cy="232" rx="490" ry="180" fill="url(#glow)"/>
<path stroke="#356fc5" stroke-dasharray="1 7" d="M24 239H776"/>''']
    for i, ((label, color), track) in enumerate(zip(TOOLS, zip(*frames()))):
        coords = [f'translate({x}px,{y}px)' for x, y in track]
        steps = ''.join(f'{j*100/(len(track)-1):.2f}%{{transform:{point}}}' for j, point in enumerate(coords))
        css.append(f'@keyframes t{i}{{{steps}}}\n.t{i}{{transform:{coords[0]};animation:t{i} 4s linear infinite alternate}}')
        body.append(f'''<g class="t{i}"><circle r="39" fill="#0b182c" stroke="{color}" stroke-width="1.5"/>
<circle r="34" stroke="{color}" fill="{color}" fill-opacity=".09" stroke-opacity=".38" stroke-dasharray="2 5"/>
<path d="M-26 -21Q-17 -33 -2 -33" fill="none" stroke="{color}" opacity=".75" stroke-width="2.5" stroke-linecap="round"/>
<path d="M-13 30Q5 37 19 27" fill="none" stroke="{color}" opacity=".28" stroke-width="3"/>''')
        body.append(text(0, 9, 32 if len(label) < 3 else 25, label, color, 'text-anchor="middle" font-weight="bold"') + '</g>')
    return panel('Python, TypeScript, C#, Java, Git, OpenCV, Rust, MCP, AI', 248, '\n'.join(css), '\n'.join(body))


def chart(starts, values, prs, repos):
    css = '''@keyframes land {
 0%,100%{transform:translateY(-94px);opacity:0} 3%{opacity:.8}
 12%,21%,93%{transform:translateY(0);opacity:1} 16%{transform:translateY(-8px);opacity:1}
 98%{transform:translateY(0);opacity:0}}
.tile {animation:land 7s ease-in infinite backwards}'''
    body = ['''<ellipse cx="386" cy="139" rx="480" ry="180" fill="url(#glow)"/>
<path d="M267 22V88M533 22V88M22 108H778M22 256H778" stroke="#28466a"/>
<defs><clipPath id="plot"><rect x="20" y="148" width="760" height="108"/></clipPath></defs>''']
    for x, value, name in [(134, sum(values), 'Commits'), (400, prs, 'Pull requests'), (666, repos, 'Repositories')]:
        body.append(text(x, 57, 45, f'{value:,}', '#72eaff', 'text-anchor="middle" font-weight="bold"'))
        body.append(text(x, 89, 23, name, '#bbd3f2', 'text-anchor="middle"'))
    peak = max(1, max(values))
    for i, (start, n) in enumerate(zip(starts, values)):
        x = 59 + 62*i
        height = max(3, round(98*n/peak)) if n else 0
        color = '#50f4aa' if i == 11 else '#489aff'
        body.append(f'<g clip-path="url(#plot)"><title>{start:%Y-%m}: {n}</title>')
        if n:
            # Keep the actual column height readable even as tiles lift and fall.
            body.append(f'<rect class="guide" x="{x-20}" y="{253-height}" width="40" '
                        f'height="{height}" fill="{color}" opacity=".19"/>')
        for j in range(0, height, 10):
            h = min(8, height-j)
            body.append(f'<rect class="tile" x="{x-20}" y="{253-j-h}" width="40" height="{h}" rx="1" '
                        f'fill="{color}" style="animation-delay:{i*.1+j*.008:.2f}s"/>')
        body.append('</g>')
        body.append(text(x, 137, 23, n, '#e8f4ff' if n else '#7190b5', 'text-anchor="middle"'))
        body.append(text(x, 285, 24, f'{start:%m}', color if i == 11 else '#9cb6d7', 'text-anchor="middle"'))
    return panel('Public contributions · monthly commits', 300, css, '\n'.join(body))


def assets():
    return {'boot.svg': boot(), 'skills.svg': skills()}


if __name__ == '__main__':
    for name, svg in assets().items():
        (Path(__file__).resolve().parents[1] / 'assets' / name).write_text(svg, encoding='utf8', newline='\n')
