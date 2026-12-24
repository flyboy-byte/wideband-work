# Before the order: checks for an agent on the laptop

Written 2026-12-24 for the released files `work/fab/flyboy-o2-v1/`. Nothing has been ordered, built or flashed. This is
the list to run some time before an order. [`ordering.md`](ordering.md) is what to do on order day.

## Prompt (paste this to the agent)

> In `~/projects/wideband-work`, branch `analog-out`, pull, then follow `work/docs/order-handoff.md`. Report in
> `work/audit/laptop-<date>/FINDINGS.md` on a new branch and open a PR. Don't order, pay or merge.

## Rules for the agent

- Don't edit anything under `work/fab/`, `hardware/`, `firmware/` or `work/gen/`. A change to the board is a new
  revision and needs the owner. Report it instead.
- Don't place an order or pay. Don't upload to JLC unless the owner asks in your session.
- Say NOT CHECKED, with the reason, for anything you could not run or see. A SKIPPED check is not a pass.
- Attach the pictures you judged from to your findings folder.

## 1. Tools

KiCad 10 (the files were made with 10.0.7) with `pcbnew` importable, `arm-none-eabi-gcc`, make, g++,
`qemu-system-arm`, ngspice, and a Gerber viewer (`gerbv`, or KiCad's GerbView). Then do "Setup" in
[`REVIEW.md`](../../REVIEW.md) (submodules, firmware build, `fw_package.py build`), but **skip its `module_fab.py` and
`export_fab.py` lines**: step 2 puts the released files there instead.

## 2. Run the checks against the released files

From `work/`:

```sh
(cd fab/flyboy-o2-v1 && sha256sum *.zip *.csv)          # must match that folder's README
mkdir -p out/carrier out/module
for b in carrier module; do
  cp fab/flyboy-o2-v1/$b-{gerbers.zip,bom.csv,cpl.csv} out/$b/
  cp fab/flyboy-o2-v1/$b-not-fitted.csv out/$b/not-fitted.csv
done
python3 checks/run_all.py --report /tmp/wideband-checks
git status --short                                       # should be empty; don't commit anything a check rewrote
```

This makes the fab checks judge the files that will be uploaded, not a fresh export.

Expected: 28 checks, and only the 2 advisory upstream DRC failures, **with one likely exception**. "Carrier DRC vs
upstream baseline" will probably report 2 new violations, `extra_footprint` for H1 and H2 (INFERRED: the mounting holes
are on the board but not in the schematic, and the check started comparing the two on 2026-12-24, after the release;
never run on real KiCad). Run `python3 checks/drc_vs_upstream.py -v`. Exactly those two is a known gap in the check, not
a board fault. Anything else is a finding. Because of it, `gen/export_fab.py` will also refuse to export; you don't need
it for this list.

`fab_files.py` compares only the front copper Gerber with the board. Compare every layer and drill file too:

```sh
T=$(mktemp -d); mkdir $T/new $T/old; B=../hardware/board_carrier/board_carrier.kicad_pcb
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts -o $T/new/ $B
kicad-cli pcb export drill --format excellon --excellon-separate-th --excellon-units mm -o $T/new/ $B
unzip -q fab/flyboy-o2-v1/carrier-gerbers.zip -d $T/old
diff -r -I CreationDate -I GenerationSoftware -I 'Created by' -I 'DRILL file' -x '*.gbrjob' $T/old $T/new && echo same
```

The module's Gerbers are upstream's own rev C zip, which `module_files.py` checks byte for byte.

## 3. Look at it

Zoom in, and write one line per item with what you saw.

| # | What | How | Look for |
| --- | --- | --- | --- |
| V1 | Released Gerbers, both boards | Gerber viewer, on the zips themselves | Outline 40.0 x 51.5 mm (carrier) and 29.0 x 20.9 mm (module); drills centred in their pads; mask open on every pad and nowhere it shouldn't be; no silk on a pad that matters; paste only on assembled parts; no copper under the M3 screw heads |
| V2 | Polarity and pin 1, carrier | Assembly view with the BOM and CPL beside it, against each maker's datasheet | D2 (cathode band; EasyEDA numbers its pads the other way), D3, D4, D5, U1, U2, U4, U5, U6 |
| V3 | Polarity and pin 1, module | Same | Q1 (tab), U2, U9, U1, U3, U5, the LEDs |
| V4 | Labels a person will read | `kicad-cli pcb render`, top and bottom | J3's OUT, GND, 12V and sensor numbers, TEST and 120R are readable and next to the right thing |
| V5 | Module plugged into the carrier | 3D view or a drawing from both board files and the Mill-Max data sheets (`ROADMAP.md`, shopping list) | Socket and pin rows line up; nothing on either board collides at the socketed height; J3 and its plug have room; the M3 screws and heads fit |
| V6 | Flashing access | Same | The TC2030 overlap with the module's J3-side pins (`AUDIT.md`, round 8 OR2); whether the five-wire route on J2 (`wiring.md`) is reachable |
| V7 | Edge clearance | Board file | C11 is about 1.6 mm from the edge (needs JLC's edge rails). Any other part under 2.5 mm from an edge |

The pictures in `work/renders/` show earlier stages; render fresh ones. The owner has not yet approved the renders
(`STATE.md`, stage 7), so put the V4 and V5 pictures where they can be seen on a phone.

## 4. Stock and prices

```sh
python3 checks/bom_stock.py 5 fab/flyboy-o2-v1/carrier-bom.csv
python3 checks/bom_stock.py 5 fab/flyboy-o2-v1/module-bom.csv
```

Needs jlcpcb.com, which the cloud sessions can't reach. 5 covers either assembly quantity. Report anything short or
gone, and check the Mill-Max sockets and pins at DigiKey or Mouser. This is only a snapshot: run it again on order day.

## 5. Separate laptop job: the pcb-design skill

Not needed for the order. Compare `~/.claude/skills/pcb-design/` with `skills/pcb-design/` in `flyboy-byte/toolbox`
(current `master`). If the installed copy has edits of its own, list them and ask before overwriting; otherwise update
it. Then run `python3 bench/pcb-design/script-tests/test_scripts.py` in toolbox. Those tests use a stand-in for KiCad,
so step 2 above is the real-KiCad evidence.

## Order day, for the owner

[`ordering.md`](ordering.md) has the detail.

1. Choose how many to assemble, 2 or 5 of each board. `ordering.md` says 2.
2. Read the laptop agent's findings and look at the renders.
3. Same day: stock check (step 4).
4. At JLC: both boards in one cart, Economic assembly, top side, edge rails on the carrier. Read the rail price and
   check the order did not move to Standard.
5. Check the placement preview before paying (Q1 on the module and D2 on the carrier first).
6. Buy what JLC doesn't supply (`ROADMAP.md` shopping list, `first-power.md`). Mill-Max, per controller: 2 sockets and
   2 pin strips, so 6 of each covers 2 controllers and 12 covers 5.
7. Record the order number in `ORDERS.md` and `fab/flyboy-o2-v1/README.md`.
