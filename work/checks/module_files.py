#!/usr/bin/env python3
"""Check the module order files in work/out/module/ (gen/module_fab.py) against upstream's rev C exports: the Gerber zip
is byte-for-byte upstream's, the BOM and CPL differ from upstream's only by the declared substitutions, rotation fix and
parts left off, and BOM and CPL name the same parts. release.py ships only files a passing check hashed, so this is what
lets the module files through. (The corrected CPL rows' values are judged by checks/jlc_rotation.py --board module.)

  python3 checks/module_files.py
Exit 1 on any mismatch. SKIPPED (exit 77) when the files have not been staged.
"""
import csv, os, sys

WORK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(WORK, 'gen'))
from module_fab import CPL_FIX, NOT_FITTED, OUT, SRC, SUBS


def rows(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def main():
    if not os.path.isdir(OUT):
        print('no staged module files (run gen/module_fab.py)')
        return 77
    bad = []
    with open(os.path.join(OUT, 'module-gerbers.zip'), 'rb') as a, open(os.path.join(SRC, 'GERBER-wideband_controller.zip'), 'rb') as b:
        if a.read() != b.read():
            bad.append('module-gerbers.zip is not upstream\'s rev C export')

    want = []
    for r in rows(os.path.join(SRC, 'BOM-wideband_controller.csv')):
        refs = set(r['Designator'].split(','))
        if refs & set(NOT_FITTED):
            continue
        for d in refs & set(SUBS):
            r['LCSC'] = SUBS[d][1]
        want.append(r)
    bom = rows(os.path.join(OUT, 'module-bom.csv'))
    if bom != want:
        bad.append('module-bom.csv is not upstream\'s BOM with only the declared substitutions and parts left off')

    up = rows(os.path.join(SRC, 'CPL-wideband_controller.csv'))
    key = next(k for k in up[0] if 'Designator' in k)
    up = {r[key]: r for r in up if r[key] not in NOT_FITTED}
    staged = rows(os.path.join(OUT, 'module-cpl.csv'))
    cpl = {r[key]: r for r in staged}
    if len(cpl) != len(staged) or set(cpl) != set(up):
        bad.append(f'module-cpl.csv parts differ from upstream\'s: {sorted(set(cpl) ^ set(up)) or "a part twice"}')
    bad += [f'{d}: CPL row changed from upstream\'s' for d in sorted(set(cpl) & set(up)) if d not in CPL_FIX and cpl[d] != up[d]]
    placed = {d for r in bom for d in r['Designator'].split(',')}
    if placed != set(cpl):
        bad.append(f'BOM and CPL name different parts: {sorted(placed ^ set(cpl))}')
    if {r['Designator'] for r in rows(os.path.join(OUT, 'not-fitted.csv'))} != set(NOT_FITTED):
        bad.append('not-fitted.csv does not list the declared parts')
    for b in bad:
        print('FAIL', b)
    print(f'module files: {len(cpl)} placed, {len(NOT_FITTED)} not fitted, {len(bad)} problem(s)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
