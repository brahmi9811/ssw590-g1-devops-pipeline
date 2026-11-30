"""Runs the unittest suite, prints the usual verbose result, and writes a JUnit XML report.

Exit code 0 when every test passes, 1 otherwise, so the pipeline stage turns red on a failure.
The XML file (default build/test-results.xml) is what Jenkins (junit step) and GitHub Actions
(the job summary) read to show the pass/fail table. Standard library only.
"""
import sys
import time
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


class RecordingResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []
        self._start = None

    def startTest(self, test):
        self._start = time.perf_counter()
        super().startTest(test)

    def _record(self, test, outcome, detail=""):
        self.records.append((test, outcome, detail, time.perf_counter() - self._start))

    def addSuccess(self, test):
        super().addSuccess(test); self._record(test, "passed")

    def addFailure(self, test, err):
        super().addFailure(test, err); self._record(test, "failed", self._exc_info_to_string(err, test))

    def addError(self, test, err):
        super().addError(test, err); self._record(test, "error", self._exc_info_to_string(err, test))

    def addSkip(self, test, reason):
        super().addSkip(test, reason); self._record(test, "skipped", reason)


def main(report="build/test-results.xml"):
    root = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(root / "src"))
    suite = unittest.defaultTestLoader.discover(str(root / "tests"), top_level_dir=str(root))
    runner = unittest.TextTestRunner(verbosity=2, resultclass=RecordingResult)
    result = runner.run(suite)

    cases = ET.Element("testsuite", name="twintrack", tests=str(result.testsRun),
                       failures=str(len(result.failures)), errors=str(len(result.errors)),
                       skipped=str(len(result.skipped)))
    for test, outcome, detail, seconds in result.records:
        cls, _, name = test.id().rpartition(".")
        case = ET.SubElement(cases, "testcase", classname=cls, name=name, time=f"{seconds:.4f}")
        if outcome in ("failed", "error"):
            ET.SubElement(case, "failure" if outcome == "failed" else "error", message=outcome).text = detail
        elif outcome == "skipped":
            ET.SubElement(case, "skipped", message=detail)
    out = root / report
    out.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(cases).write(out, encoding="utf-8", xml_declaration=True)
    verdict = "PASS" if result.wasSuccessful() else "FAIL"
    print(f"TEST RESULT: {verdict} ({result.testsRun} run, {len(result.failures)} failed, {len(result.errors)} errors); report {report}")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
