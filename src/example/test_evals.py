"""Run from the repo root: python3 -m unittest discover -s src/example"""
import json, pathlib, subprocess, sys, unittest
import evals

HERE = pathlib.Path(__file__).parent
CASE = {"id": "x", "question": "How long?", "must": ["30 days"]}


def fake_judge(code):
    return f'"{sys.executable}" -c "{code}"'


class Graders(unittest.TestCase):
    def test_code_check_ignores_case_but_not_wording(self):
        self.assertTrue(evals.code_check(CASE, "You have 30 DAYS."))
        self.assertFalse(evals.code_check(CASE, "You have thirty days."))

    def test_live_judge_reads_the_prompt_and_returns_its_verdict(self):
        judge = fake_judge("import sys; print('{\\\"pass\\\": ' + str('SECRET' in sys.stdin.read()).lower() + '}')")
        self.assertTrue(evals.ask_judge(judge, "policy", CASE, "SECRET"))
        self.assertFalse(evals.ask_judge(judge, "policy", CASE, "other"))

    def test_unreadable_verdict_is_an_error(self):
        with self.assertRaises(ValueError):
            evals.ask_judge(fake_judge("print('looks good')"), "policy", CASE, "text")


class Statistics(unittest.TestCase):
    def test_kappa(self):
        T, F = True, False
        self.assertEqual(evals.agreement([T, F], [T, F])["kappa"], 1)
        always_pass = evals.agreement([T] * 9 + [F], [T] * 10)
        self.assertEqual((always_pass["agree"], always_pass["kappa"], always_pass["wrong_pass"]), (.9, 0, 1))
        # Worked example: 20 yes-yes, 5 yes-no, 10 no-yes, 15 no-no gives 0.4
        r = evals.agreement([T] * 25 + [F] * 25, [T] * 20 + [F] * 5 + [T] * 10 + [F] * 15)
        self.assertAlmostEqual(r["kappa"], .4)

    def test_interval(self):
        lo, hi = evals.interval(80, 100)
        self.assertAlmostEqual(lo, .711, places=3)
        self.assertAlmostEqual(hi, .867, places=3)
        self.assertEqual(evals.interval(20, 20)[1], 1)

    def test_paired_test(self):
        self.assertEqual(evals.paired_test([True] * 5, [True] * 5), (0, 0, 1.0))
        fixed, broke, p = evals.paired_test([False] * 6 + [True] * 4, [True] * 6 + [True] * 4)
        self.assertEqual((fixed, broke, p), (6, 0, .03125))


class Data(unittest.TestCase):
    def test_every_answer_has_a_recorded_verdict(self):
        cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))["cases"]
        verdicts = json.loads((HERE / "verdicts.json").read_text(encoding="utf-8"))["verdicts"]
        self.assertEqual({c["id"] + v for c in cases for v in "AB"}, set(verdicts))

    def test_report_runs_offline(self):
        out = subprocess.run([sys.executable, str(HERE / "evals.py")], capture_output=True, text=True, check=True).stdout
        self.assertIn("Can you trust the graders?", out)


if __name__ == "__main__":
    unittest.main()
