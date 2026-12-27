"""The commit message checker in scripts/check-commit-messages.py."""

import importlib.util
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, '..', 'scripts', 'check-commit-messages.py')

# The file name has a hyphen, so it is loaded by path instead of by import.
spec = importlib.util.spec_from_file_location('check_commit_messages', SCRIPT)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class CommitMessageTest(unittest.TestCase):
    def assertAccepted(self, message):
        self.assertEqual(checker.problems([message]), [], message)

    def assertRejected(self, message):
        self.assertEqual(len(checker.problems([message])), 1, message)

    def test_every_type_is_accepted(self):
        for kind in ['feat', 'fix', 'docs', 'test', 'ci', 'build', 'chore', 'refactor', 'perf', 'style', 'revert']:
            with self.subTest(kind=kind):
                self.assertAccepted(f'{kind}: do something')

    def test_scope_is_accepted(self):
        self.assertAccepted('feat(parser): add a flag')

    def test_breaking_change_marker_is_accepted(self):
        self.assertAccepted('fix(parser)!: change the value rule')
        self.assertAccepted('feat!: drop Python 3.8')

    def test_only_the_first_line_is_checked(self):
        self.assertAccepted('fix: short subject\n\nA long body that does not follow the pattern.')

    def test_missing_colon_is_rejected(self):
        self.assertRejected('feat add a flag')

    def test_unknown_type_is_rejected(self):
        self.assertRejected('feature: add a flag')

    def test_uppercase_type_is_rejected(self):
        self.assertRejected('Feat: add a flag')

    def test_empty_description_is_rejected(self):
        self.assertRejected('feat:')
        self.assertRejected('feat: ')

    def test_empty_message_is_rejected(self):
        self.assertRejected('')

    def test_uppercase_scope_is_rejected(self):
        self.assertRejected('feat(Parser): add a flag')

    def test_several_messages_report_each_bad_one(self):
        messages = ['feat: ok', 'bad one', 'fix: ok', 'nope']
        self.assertEqual(len(checker.problems(messages)), 2)

    def test_no_messages_means_no_problems(self):
        self.assertEqual(checker.problems([]), [])


if __name__ == '__main__':
    unittest.main()
