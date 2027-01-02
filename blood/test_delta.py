"""Run with python3 -IB test_delta.py [path-to-star-delta]."""
import importlib.util
import random
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("compare", HERE / "compare.py")
c = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(c)
ENGINE = str(Path(sys.argv.pop()).resolve(strict=True)) if len(sys.argv) == 2 else None


def doc(*rows):
    return dict(schemaVersion=1, capturedAt="2027-01-01T00:00:00Z",
                totals={"repos": len(rows)}, repos=list(rows))


class Snapshots(unittest.TestCase):
    def test_rename_and_replacement(self):
        old = c.parse(doc(dict(id=10, name="demo/red", stars=4)))[2]
        new = c.parse(doc(dict(id=10, name="demo/blue", stars=7),
                          dict(id=3, name="demo/red", stars=80)))[2]
        self.assertEqual(c.reference(old, new), b"10\t4\t7\t3\n3\t-\t80\tnew\n")

    def test_same_name_different_birth(self):
        row = dict(name="demo/ink", stars=0, createdAt="2026-01-01T00:00:00Z")
        other = dict(row, createdAt="2026-12-01T00:00:00Z", stars=70)
        left, right = c.parse(doc(row)), c.parse(doc(other))
        self.assertTrue(left[2].keys().isdisjoint(right[2]))
        self.assertIn(b"missing", c.reference(left[2], right[2]))
        self.assertIn(b"new", c.reference(left[2], right[2]))
        with self.assertRaises(ValueError):
            c.parse(doc(row, dict(name="demo/a", stars=0)))

    def test_id_invalid_creation(self):
        for value in (None, "2026-02-30T00:00:00Z", "2026-12-01", "2027-01-01T00:00:01Z"):
            with self.subTest(created=value), self.assertRaises(ValueError):
                c.parse(doc(dict(id=7, name="demo/a", stars=4, createdAt=value)))

    def test_id_contradictory_dates(self):
        row = dict(id=7, name="demo/a", stars=4, createdAt="2026-01-01T00:00:00Z")
        other = dict(row, name="demo/b", stars=7, createdAt="2026-02-01T00:00:00Z")
        left = c.parse(doc(row))
        right = c.parse(dict(doc(other), capturedAt="2027-01-02T00:00:00Z"))
        with self.assertRaises(ValueError):
            c.packet(left, right)
        with self.assertRaises(ValueError):
            c.reference(left[2], right[2])

    def test_id_optional_date_on_rename(self):
        row = dict(id=7, name="demo/a", stars=4, createdAt="2026-01-01T00:00:00Z")
        left = c.parse(doc(row))
        other = dict(row, name="demo/b", stars=7)
        for value in (other, {k: v for k, v in other.items() if k != "createdAt"}):
            right = c.parse(dict(doc(value), capturedAt="2027-01-02T00:00:00Z"))
            self.assertTrue(c.packet(left, right).endswith(b"B\t7\t7\n"))
            self.assertEqual(c.reference(left[2], right[2]), b"7\t4\t7\t3\n")

    def test_collisions(self):
        row = dict(id=3, name="demo/red", stars=1)
        for extra in (dict(row, name="demo/blue"), dict(row, id=5, name="demo/RED"),
                      dict(name="demo/b", stars=1)):
            with self.assertRaises(ValueError):
                c.parse(doc(row, extra))
        with self.assertRaises(ValueError):
            c.unique([("stars", 0), ("stars", 9)])

    def test_invalid(self):
        for stars in (None, -1, 10**12, True, "9", 1.2):
            with self.assertRaises(ValueError):
                c.parse(doc(dict(name="demo/red", stars=stars)))
        for name in ("demo/..", "demo", "demo/x\ny", "demo/a/b"):
            with self.assertRaises(ValueError):
                c.parse(doc(dict(name=name, stars=4)))

    def test_input_pair(self):
        old = c.parse(doc(dict(name="demo/red", stars=0)))
        with self.assertRaises(ValueError):
            c.packet(old, old)
        with self.assertRaises(ValueError):
            c.packet(old, (old[0]+1, "id", old[2]))
        with self.assertRaises(ValueError):
            c.parse(dict(doc(dict(name="demo/a", stars=1)), totals=dict(repos=3)))

    def test_order(self):
        a, b = c.read(HERE / "before.json"), c.read(HERE / "after.json")
        self.assertEqual(c.reference(a[2], b[2]),
                         b"7\t4\t7\t3\n1\t9\t8\t-1\n10\t-\t99\tnew\n2\t3\t-\tmissing\n")


@unittest.skipUnless(ENGINE, "pass a locally built binary for parity tests")
class Native(unittest.TestCase):
    def run_engine(self, data):
        return subprocess.run([ENGINE], input=data, capture_output=True, timeout=10)

    def test_parity(self):
        rng = random.Random(7)
        for _ in range(25):
            a, b = [{str(k): ("demo/r"+str(k), rng.randrange(10**12), None)
                     for k in rng.sample(range(100), 80)} for _ in range(2)]
            proc = self.run_engine(c.packet((1, "id", a), (2, "id", b)))
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, c.reference(a, b))

    def test_fail_closed(self):
        valid = b"1\t2\t1\t1\nA\tx\t3\nB\tx\t0\n"
        for bad in (b"", valid[:-1], valid.replace(b"3", b"-1"),
                    valid.replace(b"B", b"A"), valid.replace(b"x", b"\xff"),
                    valid.replace(b"1\t2", b"2\t1"), valid+b"B\tx\t4\n"):
            proc = self.run_engine(bad)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, b"")


if __name__ == "__main__":
    unittest.main()
