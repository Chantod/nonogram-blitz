import os, subprocess, sys, time, shutil
KIT = os.path.expanduser("~/workspace/makefun/solvers-20261209/kits/nonogram/examples")
def run_case(cid):
    inp = os.path.join(KIT, "input", cid + ".in")
    ref = open(os.path.join(KIT, "reference", cid + ".out")).read()
    d_in = f"/tmp/nono-{cid}-in"; d_out = f"/tmp/nono-{cid}-out"
    for d in (d_in, d_out):
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(d): os.remove(os.path.join(d, f))
    shutil.copy(inp, os.path.join(d_in, cid + ".in"))
    env = dict(os.environ, MAKEFUN_INPUT_DIR=d_in, MAKEFUN_OUTPUT_DIR=d_out)
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, "main.py"], env=env, capture_output=True, text=True)
    dt = time.perf_counter() - t0
    assert r.returncode == 0, (r.returncode, r.stderr)
    got = open(os.path.join(d_out, cid + ".out")).read()
    ok = got == ref
    print(f"{cid}: {'PASS' if ok else 'FAIL'}  wall={dt*1000:.1f}ms")
    if not ok:
        print("ref:\n" + ref); print("got:\n" + got)
    return ok
allok = True
for cid in ["ex1-brief", "p1-practice"]:
    allok &= run_case(cid)
print("ALL PASS" if allok else "FAILURES")
