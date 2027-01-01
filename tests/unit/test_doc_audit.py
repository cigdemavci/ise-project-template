"""Documentation pilot contract. All fixtures are temporary and offline."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from doc_audit import audit


class DocumentationAuditTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.config = {'required': ['README.md'], 'docs': ['README.md']}

    def write(self, name, contents):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents, encoding='utf-8')

    def test_required_file(self):
        self.assertIn(('required', 'README.md'), audit(self.root, self.config, set()))

    def test_missing_relative_link(self):
        self.write('README.md', '[missing](bad.md)\n')
        self.assertIn(('link', 'README.md'), audit(self.root, self.config, set()))

    def test_broken_local_anchor(self):
        self.write('README.md', '# Good\n[broken](#bad)\n')
        self.assertIn(('anchor', 'README.md'), audit(self.root, self.config, set()))

    def test_valid_anchor_and_fenced_example(self):
        self.write('README.md', '# Good heading\n[valid](#good-heading)\n'
                   '```md\n[example](bad.md)\n[example](#bad)\n```\n'
                   '[local](guide.md)\n')
        self.write('guide.md', 'Local guide\n')
        self.assertEqual(set(), audit(self.root, self.config, set()))

    def test_translation_pair(self):
        self.write('tr.md', '# Türkçe\n')
        self.write('en.md', '# English\n')
        pairs = {'pairs': [['tr.md', 'en.md']]}
        self.assertIn(('translation', 'tr.md'), audit(self.root, pairs, {'tr.md'}))
        self.assertEqual(set(), audit(self.root, pairs, {'tr.md', 'en.md'}))

    def test_workflow_subscription(self):
        files = {'source': 'caller.yml', 'observer': 'watch.yml'}
        self.write('watch.yml', 'on:\n  workflow_run:\n'
                   '    workflows: ["Project Event Intake (WF-001)"]\n'
                   '    types: [completed]\n')
        self.write('caller.yml', 'name: Project events\non: push\n')
        self.assertIn(('workflow', 'caller.yml'), audit(self.root, files, set()))
        self.write('caller.yml', 'name: Project Event Intake (WF-001)\non: push\n')
        self.assertEqual(set(), audit(self.root, files, set()))


    def test_expiry_and_evidence(self):
        config = {'required': ['optional.md'], 'exceptions': {'optional.md': '2999-01-01'},
                  'evidence': [{'inputs': ['src/'], 'report': 'report.md'}]}
        self.assertEqual(set(), audit(self.root, config, set()))
        self.assertIn(('review', 'report.md'), audit(self.root, config, {'src/x'}))
        self.assertEqual(set(), audit(self.root, config, {'src/x', 'report.md'}))
        config['exceptions']['optional.md'] = '2000-01-01'
        self.assertIn(('expired', 'optional.md'), audit(self.root, config, set()))

    def test_no_external_requests_or_disclosed_targets(self):
        self.write('README.md', '[outside](https://example.invalid/private)\\n[local](file:///tmp/test)')
        self.assertEqual({('link', 'README.md')}, audit(self.root, self.config, set()))

if __name__ == '__main__':
    unittest.main()
