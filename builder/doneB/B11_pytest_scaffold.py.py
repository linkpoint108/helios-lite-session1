import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
TESTS = ROOT / "tests"; TESTS.mkdir(exist_ok=True)
(TESTS/"test_smoke.py").write_text("def test_smoke():\n    assert 1==1\n", encoding="utf-8")
(ROOT/"pytest.ini").write_text("[pytest]\naddopts = -q\n", encoding="utf-8")
print("pytest scaffold written")
