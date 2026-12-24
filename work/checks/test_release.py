#!/usr/bin/env python3
"""release.py must judge the latest audit round, wherever AUDIT.md puts it (round 7, 2026-10-25: the file lists rounds
newest first, and the old gate read the last heading, round 5).   python3 checks/test_release.py   (from work/)"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import release

CASES = [  # (AUDIT.md text, the round the gate must judge)
    ('# Audit\n## Rounds\n### Round 7 — new\nCommit: aaaaaaa\n### Round 6 — old\nCommit: bbbbbbb\n### Round 5 — older\n', '7'),
    ('# Audit\n## Rounds\n### Round 1 — a\n### Round 2 — b\nCommit: ccccccc\n', '2'),
    ('# Audit\n### Round 4 follow-through, part 1\n### Round 10 — x\n### Round 9 — y\n', '10'),
    ('# Audit\nno rounds\n', None),
]
bad = 0
for text, want in CASES:
    got = release.latest_round(text)
    got = got.split()[2] if got else None
    if got != want:
        bad += 1
        print(f'WRONG: judged round {got}, want {want}')

# Ways a gate passed when it should not have (2026-12-24, same holes as in the pcb-design skill's scripts)
HEAD6 = '| ID | Severity | Location | Evidence | Smallest fix | Status |\n|---|---|---|---|---|---|\n'
ROWS = [  # (AUDIT.md text, ids the gate must hold open)
    ('### Round 2\n' + HEAD6 + '| A | BUG | x | y | z | open |\n| B | BUG | x | y | z | **fixed** abc |\n', ['A']),
    ('### Round 2\n' + HEAD6 + '| A | **BLOCKER** | x | y | z | open |\n| B | BUG (gate) | x | y | z | open |\n', ['A', 'B']),
    ('### Round 2\n| ID | Severity | Location | Evidence | Fix |\n|---|---|---|---|---|\n| A | BUG | x | y | z |\n', ['A']),
    ('### Round 1\nfine\n## Round 2\n' + HEAD6 + '| A | BUG | x | y | z | open |\n', ['A']),
    ('### Round 2\nfine\n### Round 2 follow-up\n' + HEAD6 + '| A | BUG | x | y | z | open |\n', ['A']),
]
for text, want in ROWS:
    got = [i for _, i, _ in release.open_findings(release.latest_round(text))]
    if got != want:
        bad += 1
        print(f'WRONG: open findings {got}, want {want}')


def stubbed(script, args, report, crash=False):
    """Run a check with a stand-in kicad-cli that writes `report`, or crashes; (exit code, output)."""
    with tempfile.TemporaryDirectory() as td:
        cli = os.path.join(td, 'kicad-cli')
        with open(cli, 'w') as f:
            f.write('#!/usr/bin/env python3\nimport os, sys\na = sys.argv[1:]\n'
                    'if "upgrade" in a: sys.exit(0)\n'
                    'if os.environ.get("CRASH"): sys.exit(3)\n'
                    'base = os.path.basename(a[-1]) == "base.kicad_pcb"\n'
                    'open(a[a.index("-o") + 1], "w").write(\'{"violations": []}\' if base else os.environ["REPORT"])\n')
        os.chmod(cli, 0o755)
        env = dict(os.environ, PATH=td + os.pathsep + os.environ['PATH'], REPORT=json.dumps(report), CHECKS_REPORT_DIR=td)
        run = lambda e: subprocess.run([sys.executable, os.path.join(HERE, script), *args], cwd=td, env=e, capture_output=True, text=True)
        r = run(env)
        if crash:   # a clean report is now lying there; the next run dies
            r = run(dict(env, CRASH='1'))
        return r.returncode, r.stdout + r.stderr


clean = {'violations': []}
parity = {'violations': [], 'schematic_parity': [{'type': 'net_conflict', 'severity': 'warning', 'items': [{'description': 'Pad 1 of R1'}]}]}
GATES = [  # (what, result, must pass)
    ('clean ERC', stubbed('kicad_check.py', ['erc', 'b.kicad_sch'], clean), True),
    ('ERC crash after a clean run', stubbed('kicad_check.py', ['erc', 'b.kicad_sch'], clean, crash=True), False),
    ('clean DRC delta', stubbed('drc_vs_upstream.py', ['--pcb', 'b.kicad_pcb'], clean), True),
    ('board not matching schematic', stubbed('drc_vs_upstream.py', ['--pcb', 'b.kicad_pcb'], parity), False),
]
for what, (rc, out), ok in GATES:
    if (rc == 0) != ok:
        bad += 1
        print(f'WRONG: {what}: exit {rc}\n{out}')
n = len(CASES) + len(ROWS) + len(GATES)
print(f'release gate rounds: {n - bad}/{n} right')
sys.exit(1 if bad else 0)
