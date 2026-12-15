# comp skill: session summary and decisions (2026-11-22 to 2026-11-26)

Curated from the working session that built the SNVA717 parts and the `comp` skill. No secrets and no Nexar API data are included. The rules themselves live in `comp/reference/house-standard.md`; this file records what was done, why, and what is still open.

## What was built
- All 24 BOM lines of TI SNVA717 (Sept 2014, "Automotive Line Transient Protection Circuit"): symbols (SchLib), footprints with CadQuery 3D models (PcbLib), uploaded to Altium 365 as components `CMP-00475` to `CMP-00498` (parameters MPN and DES only, Name = MPN).
- The page 5 schematic, drawn horizontally (TI figure rotated 90 degrees clockwise) as `power-filter.SchDoc` in the Rearguard project, using only workspace components, with plain `C? R? D? Q? L?` reference designators.
- This repo: the skill, build scripts, 3D parameter sets, workflow scripts and the eda-agent footprint-publish patch.

## Decisions (user)
- Datasheet first. Never bypass a tool check; only the user switches checks off (Config tab, `preferences.json` `checks_off`).
- House colours: dark blue `#344062` on all symbol graphics, IC body fill light blue `#CFE5F3`; MPN/DES visible (FontId 3), designator FontId 4; Comment hidden.
- Chips 300 mil pins, everything else 100 mil. **Every pin hotspot (wire end, ConnectionX/Y) on the 100 mil grid**; the body end may be off grid (BJT/MOSFET C/E/S/D pins: 80 mil, roots +-120, hotspots +-200).
- Pin numbers visible and upright on transistors, FETs and 3-pin diodes.
- **Every MOSFET symbol (N or P) draws the body diode** between drain and source; reference ZXMP3A13F rev 4 / CMP-00475-4.
- Footprint name = package name only. Chip RES/CAP pads at IPC-7351B nominal. Footprint heights stay 0 (do not run `lib_update_footprint_heights_from_3d`).
- Altium 365 upload: no component templates; Name field = release `componentComment` = the MPN (symbols too: set the component Comment to the MPN before upload); nothing can be deleted through the tools, so duplicate checks come first.
- **Sources of truth:** parts in the Altium 365 workspace; skill, scripts, README and house-style md in this git repo; the project template is updated by hand.
- On schematics always link parts to the workspace components (`sch_place_vault_components`), never to scratch libraries.

## Nexar setup (no secrets)
Create a Nexar account, create an app with the authorization-code grant, redirect URL `http://localhost:3000/login` and the design scopes, set `EDA_AGENT_NEXAR_APP_ID` and `EDA_AGENT_NEXAR_CLIENT_SECRET` with `setx` (and `WSLENV` if run from WSL), sign in once with `eda-agent altium365-login` (valid 24 hours). Full steps in `README.md`. Nexar data may not be kept longer than 24 hours.

## Lessons learned
- Altium bridge drops often: `app_recover_script`. Dialogs (for example "Update From Library") block it: read them with `app_list_open_dialogs`.
- `obj_delete` of all schematic components needed an allow rule (`/permissions`, `mcp__altium__obj_delete`).
- Managed parts keep a visible Comment parameter; hide it on the instance.
- The template tool (`sch_draw_template`) cannot place managed parts: place them with `sch_place_vault_components`, read pin hotspots with `obj_query` ePin `ConnectionX/Y`, and draw wires from those coordinates.
- Rev 3 of the SUP53P06-20 symbol moved pin roots onto the grid but left the hotspots off it; the hotspot is what counts (rev 4 is correct).

## Open items
- SUP53P06-20 symbol (rev 4) has no body diode yet; confirm the N-channel layout on the first N-FET.
- ZXMP3A13F on the sheet still uses `CMP-00475-2`; update to `-4` via Update From Library.
- MMBT3904 symbol Name is still blank in Altium 365 (component Name is set).
- Switch-off checks: `symbol_pins` was switched back on in `preferences.json`.
- Annotate the sheet (`C?`, `R?` etc. are unnumbered).
- ROVS2 (27.4 k) uses the 27 k part; EEE-FC1H101P lands are IPC-derived; confirm the 575-4 banana jack hole/pad/body.
- The project template files (`HOUSE_STANDARD.md`, `README_TEXTBOX.txt`, `skills.zip`) need a manual update after repo changes.

- 2026-11-27: FAKRA 3D model alignment. Pin positions must be read from the STEP vertices (lib_link_3d_model does not centre the model); tab pad must sit under the housing plate; MB_281 `3.3` dimension runs from the hole-row centre to the tab top (tab y 4.34..5.84). Recorded as SKILL.md notes 4c/4d.

- 2026-11-27: Rule: every symbol is created with its Comment parameter hidden and every placed Comment is hidden on the sheets. Swapping placed managed parts for new components is done by place new + delete old (see reference/mcp-workflow.md). 21 components CMP-00499..00519 released with the 13 new footprints and swapped on the sheets.

- 2026-11-27: CPH3225A (SII chip EDLC) built and released as CMP-00521 (footprint EDLC3225, symbol CPH3225A-S). First upload (CMP-00520) was unusable: the files were published as work.SchLib / work.PcbLib; the file name must equal the item name. Deleted/draft items keep their names forever (AddALU_ItemsDuplicate), so a broken upload costs new names. See reference/altium365-upload.md. Also: 21 components CMP-00499..00519 swapped on the sheets, FAKRA model orientation lessons (SKILL.md 4c/4d).

- 2026-11-27: Telematic project rebuild. A 49-agent parallel run built 48 footprints (with 3D models) but crashed Altium (ADVPCB.DLL access violation) so no component was released. Rules recorded: never run Altium calls from parallel agents, throttle with pace.py (4 s), restart Altium regularly (restart_altium.sh), the user allows pressing "Send and Close" and restarting Altium after a crash. A serial, throttled build of the remaining 114 parts followed.

- 2026-11-27: Decision: publish symbols/footprints and release components from the MAIN session only; workflow workers build and verify files (their publish/release calls are refused). Restart Altium only after a real crash (no scheduled restarts).

- 2026-11-27: Default passive guideline recorded in reference/house-standard.md (capacitors MLCC 0-10 uF 1-10 % 10-50 V X7R 0603; resistors 0-1 GOhm 1 % 0.1-0.5 W 100 ppm 0603). Only house-style components count as "exists" in the workspace. KiCad ADV728X board check: added to the queue RC0603FR-07200KL (CMP-00645), C0603C120J5GACTU (CMP-00646), C0603C220J5GACTU (CMP-00647), GRM188R60J226MEA0D (CMP-00648, exception).
- 2026-11-27: Old workspace components do not count and will be re-modelled later; a new house-style one is always created. BAT54S-7-F queued as CMP-00649 (Diodes DS11005: pin 1 anode D1, pin 2 cathode D2, pin 3 common).
- 2026-11-28: Telematic rebuild: ~140 components released (CMP-00499..00655). Rule: item names unique across symbols/footprints/components; symbol clash -> `<MPN>-S`. Seven parts remain blocked on Altium's pin-table / footprint-vs-drawing checks (only the user switches checks off).
- 2026-11-30: IC symbol rules from the user's corrected NCV1117ST33T3G: body top 300 mil above the top pin and bottom 200 mil below the bottom pin; pin names and numbers Arial Bold 6 (custom font id 3, margins 50 / 100 mil), names UPPERCASE. Earlier IC symbols (telematic project, nRF9160) do not follow it yet. Also: Wuerth/other datasheets fetched with WebFetch (saves the PDF), SMB-1/SMC-1/DO-41/LED0402 etc. footprints built with a cathode bar, pad 1 = cathode, diode/LED symbols pin 1 = K.
- 2026-11-30: SKILL.md: /comp now instructs fan-out by itself: batches of 3+ parts run as one workflow (parallel research, strictly serial Altium builds, parallel offline verification); single parts inline. Altium is never driven from parallel agents.
- 2026-11-30: README text (section 15 step 9, section 14): allow rules for the publish and release tools, and the automatic workflow for lists of MPNs.
- 2026-11-30: LED symbol arrows: polylines with Solid Arrow end and Line Size Shape Smallest (LineShapeSize 0), not the default Small; all LED symbols were redone as new items. Diodes and LEDs: pin 1 = cathode, pad 1 = cathode, noted in the README text.
- 2026-11-30: Cathode marks: two TopOverlay bars (gap + outside the outline) on diode/LED footprints, reference LED0603-P2; all 27 0603 LEDs and 13 other LEDs re-released with Smallest-arrow symbols (final LED set CMP-01270..01309 plus CMP-00590).
- 2026-12-01: Switch symbols (CMP-00601 / 434153017835-S, user edit): rectangle top and bottom 100 mil beyond the outer pins, pin designators Arial Bold 6 at margin 50/0 mil, terminals 1+3 and 2+4 connected. Colour 6502151 on the user's rectangle and lines noted for decision.
- 2026-12-01: Colour decision: switch symbol uses the house colour 6438964 (#344062 = RGB 52/64/98), not 6502151; set it in Altium's colour picker via custom RGB.
- 2026-12-01: Pin designator Y margin = 0 mil on every pin of every symbol (Altium default 39.37 mil). API cannot set Y: scripts/tools/set_pin_margin_y.py patches the closed SchLib (PinVerticalMarginData); verified: Altium reads it and re-saves =0. Existing released symbols still have 39.37 mil.
- 2026-12-03: Pin length rule: other active devices (crystals, oscillators) 200 mil, 2-pin devices 100 mil (ICs 300 and BJT/MOSFET unchanged, open). Crystal symbol rules from the user's edit of ABM8G-28.63636MHZ-18-D2Y-T (CMP-01317): box around pins and glyph, vertical-pin designators rotated, pins 2 and 4 stay numbered not GND, box colour house 6438964. Rebuilt from scratch with the tools and it matched the user's edit.
- 2026-12-03: ALL pins are 200 mil on every symbol type (user), supersedes 300/100/80 mil; hotspots stay on the 100 mil grid. Skill, README text, zip updated; existing parts not changed.
- 2026-12-04: 3-pin dual diode symbol spec from the user's BAT54S edit: junction (400,0) and pin 3 hotspot (400,-300) on the 100 mil grid, pin 3 straight down; replaces the BAV99 off-grid junction.
- 2026-12-04: BAT54S screenshot confirms pin designator margin 25/0 mil and 90 degree orientation on pin 3 for 3-pin dual diodes.
- 2026-12-04: Pin length rule changed again by the user: 2-pin and 3-pin devices 100 mil, 4+ pins 200 mil (supersedes all-200 of 2026-12-03).
- 2026-12-04: Polarised capacitors (tantalum, supercaps, electrolytics): symbol EEE-1EA220SP / TP3E477M6R3C0100AS (pin 1 = +), footprint pad 1 = + with two yellow TopOverlay bars on the + side, confirmed by the user.
- 2026-12-04: upload folder id check: CMP-01320/01321 landed in Resistors by mistake (reused id); always derive componentParentFolderId from the part's folder path.
- 2026-12-07: manufacturer preference: KEMET for SMD MLCC chip capacitors, YAGEO for SMD chip resistors (when no MPN is given). Also: resistor/jumper DES shows power in mW, never current.
- 2026-12-07: default passives: KEMET MLCC 0603 X7R 10% (6.3 V min, aim 25-50 V); YAGEO RC resistor 0603 1% 0.1 W 100 ppm (user wrote KEMET for resistors: to confirm).
- 2026-12-07: YAGEO confirmed for SMD chip resistors.
- 2026-12-07: mcp-workflow: open the house PcbLib before lib_link_footprint (a failed link then lib_check_schlib crashed Altium).
- 2026-12-07: schematic symbols: pins only on the left and right edges, never top or bottom (power/ground go on the right below the signals). Reference MAX20049ATEH-VY+-S4 / CMP-01343.
- 2026-12-08: connector rules: ALL connector pins 200 mil regardless of pin count; connector body in IC style (fill 15983311, border 6438964); large connectors split into one part per row (APM6-100-01.5-L-04-0-A-FR, CMP-01349, 4 parts of 100 pins).
- 2026-12-08: mcp-workflow: 400-pad footprint recipe (compare a subset, add the rest with lib_add_footprint_pads), Samtec -footprint print URL, multi-part connector symbol recipe, Altium 365 component query paging past 2299.

- 2026-12-09: APM6 re-released as CMP-01351 with a detailed 3D model; new rule: connectors need a vendor STEP or a detailed datasheet model, and pin/pad alignment is checked in 3D bottom view.
- 2026-12-15: comp: NO DUPLICATE COMPONENTS. Look up the MPN in the workspace first; if it exists, revise that component (new revision via altium365_set_component_parameters + altium365_set_component_links on the eda-agent dev build), never release a second CMP number or a -S2 duplicate. Revising recipe in reference/altium365-upload.md.
