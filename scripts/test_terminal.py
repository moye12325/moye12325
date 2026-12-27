import unittest
from datetime import date
from math import dist
from xml.etree import ElementTree as ET

import refresh
import terminal


class TerminalTest(unittest.TestCase):
    def test_standalone_motion(self):
        for name, svg in terminal.assets().items():
            self.assertEqual((refresh.ROOT / 'assets' / name).read_text(encoding='utf8'), svg)
            self.assertIn('prefers-reduced-motion: reduce', svg)
            self.assertIn('@keyframes', svg)
            self.assertLess(len(svg.encode()), 100_000)
            for el in ET.fromstring(svg).iter():
                self.assertNotIn(el.tag.split('}')[-1], ['script', 'foreignObject', 'image'])
                self.assertNotIn('href', el.attrib)

    def test_orbs_in_bounds(self):
        for frame in terminal.frames():
            for i, point in enumerate(frame):
                self.assertTrue(terminal.R <= point[0] <= 800 - terminal.R)
                self.assertTrue(terminal.R <= point[1] <= terminal.FLOOR - terminal.R)
                for other in frame[i + 1:]:
                    self.assertGreaterEqual(dist(point, other), terminal.R * 2 - 2)

    def test_chart_keeps_visible_baseline_and_mobile_summary(self):
        starts = refresh.months(date(2026, 12, 28))
        values = [0] * 10 + [459, 435]
        svg = refresh.chart(starts, values, 100, 8)
        self.assertEqual(svg.count('class="guide"'), 2)
        summary = refresh.summary(starts, values, 100, 8).split('\n\n')[-1]
        self.assertIn('894 次提交', summary)
        self.assertIn('100 个 PR', summary)
        self.assertIn('8 个仓库', summary)

    def test_activity(self):
        starts = refresh.months(date(2026, 12, 27))
        svg = refresh.chart(starts, [0] * 11 + [427], 98, 8)
        self.assertIn('2026-12: 427', svg)
        self.assertIn('prefers-reduced-motion: reduce', svg)
        self.assertIn('@keyframes', svg)
        self.assertNotIn('sunset', svg)
        ET.fromstring(refresh.chart(starts, [0] * 12, 1, 1))


class ProjectsTest(unittest.TestCase):
    def test_projects(self):
        repos = [{'full_name': f'{refresh.USER}/{name}', 'private': False,
                  'archived': False, 'pushed_at': '2026-12-26T16:01:00Z'}
                 for name in refresh.PROJECTS]
        repos[0]['archived'] = True
        md = refresh.projects(repos)
        self.assertIn('已归档', md)
        self.assertEqual(md.count('2026-12-27'), 3)
        self.assertEqual(md, refresh.projects(repos[::-1]))
        for bad in [repos[1:], repos + [repos[0]],
                    [dict(repos[0], private=True), *repos[1:]],
                    [dict(repos[0], archived=None), *repos[1:]],
                    [dict(repos[0], full_name='other/Vestige'), *repos[1:]]]:
            with self.assertRaises(ValueError):
                refresh.projects(bad)

    def test_readme(self):
        md = (refresh.ROOT / 'README.md').read_text(encoding='utf8')
        for section in ['projects', 'stats', 'commits', 'posts']:
            self.assertIn('test-content', refresh.replace(md, section, 'test-content'))
        for filename in ['skills.svg', 'activity.svg', 'boot.svg']:
            self.assertIn(f'(assets/{filename})', md)
        self.assertNotIn('coast.jpg', md)


class RetryTest(unittest.TestCase):
    def test_transient_read_error(self):
        from unittest.mock import patch
        timeout = refresh.subprocess.CalledProcessError(1, ['gh'], stderr=b'TLS handshake timeout')
        with patch('refresh.subprocess.check_output', side_effect=[timeout, b'{}']):
            self.assertEqual(refresh.gh('repos/example/example'), {})
        forbidden = refresh.subprocess.CalledProcessError(1, ['gh'], stderr=b'Forbidden (HTTP 403)')
        with patch('refresh.subprocess.check_output', side_effect=[forbidden]) as run:
            with patch('builtins.print'), self.assertRaises(refresh.subprocess.CalledProcessError):
                refresh.gh('repos/example/example')
            run.assert_called_once()
