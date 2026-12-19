import hashlib
import io
import os
from pathlib import Path
import stat
import subprocess
import sys
import unittest
from unittest import mock

from fi_business_id_check.cli import WEIGHTS, judge, main

ROOT = Path(__file__).resolve().parent.parent
USAGE = b"usage: fi-business-id-check <file>\n"
HELP = b"fi-business-id-check <file>\nCheck one saved Finnish Business ID.\n"


class CliTests(unittest.TestCase):
    def run_cli(self, *args, module="fi_business_id_check", input_data=None):
        return subprocess.run(["python3", "-B", "-m", module, *args], cwd=ROOT,
                              input=input_data, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def assert_result(self, result, code, stdout=b"", stderr=b""):
        self.assertEqual((result.returncode, result.stdout, result.stderr), (code, stdout, stderr))

    def mock_main(self, patches):
        output = io.TextIOWrapper(io.BytesIO(), encoding="ascii", write_through=True)
        with mock.patch("sys.stdout", output):
            with patches[0], patches[1], patches[2], patches[3]:
                code = main(["some-path"])
                return code, output.buffer.getvalue()

    def test_weights_constant(self):
        self.assertEqual(WEIGHTS, (7, 9, 10, 5, 8, 4, 2))

    def test_scout_products(self):
        products = [(byte - 48) * weight for byte, weight in zip(b"1234567", WEIGHTS)]
        self.assertEqual(products, [7, 18, 30, 20, 40, 24, 14])
        self.assertEqual(sum(products), 153)

    def test_scout_pass(self):
        self.assertEqual(judge(b'1234567-1\n'), (0, b'fi-business-id 1234567-1\n'))

    def test_scout_pass_without_lf(self):
        self.assertEqual(judge(b'1234567-1'), (0, b'fi-business-id 1234567-1\n'))

    def test_scout_bad_check(self):
        self.assertEqual(judge(b'1234567-2\n'), (1, b'error bad-check\n'))

    def test_reversed_weights_sum(self):
        self.assertEqual(sum((b - 48) * w for b, w in zip(b"1234567", (2, 4, 8, 5, 10, 9, 7))), 207)
        self.assertEqual(judge(b"1234567-2"), (1, b"error bad-check\n"))

    def test_remainder_zero_pass(self):
        self.assertEqual(judge(b'0000000-0'), (0, b'fi-business-id 0000000-0\n'))

    def test_remainder_zero_bad_check(self):
        self.assertEqual(judge(b'0000000-1'), (1, b'error bad-check\n'))

    def test_remainder_two_pass(self):
        self.assertEqual(judge(b'0000001-9'), (0, b'fi-business-id 0000001-9\n'))

    def test_remainder_two_bad_check(self):
        self.assertEqual(judge(b'0000001-0'), (1, b'error bad-check\n'))

    def test_remainder_three_pass(self):
        self.assertEqual(judge(b'0000007-8'), (0, b'fi-business-id 0000007-8\n'))

    def test_remainder_three_bad_check(self):
        self.assertEqual(judge(b'0000007-9'), (1, b'error bad-check\n'))

    def test_remainder_four_pass(self):
        self.assertEqual(judge(b'0000002-7'), (0, b'fi-business-id 0000002-7\n'))

    def test_remainder_four_bad_check(self):
        self.assertEqual(judge(b'0000002-8'), (1, b'error bad-check\n'))

    def test_remainder_five_pass(self):
        self.assertEqual(judge(b'0000008-6'), (0, b'fi-business-id 0000008-6\n'))

    def test_remainder_five_bad_check(self):
        self.assertEqual(judge(b'0000008-7'), (1, b'error bad-check\n'))

    def test_remainder_six_pass(self):
        self.assertEqual(judge(b'0000003-5'), (0, b'fi-business-id 0000003-5\n'))

    def test_remainder_six_bad_check(self):
        self.assertEqual(judge(b'0000003-6'), (1, b'error bad-check\n'))

    def test_remainder_seven_pass(self):
        self.assertEqual(judge(b'0000009-4'), (0, b'fi-business-id 0000009-4\n'))

    def test_remainder_seven_bad_check(self):
        self.assertEqual(judge(b'0000009-5'), (1, b'error bad-check\n'))

    def test_remainder_eight_pass(self):
        self.assertEqual(judge(b'0000004-3'), (0, b'fi-business-id 0000004-3\n'))

    def test_remainder_eight_bad_check(self):
        self.assertEqual(judge(b'0000004-4'), (1, b'error bad-check\n'))

    def test_remainder_nine_pass(self):
        self.assertEqual(judge(b'0000018-2'), (0, b'fi-business-id 0000018-2\n'))

    def test_remainder_nine_bad_check(self):
        self.assertEqual(judge(b'0000018-0'), (1, b'error bad-check\n'))

    def test_remainder_ten_pass(self):
        self.assertEqual(judge(b'0000005-1'), (0, b'fi-business-id 0000005-1\n'))

    def test_remainder_ten_bad_check(self):
        self.assertEqual(judge(b'0000005-0'), (1, b'error bad-check\n'))

    def test_remainder_one_zero(self):
        self.assertEqual(judge(b'0000006-0'), (1, b'error bad-check\n'))

    def test_remainder_one_nine(self):
        self.assertEqual(judge(b'0000006-9'), (1, b'error bad-check\n'))

    def test_reversed_remainder_one(self):
        self.assertEqual(sum((b - 48) * w for b, w in zip(b"0000006", (2, 4, 8, 5, 10, 9, 7))), 42)
        self.assertEqual(judge(b"0000006-2"), (1, b"error bad-check\n"))

    def test_all_nines_pass(self):
        self.assertEqual(judge(b'9999999-2'), (0, b'fi-business-id 9999999-2\n'))

    def test_all_nines_bad_check(self):
        self.assertEqual(judge(b'9999999-0'), (1, b'error bad-check\n'))

    def test_empty_bad_char(self):
        self.assertEqual(judge(b''), (1, b'error bad-char\n'))

    def test_lone_lf_bad_char(self):
        self.assertEqual(judge(b'\n'), (1, b'error bad-char\n'))

    def test_eight_digits_bad_char(self):
        self.assertEqual(judge(b'12345678\n'), (1, b'error bad-char\n'))

    def test_seven_digits_bad_char(self):
        self.assertEqual(judge(b'1234567\n'), (1, b'error bad-char\n'))

    def test_nine_digits_bad_char(self):
        self.assertEqual(judge(b'123456789\n'), (1, b'error bad-char\n'))

    def test_sixty_four_digits_bad_char(self):
        self.assertEqual(judge(b'1' * 64), (1, b'error bad-char\n'))

    def test_sixty_three_digits_plus_lf_bad_char(self):
        self.assertEqual(judge(b'1' * 63 + b'\n'), (1, b'error bad-char\n'))

    def test_sixty_four_digits_plus_lf_too_large(self):
        self.assertEqual(judge(b'1' * 64 + b'\n'), (1, b'error too-large\n'))

    def test_sixty_five_digits_too_large(self):
        self.assertEqual(judge(b'1' * 65), (1, b'error too-large\n'))

    def test_sixty_five_spaces_too_large(self):
        self.assertEqual(judge(b' ' * 65), (1, b'error too-large\n'))

    def test_space_bad_char(self):
        self.assertEqual(judge(b'1234567 1\n'), (1, b'error bad-char\n'))

    def test_letter_bad_char(self):
        self.assertEqual(judge(b'1234567-A\n'), (1, b'error bad-char\n'))

    def test_en_dash_bad_char(self):
        self.assertEqual(judge('1234567\u20131'.encode('utf-8')), (1, b'error bad-char\n'))

    def test_second_lf_bad_char(self):
        self.assertEqual(judge(b'1234567-1\n\n'), (1, b'error bad-char\n'))

    def test_crlf_bad_char(self):
        self.assertEqual(judge(b'1234567-1\r\n'), (1, b'error bad-char\n'))

    def test_bare_cr_bad_char(self):
        self.assertEqual(judge(b'1234567-1\r'), (1, b'error bad-char\n'))

    def test_fullwidth_digit_bad_char(self):
        self.assertEqual(judge('\uFF11234567-1'.encode('utf-8')), (1, b'error bad-char\n'))

    def test_nul_bad_char(self):
        self.assertEqual(judge(b'1234567-1\x00'), (1, b'error bad-char\n'))

    def test_short_with_space_bad_char(self):
        self.assertEqual(judge(b'1234 67-1\n'), (1, b'error bad-char\n'))

    def test_hyphen_only_bad_length(self):
        self.assertEqual(judge(b'-\n'), (1, b'error bad-length\n'))

    def test_trailing_hyphen_bad_length(self):
        self.assertEqual(judge(b'1234567-\n'), (1, b'error bad-length\n'))

    def test_extra_digit_bad_length(self):
        self.assertEqual(judge(b'1234567-12\n'), (1, b'error bad-length\n'))

    def test_hyphen_at_start_bad_char(self):
        self.assertEqual(judge(b'-12345678\n'), (1, b'error bad-char\n'))

    def test_hyphen_shifted_bad_char(self):
        self.assertEqual(judge(b'123456-71\n'), (1, b'error bad-char\n'))

    def test_double_hyphen_bad_char(self):
        self.assertEqual(judge(b'123456--1\n'), (1, b'error bad-char\n'))

    def test_no_args_usage(self):
        self.assert_result(self.run_cli(), 2, stderr=USAGE)

    def test_two_paths_usage(self):
        self.assert_result(self.run_cli("samples/clean.txt", "samples/failing.txt"), 2, stderr=USAGE)
        stderr = io.TextIOWrapper(io.BytesIO(), encoding="ascii", write_through=True)
        with mock.patch("os.open", side_effect=AssertionError("opened")), mock.patch("sys.stderr", stderr):
            self.assertEqual(main(["one", "two"]), 2)
        self.assertEqual(stderr.buffer.getvalue(), USAGE)

    def test_unknown_flag_usage(self):
        self.assert_result(self.run_cli("--nope"), 2, stderr=USAGE)

    def test_double_dash_usage(self):
        self.assert_result(self.run_cli("--"), 2, stderr=USAGE)

    def test_short_unknown_usage(self):
        self.assert_result(self.run_cli("-n"), 2, stderr=USAGE)

    def test_newline_in_flag_usage(self):
        self.assert_result(self.run_cli("-\n"), 2, stderr=USAGE)

    def test_help_with_path_is_usage(self):
        self.assert_result(self.run_cli("-h", "samples/clean.txt"), 2, stderr=USAGE)

    def test_help_short(self):
        self.assert_result(self.run_cli('-h'), 0, HELP)

    def test_help_long(self):
        self.assert_result(self.run_cli('--help'), 0, HELP)

    def test_dash_stdin_clean(self):
        self.assert_result(self.run_cli("-", input_data=b"1234567-1\n"), 0, b"fi-business-id 1234567-1\n")

    def test_module_main_usage(self):
        self.assert_result(self.run_cli(module='fi_business_id_check'), 2, stderr=USAGE)

    def test_module_cli_usage(self):
        self.assert_result(self.run_cli(module='fi_business_id_check.cli'), 2, stderr=USAGE)

    def test_import_does_not_run_main(self):
        result = subprocess.run(["python3", "-B", "-c", "import fi_business_id_check.cli, fi_business_id_check.__main__"], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assert_result(result, 0)

    def test_clean_sample_stdout(self):
        result = self.run_cli("samples/clean.txt")
        self.assert_result(result, 0, b'fi-business-id 1234567-1\n')
        self.assertEqual(hashlib.md5(result.stdout).hexdigest(), '82e1f4ede3ab7fd365cd00b17d825f80')

    def test_failing_sample_stdout(self):
        result = self.run_cli("samples/failing.txt")
        self.assert_result(result, 1, b'error bad-check\n')
        self.assertEqual(hashlib.md5(result.stdout).hexdigest(), 'de7b50bd37fe82697068743acd95f631')

    def test_missing_path_unreadable(self):
        self.assert_result(self.run_cli('samples/missing.txt'), 1, b"error unreadable\n")

    def test_directory_unreadable(self):
        self.assert_result(self.run_cli('tests'), 1, b"error unreadable\n")

    def test_dot_git_path_unreadable(self):
        self.assert_result(self.run_cli('.git'), 1, b"error unreadable\n")

    def test_symlink_does_not_open(self):
        link = os.stat_result((stat.S_IFLNK, 0, 0, 0, 0, 0, 0, 0, 0, 0))
        patches = (mock.patch("os.lstat", return_value=link), mock.patch("os.open", side_effect=AssertionError("opened")), mock.patch("os.read"), mock.patch("os.close"))
        self.assertEqual(self.mock_main(patches), (1, b"error symlink\n"))

    def test_open_oserror_unreadable(self):
        regular = os.stat_result((stat.S_IFREG, 0, 0, 0, 0, 0, 0, 0, 0, 0))
        patches = (mock.patch("os.lstat", return_value=regular), mock.patch("os.open", side_effect=PermissionError), mock.patch("os.read"), mock.patch("os.close"))
        self.assertEqual(self.mock_main(patches), (1, b"error unreadable\n"))

    def test_read_oserror_unreadable(self):
        regular = os.stat_result((stat.S_IFREG, 0, 0, 0, 0, 0, 0, 0, 0, 0))
        closer = mock.patch("os.close")
        patches = (mock.patch("os.lstat", return_value=regular), mock.patch("os.open", return_value=42), mock.patch("os.read", side_effect=IsADirectoryError), closer)
        with mock.patch("os.close") as closed:
            patches = patches[:3] + (mock.patch("os.close", closed),)
            self.assertEqual(self.mock_main(patches), (1, b"error unreadable\n"))
            closed.assert_called_once_with(42)

    def test_regular_gitdir_file_is_bad_char(self):
        regular = os.stat_result((stat.S_IFREG, 0, 0, 0, 0, 0, 0, 0, 0, 0))
        patches = (mock.patch("os.lstat", return_value=regular), mock.patch("os.open", return_value=42), mock.patch("os.read", return_value=b"gitdir: unused\n"), mock.patch("os.close"))
        self.assertEqual(self.mock_main(patches), (1, b"error bad-char\n"))

    def test_check_script_is_offline(self):
        path = ROOT / "check"
        self.assertTrue(os.access(path, os.X_OK))
        content = path.read_bytes()
        self.assertIn(b"python3 -B", content)
        self.assertNotIn(b"mktemp", content)

    def test_packaging_metadata(self):
        content = (ROOT / "pyproject.toml").read_text()
        for expected in ("name = \"fi-business-id-check\"", "version = \"0.1.0\"", "build-backend = \"setuptools.build_meta\"", "description = \"Check one saved Finnish Business ID offline.\"", 'requires-python = ">=3.9"', "license = \"MIT\"", "fi-business-id-check = \"fi_business_id_check.cli:main\"", "Homepage = \"https://github.com/bde-labs/fi-business-id-check\"", "Issues = \"https://github.com/bde-labs/fi-business-id-check/issues\"", "setuptools>=77", "packages = [\"fi_business_id_check\"]"):
            self.assertIn(expected, content)

    def test_readme_text(self):
        expected = b'A saved Finnish Business ID is seven digits, a hyphen, and a control digit fixed by modulus 11.\n\n[![Checks](https://github.com/bde-labs/fi-business-id-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/fi-business-id-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![MIT](https://img.shields.io/badge/license-MIT-green)\n\n## Quickstart\n\n```sh\nuvx --from git+https://github.com/bde-labs/fi-business-id-check fi-business-id-check samples/clean.txt\npipx install git+https://github.com/bde-labs/fi-business-id-check\npython3 -B -m fi_business_id_check samples/clean.txt\n```\n\n```text\nfi-business-id 1234567-1\n```\n\nThe failing sample prints:\n\n```text\nerror bad-check\n```\n\n## What it checks\n\nThe file holds one token. One trailing line feed is optional. The token is seven ASCII digits, one ASCII hyphen, and one ASCII digit. The seven digits use weights 7, 9, 10, 5, 8, 4, and 2 from the left. The sum is divided by 11. Remainder 0 requires control digit 0. Remainder 1 is rejected. Any other remainder requires control digit 11 minus the remainder.\n\nThe worked token 1234567-1 has products 7, 18, 30, 20, 40, 24, and 14. The sum is 153. The remainder is 10, and the control digit is 1.\n\nA space, a letter, or a missing hyphen is rejected. The tool does not remove grouping characters.\n\n## Scope and non-goals\n\nThe tool reads one saved file or standard input. It does not contact a register, resolve a name, or check a personal identity code. It does not accept weights applied in the other direction.\n\n## Contributing\n\nIssues, fixtures, and pull requests are welcome. From this directory, run `bash check`. The tests use the Python standard library and need no network.\n'
        actual = (ROOT / "README.md").read_bytes()
        self.assertEqual(actual, expected)
        self.assertEqual(actual.splitlines()[0], b"A saved Finnish Business ID is seven digits, a hyphen, and a control digit fixed by modulus 11.")

