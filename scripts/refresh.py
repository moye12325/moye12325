"""Refresh the public sections of Moye's GitHub profile. Python 3.11+, gh CLI."""
import html
import json
import re
import subprocess
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
USER = 'moye12325'
CST = timezone(timedelta(hours=8))
DAILY = re.compile(r'AI\s*日报', re.I)


def gh(endpoint, query=None):
    args = ['gh', 'api', endpoint]
    if query:
        args += ['-f', f'query={query}']
    data = json.loads(subprocess.check_output(args, timeout=60))
    if data.get('errors') or data.get('incomplete_results'):
        raise ValueError('Incomplete GitHub response')
    return data


def label(text):
    # Never treat commit messages or feed titles as Markdown, mentions or HTML.
    text = ' '.join(text.split())
    if len(text) > 86:
        text = text[:85] + '…'
    return re.sub(r'[\\`*_{}\[\]@|~#]', lambda m: f'&#{ord(m[0])};', html.escape(text))


def commits(items):
    rows, seen, counts = [], set(), Counter()
    for item in items:
        author, repo = item.get('author') or {}, item['repository']
        name = repo['full_name']
        if (repo.get('private') is not False or author.get('type') != 'User'
                or author.get('login', '').lower() != USER or len(item['parents']) > 1
                or name.lower() == f'{USER}/{USER}' or counts[name] >= 2
                or not re.fullmatch(r'[\w.-]+/[\w.-]+', name)
                or not re.fullmatch('[0-9a-f]{40}', item['sha'])):
            continue
        info = item['commit']
        title = info['message'].partition('\n')[0].strip()
        if DAILY.search(title) or re.match(r'^(merge\b|chore\(deps\))', title, re.I):
            continue
        title = re.sub(r'\s+\(#\d+\)$', '', title)
        title = re.sub(r'^(fix|feat|style|refactor|docs|test|chore|ci)(\([^)]*\))?!?:\s*', '', title)
        if not title or (name, title) in seen:
            continue
        seen.add((name, title))
        counts[name] += 1
        day = datetime.fromisoformat(info['author']['date']).astimezone(CST)
        short = name.split('/')[1]
        if short == USER + '.github.io':
            short = 'Blog'
        url = f"https://github.com/{name}/commit/{item['sha']}"
        rows.append(f'- `{day:%m-%d}` **[{label(short)}]({url})** · {label(title)}')
        if len(rows) == 6:
            break
    return '\n'.join(rows)


def months(today):
    start = today.replace(day=1)
    values = [start]
    for _ in range(11):
        start = (start - timedelta(days=1)).replace(day=1)
        values.append(start)
    return values[::-1]


def contributions(starts, now):
    # Use the same UTC+8 boundaries for the chart, the activity list and the RSS.
    bounds = [datetime.combine(d, datetime.min.time(), CST) for d in starts]
    bounds.append(now + timedelta(seconds=1))
    fields = []
    for i, (start, end) in enumerate(zip(bounds, bounds[1:])):
        first = start.isoformat(timespec='seconds')
        last = (end - timedelta(seconds=1)).isoformat(timespec='seconds')
        fields.append(f'''m{i}: contributionsCollection(from:"{first}",to:"{last}") {{
          commits: commitContributionsByRepository(maxRepositories:100) {{
            repository {{ nameWithOwner visibility }} contributions {{ totalCount }} }}
          prs: pullRequestContributionsByRepository(maxRepositories:100) {{
            repository {{ nameWithOwner visibility }} contributions {{ totalCount }} }}
        }}''')
    data = gh('graphql', 'query {user(login:"' + USER + '"){' + '\n'.join(fields) + '}}')
    return totals([data['data']['user'][f'm{i}'] for i in range(len(starts))])


def totals(series):
    repos, monthly, prs = set(), [], 0
    for month in series:
        counts = Counter()
        for kind in ['commits', 'prs']:
            if len(month[kind]) >= 100:
                raise ValueError('Repository limit reached; check for truncation')
            for row in month[kind]:
                repo = row['repository']
                if repo['visibility'] == 'PUBLIC':
                    repos.add(repo['nameWithOwner'])
                    counts[kind] += row['contributions']['totalCount']
        monthly.append(counts['commits'])
        prs += counts['prs']
    if not repos:
        raise ValueError('Missing public contribution data')
    return monthly, prs, len(repos)


def posts(xml):
    rows = {}
    for item in ET.fromstring(xml).findall('./channel/item'):
        title = item.findtext('title', '').strip()
        url = item.findtext('link', '').strip()
        if not title or DAILY.search(title) or not re.fullmatch(
                r'https://www\.kanes\.top/\d{4}/\d\d/\d\d/[^\s?#]+/', url):
            continue
        day = parsedate_to_datetime(item.findtext('pubDate')).astimezone(CST)
        rows[url] = f'- `{day:%Y-%m-%d}` [{label(title)}]({quote(url, safe="%/:")})'
        if len(rows) == 3:
            break
    if not rows:
        raise ValueError('Missing public blog posts')
    return '\n'.join(rows.values())


def replace(text, key, new):
    left, right = f'<!-- profile:{key} -->', f'<!-- /profile:{key} -->'
    if (not new.strip() or text.count(left) != 1 or text.count(right) != 1
            or text.index(left) > text.index(right)):
        raise ValueError(f'Invalid section: {key}')
    return text.split(left)[0] + left + '\n' + new + '\n' + right + text.split(right)[1]


def chart(starts, values, prs, repos):
    """A self-contained card in the colours of the coast banner."""
    svg = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 276" width="900" height="345" role="img">
  <title>Public contributions · monthly commits</title>
  <defs>
    <linearGradient id="sea" x2="1" y2="1">
      <stop stop-color="#102940"/><stop offset="1" stop-color="#225469"/>
    </linearGradient>
    <linearGradient id="sunset" x2="0" y2="1">
      <stop stop-color="#ffbe89"/><stop offset="1" stop-color="#f18a71"/>
    </linearGradient>
  </defs>
  <rect width="720" height="276" rx="18" fill="url(#sea)"/>
  <path d="M0 204 Q150 155 360 201 T720 178 V276 H0" fill="#68c8cb" opacity=".055"/>
  <path d="M0 182 Q204 241 380 195 T720 210 V276 H0" fill="#68c8cb" opacity=".065"/>
  <g font-family="Segoe UI,Arial,sans-serif" text-anchor="middle" fill="#d2e9ee">
    <path d="M240 26V84 M480 26V84" stroke="#497083"/>
    <path d="M28 105H692 M28 230H692" stroke="#81b0bf" opacity=".4"/>''']
    for x, value, name in [(120, sum(values), 'Commits'), (360, prs, 'Pull requests'), (600, repos, 'Repositories')]:
        svg.append(f'    <text x="{x}" y="56" font-size="40" font-weight="700" fill="#fff">{value:,}</text>')
        svg.append(f'    <text x="{x}" y="85" font-size="21">{name}</text>')
    peak = max(1, max(values))
    for i, (start, n) in enumerate(zip(starts, values)):
        x = 52 + 56 * i
        height = max(3, round(n / peak * 82)) if n else 0
        fill = 'url(#sunset)' if i == 11 else '#86d8d4'
        svg.append(f'    <rect x="{x-15}" y="{230-height}" width="30" height="{height}" rx="4" fill="{fill}">'
                   f'<title>{start:%Y-%m}: {n}</title></rect>')
        if n:
            svg.append(f'    <text x="{x}" y="{222-height}" font-size="18" fill="#fff">{n}</text>')
        svg.append(f'    <text x="{x}" y="258" font-size="19">{start:%m}</text>')
    return '\n'.join(svg + ['  </g>', '</svg>', ''])


def main():
    now = datetime.now(CST)
    starts = months(now.date())
    values, prs, repos = contributions(starts, now)
    svg = chart(starts, values, prs, repos)
    stats = (f'![公开提交 {sum(values)} 次，PR {prs} 个，涉及 {repos} 个仓库](assets/activity.svg)\n\n'
             f'**{starts[0]:%Y.%m} – {starts[-1]:%Y.%m}** · 公开仓库 · 每月提交数（橙色为本月）')
    result = gh(f'search/commits?q=author%3A{USER}+is%3Apublic+merge%3Afalse'
                '&sort=author-date&order=desc&per_page=100')
    with urlopen('https://www.kanes.top/rss.xml', timeout=25) as response:
        if response.url != 'https://www.kanes.top/rss.xml':
            raise ValueError('Unexpected RSS redirect')
        articles = posts(response.read(2_000_000))
    readme = ROOT / 'README.md'
    text = readme.read_text(encoding='utf-8')
    for key, new in [('stats', stats), ('commits', commits(result['items'])), ('posts', articles)]:
        text = replace(text, key, new)
    for path, data in [(readme, text), (ROOT / 'assets/activity.svg', svg)]:
        if not path.exists() or path.read_text(encoding='utf-8') != data:
            path.write_text(data, encoding='utf-8', newline='\n')
            print('Updated', path.name)


if __name__ == '__main__':
    main()
