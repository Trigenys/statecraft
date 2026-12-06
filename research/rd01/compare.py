"""Run both independent kernels, compare hashes, write reproducible evidence."""
import hashlib
import json
import pathlib
import platform
import subprocess
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parent

def run(args):
    start = time.perf_counter()
    result = subprocess.run(args, cwd=ROOT, check=True, capture_output=True, text=True)
    return result.stdout, round(time.perf_counter() - start, 6)

def main():
    with tempfile.TemporaryDirectory() as tmp:
        binary = str(pathlib.Path(tmp) / ("candidate.exe" if platform.system()=="Windows" else "candidate"))
        _, compile_s = run(["rustc", "--edition=2021", "-C", "opt-level=3", "candidate.rs", "-o", binary])
        ts, ts_s = run(["node", "--experimental-strip-types", "reference.mts"])
        rs, rs_s = run([binary])
        def parse(text, raw):
            records = {}
            for line in text.splitlines():
                n, months, seed, value = line.split("\t", 3)
                key = (int(n), int(months), int(seed))
                if key in records:
                    raise ValueError(f"duplicate result {key}")
                records[key] = hashlib.sha256(value.encode("utf-8")).hexdigest() if raw else value
            return records
        a, b = parse(ts, False), parse(rs, True)
        expected = {(n,m,s) for n,m,count in [(1000,120,100),(10000,360,10),(100000,1200,3)] for s in range(1,count+1)}
        assert set(a) == set(b) == expected
        rows = [{"entities": k[0], "months": k[1], "seed": k[2], "ts_sha256": a[k], "rust_sha256": b[k], "match": a[k]==b[k]} for k in sorted(expected)]
        report = {"schema":1,"scope":"synthetic fixed-balance accounts, not autonomous agents",
                  "platform":platform.platform(),"node":run(["node","--version"])[0].strip(),
                  "rustc":run(["rustc","--version"])[0].strip(),
                  "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ["reference.mts","candidate.rs","compare.py"]},
                  "cases":len(rows),"matches":sum(r["match"] for r in rows),
                  "wall_seconds":{"compile":compile_s,"ts_with_hashing":ts_s,"rust_with_text_output":rs_s},
                  "rows":rows}
        (ROOT/"report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
        print(json.dumps({k:v for k,v in report.items() if k!="rows"},indent=2))
        if not all(r["match"] for r in rows):
            raise SystemExit("cross-language mismatch")
if __name__=="__main__":
    main()
