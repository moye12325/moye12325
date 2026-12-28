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

from terminal import chart

ROOT = Path(__file__).resolve().parents[1]
USER = 'moye12325'
CST = timezone(timedelta(hours=8))
DAILY = re.compile(r'AI\s*日报', re.I)


def gh(endpoint, query=None):
    args = ['gh', 'api', endpoint]
    if query:
        args += ['-f', f'query={query}']
    # Only retry read-only requests on a transient TLS failure, never API errors.
    for attempt in range(3):
        try:
            data = json.loads(subprocess.check_output(args, timeout=60, stderr=subprocess.PIPE))
            break
        except subprocess.CalledProcessError as exc:
            if attempt == 2 or b'TLS handshake timeout' not in (exc.stderr or b''):
                print((exc.stderr or b'').decode(errors='replace')[:300])
                raise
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


PROJECTS = {
    'Vestige': '摄影选片和批量导出',
    'FuckTUN': '管理开发环境中的网络配置',
    'de-ai-flavor': '技术写作和改稿校验',
}


def projects(repos):
    by_name = {repo['full_name']: repo for repo in repos}
    expected = {f'{USER}/{name}' for name in PROJECTS}
    if set(by_name) != expected or len(repos) != len(expected):
        raise ValueError('Unexpected project list')
    rows = []
    for name, description in PROJECTS.items():
        full = f'{USER}/{name}'
        repo = by_name[full]
        if repo.get('private') is not False or not isinstance(repo.get('archived'), bool):
            raise ValueError('Missing public project status')
        pushed = datetime.fromisoformat(repo['pushed_at'])
        if pushed.tzinfo is None:
            raise ValueError('Missing push time zone')
        state = '已归档' if repo['archived'] else '公开'
        rows.append(f'- **[{name}](https://github.com/{full})** · {description}<br>'
                    f'  `{state}` 最近推送 `{pushed.astimezone(CST):%Y-%m-%d}`')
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


def summary(starts, values, prs, repos):
    return ('![每月公开提交，绿色为本月](assets/activity.svg)\n\n'
            f'**{starts[0]:%Y.%m} – {starts[-1]:%Y.%m}** · 公开贡献<br>\n'
            f'{sum(values):,} 次提交 · {prs:,} 个 PR · {repos:,} 个仓库')


def main():
    now = datetime.now(CST)
    starts = months(now.date())
    values, prs, repos = contributions(starts, now)
    svg = chart(starts, values, prs, repos)
    stats = summary(starts, values, prs, repos)
    result = gh(f'search/commits?q=author%3A{USER}+is%3Apublic+merge%3Afalse'
                '&sort=author-date&order=desc&per_page=100')
    with urlopen('https://www.kanes.top/rss.xml', timeout=25) as response:
        if response.url != 'https://www.kanes.top/rss.xml':
            raise ValueError('Unexpected RSS redirect')
        articles = posts(response.read(2_000_000))
    catalog = projects([gh(f'repos/{USER}/{name}') for name in PROJECTS])
    readme = ROOT / 'README.md'
    text = readme.read_text(encoding='utf-8')
    for key, new in [('stats', stats), ('commits', commits(result['items'])),
                     ('projects', catalog), ('posts', articles)]:
        text = replace(text, key, new)
    for path, data in [(readme, text), (ROOT / 'assets/activity.svg', svg)]:
        if not path.exists() or path.read_text(encoding='utf-8') != data:
            path.write_text(data, encoding='utf-8', newline='\n')
            print('Updated', path.name)


if __name__ == '__main__':
    main()
