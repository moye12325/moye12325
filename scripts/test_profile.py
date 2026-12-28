import unittest
from datetime import date
from xml.etree import ElementTree as ET

import refresh as p


def commit(n, repo="Moye12325/tool", title="fix: message", public=True):
    return {"repository": {"full_name": repo, "private": not public},
            "author": {"login": p.USER, "type": "User"}, "sha": f"{n:040x}",
            "parents": [{}], "commit": {"author": {"date": "2026-12-26T16:10:00Z"},
                                       "message": title}}


class TestProfile(unittest.TestCase):
    def test_public_commits(self):
        rows = [commit(1, public=False), commit(2, "moye12325/moye12325"),
                commit(3, title="AI 日报：2026"), commit(4), commit(5),
                commit(6, title="fix: hello"), commit(7, title="fix: bye"),
                commit(8, title="docs: hidden"), commit(9, "org/tool", "feat: ok")]
        rows[3]["author"]["type"] = "Bot"
        rows[4]["parents"] *= 2
        text = p.commits(rows + rows)
        self.assertEqual(text.count("/commit/"), 3)
        self.assertIn("12-27", text)
        self.assertNotIn("hidden", text)
        self.assertIn("hello", text)
        self.assertNotIn("日报", text)

    def test_escape_and_limit(self):
        rows = [commit(i, f"org/r{i}", "feat: <img> [x](url) @foo | *x*\nbody") for i in range(9)]
        output = p.commits(rows)
        self.assertEqual(output.count("/commit/"), 6)
        for unsafe in ["<img>", "[x](url)", "@foo", "body", "*x*"]:
            self.assertNotIn(unsafe, output)

    def test_posts(self):
        items = ''.join(f'<item><title>{title}</title><link>https://{host}/2026/09/22/p/</link>'
                        '<pubDate>Tue, 22 Sep 2026 18:00:00 GMT</pubDate></item>' for title, host in
                        [('AI 日报：test', 'www.kanes.top'), ('bad', 'www.kanes.top.example'),
                         ('Hello &amp; 世界', 'www.kanes.top')])
        text = p.posts(f'<rss><channel>{items}</channel></rss>')
        self.assertIn('09-23', text)
        self.assertIn('世界', text)
        self.assertNotIn('bad', text)
        self.assertNotIn('日报', text)
        with self.assertRaises(ValueError):
            p.posts('<rss/>')

    def test_replace(self):
        block = '<!-- profile:posts -->\nold\n<!-- /profile:posts -->'
        once = p.replace(block, 'posts', 'hello')
        self.assertEqual(once, p.replace(once, 'posts', 'hello'))
        with self.assertRaises(ValueError):
            p.replace(block + block, 'posts', 'bad')
        with self.assertRaises(ValueError):
            p.replace(block, 'posts', '')

    def test_months(self):
        months = p.months(date(2026, 1, 2))
        self.assertEqual((len(months), months[0], months[-1]), (12, date(2025, 2, 1), date(2026, 1, 1)))

    def test_contributions(self):
        def row(name, visibility, count):
            return {'repository': {'visibility': visibility, 'nameWithOwner': name},
                    'contributions': {'totalCount': count}}
        month = {'commits': [row('a', 'PUBLIC', 3), row('b', 'PRIVATE', 30)],
                 'prs': [row('a', 'PUBLIC', 1), row('c', 'PUBLIC', 2)]}
        self.assertEqual(p.totals([month, month]), ([3, 3], 6, 2))
        with self.assertRaises(ValueError):
            p.totals([{'commits': [], 'prs': []}])
        with self.assertRaises(ValueError):
            p.totals([dict(month, prs=[month['prs'][0]] * 100)])

    def test_chart(self):
        svg = p.chart(p.months(date(2026, 12, 27)), [0] * 11 + [1234], 79, 7)
        ET.fromstring(svg)
        self.assertIn('1,234', svg)
        self.assertIn('79', svg)
        self.assertNotIn('https:', svg)
