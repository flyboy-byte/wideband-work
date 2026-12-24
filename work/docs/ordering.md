# Ordering the boards from JLCPCB

Written 2026-10-24, updated 2026-12-24 for the released files `flyboy-o2-v1`. Nothing has been ordered. Ordering is the
owner's call, because it costs money. Checks to run some time before the order are in
[`order-handoff.md`](order-handoff.md). Prices and JLC page details are REPORTED or UNKNOWN until the live quote page shows
them. Read the quote, not this page, on the day.

## What gets ordered

Upload only the files in `work/fab/flyboy-o2-v1/`. Don't upload `work/out/` or upstream's exports.

| Board | Files | PCBs / assembled |
| --- | --- | --- |
| Carrier (ours, r41) | `carrier-gerbers.zip`, `carrier-bom.csv`, `carrier-cpl.csv` (`carrier-not-fitted.csv` is for reference) | 5 / 2 |
| Module (upstream rev C, two substitutions, Q1 rotation fixed) | `module-gerbers.zip`, `module-bom.csv`, `module-cpl.csv` (`module-not-fitted.csv` is for reference) | 5 / 2 |

Bought elsewhere, not from JLC (`ROADMAP.md`, shopping list): the Mill-Max sockets and pins, J3 and its plug, the
ST-Link and TC2030 cable, the sensor and its plug, and the first-power adapter and resistors (`first-power.md`).

The module is 4-layer, 29.0 x 20.9 mm and has 60 parts. Its J1/J3 pins go on the bottom, which the owner hand-solders, and
J2 is a set of Tag-Connect pads (DOCUMENTED: upstream board). Both boards can go in one JLC cart, but they are two separate
PCB orders.

## Steps

Do the carrier and the module as two PCB orders in one cart.

1. **Check the files.** In `work/fab/flyboy-o2-v1/`, `sha256sum *.zip *.csv` must match the table in its README
   (all eight matched on 2026-12-24). Don't regenerate or edit them; a change is a new revision.
2. **Check stock the same day**, from `work/`, on a machine that can reach jlcpcb.com:
   `python3 checks/bom_stock.py 2 fab/flyboy-o2-v1/carrier-bom.csv` and the same for `module-bom.csv`.
   The last good run was 2026-10-25 (52 of 52 lines in stock). Also check the sockets and pins at DigiKey.
3. **Upload to JLC** (jlcpcb.com → PCB quote):
   - Gerber zips: check that JLC's viewer reads 40.0 x 51.5 mm, 2 layers (carrier) and 29.0 x 20.9 mm, 4 layers (module), and that the outline, both copper layers, the
     mask, the silk and the drills are all there.
   - PCB options: 1.6 mm FR-4, HASL (lead-free if wanted), green mask. Keep the defaults otherwise; the board needs no
     special stack-up or impedance control.
   - **Edge rails.** C11 sits 1.85 mm (centre), about 1.6 mm (body) from the bottom edge. JLC's assembly terms ask for
     2.5 mm from a part's body to the board edge (REPORTED: Codex round 6, R6-S4, citing JLC's terms; check the page).
     Choose JLC's "edge rails" option (or have JLC panelize with rails) rather than moving C11. Cost UNKNOWN until the
     quote; if JLC's review flags C11 anyway, its engineer's note decides.
   - **Stay on Economic assembly.** JLC's capability page (checked 2026-12-24,
     [link](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)) says Standard needs at least 70 x 70 mm, and
     Economic does not require edge rails, while its assembly terms still ask for 2.5 mm. If adding rails moves the
     quote to Standard or raises the price much, stop and compare before paying.
   - **PCB Assembly** on, **top side** only (every placed part is on the top, D9), **Economic** class if the quote offers
     it for this BOM. REPORTED from the session that exported the files, unchecked: Economic about $8 setup, Standard
     about $50. Read the quote.
   - Upload the BOM and CPL. Then, part by part:
     - **Every BOM line resolves to its LCSC number** (26 lines). There are 8 Extended parts, each with a loading fee:
       D1, D5, R9, R11, U1, U4, U5, U6 (`checks/bom_stock.py`). R9 is the pulse-proof C844867 since 2026-10-25 (R6-S3):
       don't let a "basic part" suggestion swap it back to a 250 mW resistor.
     - **Stock:** step 2. LCSC's warehouse numbers are not JLC's assembly stock.
     - **Module:** 26 lines. Keep the substitutions R10 = C2087389 and C3 = C106862.
     - **Quantity:** 5 PCBs, assemble 2, for each board.
     - Not fitted: J3, U3, JP1, JP2, H1, H2 (`carrier-not-fitted.csv`). J3 is through-hole and the owner solders it. The jumpers
       are solder pads.
4. **Placement preview** (turn on "Confirm Parts Placement" if offered). Module first: Q1's tab, then U2, U9, U1, U3, U5
   and the LED cathodes. Then the carrier. This is the check that matters most, because the
   rotation sense is INFERRED (JLC = KiCad, counter-clockwise from the top):
   - **D2 SS54 first.** EasyEDA numbers its anode 1 and KiCad numbers its cathode 1. Our check paired them by pin name,
     so the cathode band must face the way the silkscreen shows.
   - D3, D4 (1N4148WS), D5 (BZT52C18): the cathode bands. D1 is an SMCJ24**CA**, which is bidirectional, so it has
     no polarity.
   - U1 (SOIC-8), U6 (SOIC-8): pin 1 dot. U4 (SC-70) and U5 (SOT-23): pin 1. U2 (TO-252): the tab over its big pad,
     shifted 0.725 mm on purpose (`checks/jlc_rotation.json`).
   - If any part is wrong, fix it in the generator or the correction table and re-export. Don't fix it on JLC's page,
     because the repo would then no longer match the order.
5. **Order remark** (module: "No substitutions: R10 C2087389"): carrier "No substitutions: U5 REF3030, U6 LM2904DR, U4 74LVC1G125, D1 SMCJ24CA, D5 BZT52C18". The
   reference sets the output's full scale, and the rail parts set its voltage limits.
6. **The same day:** add the order number, date and options chosen to `fab/flyboy-o2-v1/README.md`, add a row to
   `ORDERS.md`, and commit.

## Changing a part (substitution rule)

Never edit the BOM or CPL by hand. Instead:

1. Change the LCSC field (and the footprint, if the package changes) in `gen/gen_carrier_sch.py` and
   `gen/gen_carrier_pcb.py`.
2. Run `python3 checks/drift.py check` first: the owner may have edited the KiCad files.
3. Regenerate the board, run `python3 checks/jlc_rotation.py` (it fetches the new part's EasyEDA footprint into
   `checks/easyeda/`, then measures its rotation, origin and pin names), then run `gen/export_fab.py` and
   `checks/run_all.py`.
4. A substitute must keep the ratings: C16/C17 sit on the 18 V op-amp rail (25 V or more), R9 is 1206 for surge, and
   R11 is 1206. A plain resistor of the same value, package **and power, pulse and thermal rating** is the only swap
   that can skip the audit (R9 needs 0.75 W: a 250 mW 1206 would take 192 % in a clamped load dump; Codex round 7,
   R7-S3); anything active goes through an audit round.

## Data sources and APIs

- **EasyEDA component data** (the footprint JLC places with): `https://easyeda.com/api/products/<LCSC>/components?version=6.5.42`.
  - A plain request answered and a browser user agent was refused (403) (REPORTED, 2026-10-24).
  - Pads are in 10-mil units around the header origin.
  - Pin names are field 4 of the third `~`-separated segment of each `P~` shape.
  - The JSON also carries `lcsc.stock` and "JLCPCB Part Class".
  - Answers are cached in `checks/easyeda/` (committed), so the rotation check runs offline.
- **JLC parts search API**, the JSON behind jlcpcb.com/parts:
  `POST https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList` with
  `{"keyword": "<LCSC#>", "currentPage": 1, "pageSize": 5}`.
  - It answered with no key (REPORTED, 2026-10-24). It's unofficial, so it may change.
  - It returns `stockCount` (JLC's assembly stock), `componentLibraryType` (`base` = Basic, `expand` = Extended),
    `preferredComponentFlag`, price breaks and `lossNumber` (attrition).
  - `checks/bom_stock.py` uses it; the idea comes from the pcb-design skill author's v2.
- **Datasheets:** maker PDFs, cited per part in `parts_research.md`. The maker's drawing beats EasyEDA when they
  disagree.

## After it arrives

Power up only as in `first-power.md`. Then follow the bring-up tests in `REQUIREMENTS.md` and `docs/flashing-and-test-plan.md`: T1, then A1-A4, W1 and H1-H6, with a
multimeter only. Record the results in `STATE.md` (stage 11) and anything that went wrong in `ORDERS.md` and `LESSONS.md`.
