---
name: comp
description: Create, regenerate or fix a component for the Rearguard house libraries - a schematic symbol (SchLib) and a PCB footprint (PcbLib) built to the house standard (colours, 100/200 mil pins, parameters, mechanical layers M5-M38, overlay and line widths, IPC-7351 lands, naming), live through the eda-agent MCP tools (the only method; Import.pas is retired). Use when the user gives an MPN or datasheet and asks for a symbol, footprint or "component", asks to check or restyle an existing library part against the house standard, or asks about the project-template README text. Read reference/house-standard.md first; reference/mcp-workflow.md for the workflow.
user-invocable: true
---

# comp - house-standard components

Goal: every symbol and footprint that leaves this workflow looks and behaves the same, comes from the
manufacturer datasheet, and imports into Altium without hand fixing.

## Non-negotiables
- **Datasheet first.** Fetch the manufacturer PDF (plain `curl`; if blocked, ask the user to drop it in
  `scratch/ds*/`), read the pin table, package dimensions and land-pattern page, and cite page numbers.
  Library Comment/Description/Value, distributor pages and memory are only hints to find the datasheet.
- **House standard is the spec.** `reference/house-standard.md`. Where an older note disagrees (1 mm grid,
  5 mm pins, 3 mm pitch, `#073763`, light-grey resistor fill) the house standard wins.
- **PIN LENGTH: 100 mil for every 2-pin device (R, C, L, 2-pin diodes, LEDs, ...); 200 mil for everything with 3 or more pins (3-pin ICs and regulators, transistors, dual diodes, 4-pin crystals, connectors, switches, ...)** (user rule 2026-12-08, supersedes the 2026-12-04 rule that gave 3-pin parts 100 mil; see house-standard.md, Pin length rule). The hotspot stays on the 100 mil grid.
- **No pins on the top or bottom edge of any schematic symbol: every pin sits on the left or right edge** (user rule 2026-12-07; bottom pins make messy wires on the sheet). Power/ground pins go on the right below the signals, with a one-row gap, and the body ends 200 mil below the lowest pin (reference MAX20049ATEH-VY+-S4 / CMP-01343).
- **Connector symbols: the rectangular body follows the house style like an IC body (fill 15983311, border 6438964, same line width), pins 200 mil, ALL PINS ON THE RIGHT EDGE ONLY, body exactly 700 mil wide (x 0..700), top edge 200 mil above the top pin and bottom edge 200 mil below the bottom pin, pins 1..N top to bottom at 100 mil pitch** (user rule 2026-12-10, supersedes the left/right split of 2026-12-08; geometry in house-standard.md, Connector symbols). Connectors with many pins are split into parts by row (user decision 2026-12-08, first case APM6-100-01.5-L-04-0-A-FR).
- **Connector 3D models (user rule 2026-12-09): look for the manufacturer's STEP online first (try curl, vendor site, SnapEDA/Ultra Librarian links); if none can be downloaded, model every visible detail from the PDF datasheet with `lib_create_3d_model` (housing walls/cavity, contacts, pickup pad, latches, pegs, pin-1 mark), never a plain slab. ALWAYS check pin/pad alignment with the model: `terminals` plate on every land, then `obj_switch_view` 3d `bottom` (or 2D) and read the review PNG. Unplated holes (NPTH) are real holes with hole size = copper size, plated false.**
- **Polarised capacitors (tantalum, supercaps, electrolytics): pin 1 = +, the EEE-1EA220SP / TP3E477M6R3C0100AS symbol, pad 1 = +, two yellow TopOverlay bars on the pad 1 side mark the + side** (user rule 2026-12-04, house-standard.md, Polarised capacitors).
- **Default passives when no MPN is given: KEMET SMD MLCC 0603 X7R 10 % (6.3 V minimum, aim for 25-50 V); YAGEO RC SMD chip resistor 0603 1 % 0.1 W 100 ppm/degC** (user rules 2026-12-07, YAGEO for resistors confirmed; house-standard.md, Default passive selection).
- **Pin names of unused-function pins stay as numbers** (crystal pins 2 and 4 are NOT named GND: the engineer may wire them differently).
- **N-channel MOSFET symbols draw the DRAIN on top, source at the bottom; P-channel draw the SOURCE on top, drain at the bottom** (user rule 2026-12-08; current flows source to drain in a P-FET). Body diode follows: N-FET anode on source, cathode on drain. Reference: BSN20BKR (scratch/work_bsn20bkr.SchLib).
- **When another Claude session holds a document ("being edited by another Claude session"), take it over with `app_claim_document` and carry on, always** (user standing instruction 2026-12-08). Do not wait out the 10-minute idle release and do not ask again.
- **Every MOSFET symbol, N- or P-channel, draws the body diode** between drain and source (user rule 2026-11-26; reference ZXMP3A13F rev 4 / CMP-00475-4, see house-standard.md). JFETs have none.
- **Every pin's hotspot (wire end, ConnectionX/Y) on the 100 mil grid** (user rule 2026-11-26); the body end may be off grid (the older BJT/MOSFET glyph, C/E/S/D 80 mil pins with roots +-120 and hotspots +-200, predates the 2026-12-08 rule and is redrawn with 200 mil pins: see house-standard.md, Pin length rule). Verify ConnectionX/Y with obj_query ePin, not Location.
- **The Altium 365 workspace is the source of truth** (user decision 2026-11-26): existing symbols, footprints and components are read from the workspace (`altium365_run_query`, `sch_place_vault_components`), and the finished part goes back to the workspace (step 8). The project template has no `libs/` library files any more; do not create or write project libraries. Build each part in a FRESH scratch pair of libraries in `scratch/` (`app_create_document`, e.g. `work.SchLib` / `work.PcbLib`), and delete them once the part is uploaded and the user has accepted it.
- **Footprint name = package name only** (`SMB`, `SOT26`, `D0008A`, `CP-32-12`, `T3255Y-8`, `IND1028`, `RES0603`); never add the MPN.
- **Capacitor symbols copy the user's reference layout** (exact geometry in house-standard.md; the workspace symbol of `GRM31CR72A105KA01L`, CMP-00477, has it): build it with that geometry in the scratch library, then set MPN/Comment/DES/description/footprint.
- **IC symbols: body top 300 mil above the top pin, bottom 200 mil below the bottom pin; pin names and pin numbers Arial Bold 6 (custom font id 3, name offset 50 mil, number offset 100 mil), pin names UPPERCASE** (user rule 2026-11-30, details in house-standard.md, Chip (IC) symbols).
- **LED symbols: the two light arrows are polylines with Solid Arrow end, Line Small and Line Size Shape SMALLEST (`LineShapeSize` 0)**, never the default Small (user rule 2026-11-30, house-standard.md, LED glyph).
- **Pin designator Y margin must be 0 mil on every pin of every symbol** (user rule 2026-12-01). The API cannot set it: after the last save, with the SchLib closed, run `scripts/tools/set_pin_margin_y.py <file>`; see house-standard.md.
- **Never bypass a tool check** (pin table, footprint vs drawing). If a check blocks you, say what differs and
  let the user decide; only the user switches checks off. ONE standing exception (user, 2026-12-09: "you may switch off Symbol vs pin table, whenever u need it"): you may switch off "Symbol vs pin table" yourself, only when it blocks `lib_add_pins` because it cannot parse the datasheet table (state the datasheet pin table you verified by eye, with page, in the same message), and you switch it back ON as soon as the build is done and say so. Do it on the Config tab of the "EDA Agent MCP" window with the UI tools (screenshot, click, screenshot to verify), never by writing `preferences.json`. Every other check (footprint vs drawing, ...) stays the user's.
- **Every symbol is created with its `Comment` parameter hidden** (`IsHidden` true, text = the MPN) and it is read back before upload (`obj_query` eParameter Name=Comment, property IsHidden). On sheets, hide every placed Comment too: `obj_modify` eParameter filter `Name=Comment` set `IsHidden` true, per sheet, then save (user rule 2026-11-27).
- **Drive Altium slowly and alone**: one worker at a time, `scripts/tools/pace.py` between calls, restart Altium only after a real crash, press crash dialogs and carry on (see `reference/mcp-workflow.md`, throttling and crash policy).
- **Altium licence (user rule 2026-12-09, order set by the user):** when Altium shows "- Viewer" or "No License" in the title, or `app_create_document` fails with "OpenNewDocument returned Nil", or before any run that has to create or edit documents, open the License Management tab if it is not open, then take a licence in this order: 1) 7NCK-YVRG, 2) GFLK-JW5X if 7NCK-YVRG is already in use, 3) V96V-EWVW if that is in use too, 4) any other row with a free seat (the company may buy more). Always click Refresh before AND after every Use License / Release click and screenshot to verify. Release the seat you took as the LAST step, after the component is released and read back. Procedure and caveats: `reference/mcp-workflow.md`, Altium licence.
- **Verify by reading back.** Colours, positions and font ids written with `obj_modify` must be queried back.
- **Be honest about unverified items** (values taken from a part-number code, assumed 3D standoff, etc.).

## Choose the route
| Situation | Route |
|---|---|
| One part, a fix, or a restyle of an existing symbol/footprint | MCP tools: `reference/mcp-workflow.md` |
| A batch of parts, any size | The same MCP route, in chunks of 25 (copy a template symbol for similar passives; recipe in `reference/altium365-upload.md`, Series batches of passives). Import.pas / ASCII files are NOT used (user decision 2026-11-24) |
| Package family supported by the footprint tool (2-pin chip, QFP, SOIC, QFN, ...) | `lib_create_footprint_from_package`, then house fixes |
| Datasheet draws its own land pattern | custom pads + `footprint_compare_drawing` (see workflow) |

## Steps
1. Identify the part: MPN exact (orderable), package, datasheet URL/PDF. Ask if the MPN is ambiguous.
2. Download and read the datasheet. Record: pin table (per package column), package dims `[min, nom, max]`,
   land-pattern page or "none".
3. Decide the symbol type: IC (200 mil pins, 1500 mil body, `#CFE5F3`) or other (100 mil pins for 2-pin parts, 200 mil for 3+ pins, existing glyph style).
   Group IC pins by function, Part A signals / Part B power.
4. Build the footprint, apply the house layer rules, check and render it (`scripts/tools/fp_house.py` for 2-pin chip passives).
5. Build the symbol, set `MPN` and uppercase `DES`, the component Comment (`obj_modify` eSchComponent `Comment.Text`) = the MPN, kept hidden (it fills the symbol's Name field in Altium 365 and cannot be changed after upload), description; link the footprint.
6. Run `lib_check_schlib` / `lib_check_pcblib`, read back styles, save only the scratch files (never a project library).
7. Log the work in the project's `HOUSE_STANDARD.md` (built, verified values with sources, open points).
8. Upload to Altium 365 through Nexar from the MAIN session (never from sub-agents), automatically, when `altium365_check_setup` is ok: publish the symbol and footprint into `Components/Models/Symbols` / `Footprints` and release the component as the next `CMP-NNNNN` in the best-matching `Components/...` folder (e.g. a MOSFET goes to `Transistors`), parameters MPN and DES only, and ALWAYS `componentTypeId` = the type (Category) matching the folder, e.g. Resistors BE30497E-DB9B-4372-9BD8-D8B836B18EBD (user rule 2026-12-09; ids in `reference/altium365-upload.md`, section CATEGORY; the folder alone leaves Category 'Uncategorized' and it cannot be changed after release). Follow `reference/altium365-upload.md` exactly (duplicate checks first; nothing can be deleted afterwards).

## Files
- `reference/house-standard.md` - the full standard (colours, symbols, parameters, layers, rules, naming).
- `reference/mcp-workflow.md` - tool recipes, order of operations, gotchas and faults.
- `reference/altium365-upload.md` - the automatic Altium 365 upload (Nexar): checks, order, folder choice table, pitfalls.
- `reference/ascii-format.md` - RETIRED: Import.pas and the ASCII format are not used (kept for history only).
- `reference/readme-textbox.txt` - current text for the project-template README text frame (edit it when the standard changes, and keep blank lines between groups so it reads in an Altium text box).
- `scripts/import/` - RETIRED, do not run. Contents: `Import.pas` (PATCHED: layers Mechanical17-32, house dark blue `$624034` on all schematic objects, line-width fix; original kept as `Import.pas.orig`, diff in `Import.patch`; untested in Altium), `ImportForm.*`, `Import.PrjScr`, and the old generator prompts in `commands/` (they still describe the superseded mm geometry). Write ASCII files in mils using `reference/house-standard.md`, section "Values in mils".
- `scripts/tools/` (run with plain `python3`, not `-I`; PyMuPDF is in the user site packages):
  - `extract.py <pdf> <out.txt>` - PDF to text with `=====PAGE n=====` markers.
  - `fp_house.py <sizes.json> <out.json>` - house-layer primitives for 2-pad chip footprints. Input is a JSON ARRAY of
    `{"name","px","pl","ph","cx","cy","bl","bw"}` in mm: px = pad centre x, pl = pad length, ph = pad height,
    cx/cy = IPC courtyard half-sizes, bl/bw = body length and width (see `fps_res.json`). Output is a list of
    `{name, cx, cy, tracks[{x1,y1,x2,y2,width,layer}], texts[{text,x,y,size,layer[,rotation]}]}` in mm, ready to paste
    into `lib_add_footprint_tracks` / `lib_add_footprint_text` (pass `units: "mm"`). It reproduces the house 0603.
  - `set_pin_margin_y.py <file.SchLib>` - sets the pin designator vertical margin (Y of Margin X/Y) to 0 on every pin of a CLOSED SchLib (same-size patch of the PinVerticalMarginData stream).
  - `symp.py [out.json]` - EXAMPLE ONLY: pin-item list for one 48-pin STM32 (shape of `lib_add_pins` items: mil,
    length 200, pitch 100, x 0/1500, rotations 180/0, types io/input/output/power). It is not a generic generator and
    its layout is not the final STM32 symbol.

## Fan-out and workflows (automatic when /comp is used)
Invoking /comp is the user's opt-in to multi-agent orchestration: use the Workflow tool and sub-agents without being asked, as below.
- **Every run, even for one part (user rule 2026-12-09, "please always do this when possible"):** fan out read-only research sub-agents in parallel (the datasheet via the manufacturer site, the datasheet via mirrors and distributors, a reader of house-standard.md and of the sibling part's build). They never call Altium (Altium is single-threaded: one call at a time, paced, from the main session or from one build agent) and never publish or release. Several parts: the workflow below.
- **Several parts (3 or more MPNs, a BOM, a project, a folder of old components):** run ONE workflow with these phases.
  1. **Research, parallel** (up to about 12 agents at once, one per part): find and fetch the datasheet (WebSearch, then WebFetch or curl), extract pin table, package dimensions, land pattern, ratings and polarity to a JSON file under `scratch/ds*/` with page citations. No Altium calls. Cathode/pin-1 polarity must come from a datasheet the agent actually obtained; otherwise the part is `blocked`.
  2. **Build, strictly serial** (one agent at a time, a chain of batches of about 12 parts): all Altium MCP calls, with `scripts/tools/pace.py` before each call. NEVER run Altium calls from parallel agents: that crashed Altium. New footprints are built once and reused.
  3. **Publish and release**: the builder or the main session (only if the user has allowed `altium365_publish_library_file` and `altium365_release_component`, otherwise the main session does it), with the reserved CMP numbers.
  4. **Verify, parallel allowed** (no Altium, API and file reads only): offline check of every saved SchLib, workspace read-back of name, comment, footprint and parameters, duplicate check.
- Give every worker the full rules (this skill's files), the batch file, and a results file to append to; keep the main session for decisions and the final report. Workers never ask questions: they decide, record assumptions, and block a part rather than guess.
- If the Workflow tool is not available, use the Agent tool in the same phases (research agents in parallel, build agents one after another).

## When the standard changes
Update `reference/house-standard.md`, the project `HOUSE_STANDARD.md` and `reference/readme-textbox.txt`
together, and say so in the log. Existing parts are not silently changed.

## Getting blocked datasheets (curl first; research sub-agents may try the other routes in parallel)
0. The WebFetch tool: we-online.com `.../components/products/datasheet/<ORDERCODE>.pdf` answers curl with 403 and a bot page, but WebFetch of the same URL returned the real PDF (150060AS73220, 2026-12-09). Check the file is `%PDF` and that the order code is in the title block; read it with PyMuPDF (`python3 -W ignore`, `import pymupdf`) and render page 1 to read the land pattern yourself.
Many vendor sites time out or 403 from WSL. Try in this order, and check `head -c4` is `%PDF`:
1. Plain `curl -sL --http1.1 -A "<browser UA>"`; analog.com times out entirely.
2. LCSC: fetch `https://www.lcsc.com/product-detail/<Cxxxx>.html` (find the C-number with WebSearch), grep it for `datasheet.lcsc.com/datasheet/pdf/<hash>.pdf`, then curl that with `-e https://www.lcsc.com/` (this gave MAX96717 and ADV7280).
3. ADI/Maxim package outline and land pattern drawings: `https://mds.analog.com/api/public/content/tqfn_<doc-number>.pdf` (e.g. 21-100156 outline, 90-100067 land pattern); pick the package-family prefix that matches.
4. Mirrors found by WebSearch (ariat-tech.com/datasheet/..., oemstron, pneda). we-online.com returns 403; the WE-TPC catalogue on media.digikey.com has no land pattern, the single-part PDF does.
4b. Rosenberger: product page `products.rosenberger.com/radio-frequency/connectors/<articleId>/...` lists `/_ocassets/db/<MPN>.pdf` (datasheet), `/_ocassets/mb/MB_<n>.pdf` (PCB layout drawing) and the STEP at `/_stpfind/?articleId=<articleId>` (curl -L follows the redirect). Molex STEP downloads are blocked from WSL: build the model with `lib_create_3d_model` from the catalog drawing or ask the user to download it.
4c. Orienting a manufacturer STEP (right-angle parts): `lib_link_3d_model` does NOT centre the model; the STEP origin lands on the footprint origin, so pin positions must be read from the STEP itself. No CadQuery in WSL: parse `VERTEX_POINT` -> `CARTESIAN_POINT` with numpy, list the vertices at the PCB-side extreme (pin tips), find pin centres in the board plane, then pick rotation_x/y/z and offset_x/y (minus the pin-centre coordinate) so they land on the pads; offset_z (mm) = how far the housing underside sits above the model's z. Read back `lib_get_footprint_primitives kinds=body` (bbox, standoff, overall height) and check the pin/leg positions against the pads. Make the long side of the housing plate cover any solder-tab pad (a tab outside the housing means the model is flipped end for end). Redraw M19/M27/M35/overlay/M5 from the final body bbox, never before.
4d. Vendor PCB-layout drawings: render at 300 dpi and read each dimension arrow's two end points (PyMuPDF `get_pixmap(clip=...)`); a dimension such as `3.3` can run from a hole-row centre to a pad edge rather than from the footprint centre. Check that no pad overlaps another net's pad before saving.
5. mouser.com / octopart / digikey / alldatasheet return bot pages (13 KB HTML or 403): do not bother.
Save into the project's `scratch/ds-*/` folder, then ask the user only if all of these fail.

## Route notes learned 2026-11-22
- `lib_create_ic_symbol` / `lib_create_symbol_in_parts` check pins against the datasheet text; a pin table that groups pins ("23, 24, 25 AIN4 to AIN8") fails the check. Do not bypass: copy the user's own symbol with `lib_copy_component` (user chose this route), verify pin numbers/names against the datasheet table, then restyle (rectangle 0..1500, fill 15983311, line/pins/params 6438964, pin types per datasheet, DES uppercase).
- Custom footprint: `footprint_compare_drawing` (package with `custom_pads`, `drawing_numbers`, `drawing_dims`, region) returns `compared`; put `"compared"` INSIDE the `package` dict in `lib_create_footprint_from_package` together with the same `drawing_dims`. Custom family (and families the tool does not model, e.g. to220) builds no 3D model: build it with `lib_create_3d_model` (CadQuery is installed; this is THE route, no more throwaway TMP footprints). Focus the PcbLib first. Give `footprint_name`, `source`, `drawing` {body_x, body_y, height as printed, [min,max] or [0,max]} and `solids` read off the datasheet drawing: boxes, extrudes, prisms (ALWAYS set `axis` "x" or "y"), cylinders, `cut` solids with `cut_from`, `dot`/`text` marks, roles body/metal/nickel/tin/ink. Model every visible detail (leads with shoulders, tab and hole, chamfers, pin-1 mark), not a box. Read the `review` PNG, then `lib_move_bodies_to_layer ["<fp>"] Mechanical13` (leave the Height field at 0; do not run `lib_update_footprint_heights_from_3d`). Fall back to the TMP-footprint + `lib_link_3d_model` trick only if CadQuery fails.
- After a tool-built footprint: delete M27 tracks (0.05 wide) and the M35 `.Designator` text with `lib_delete_footprint_primitives` (object_type track/text, layer, confirm), re-add M27 at 0.1 mm, M19 body outline, M37 centre cross, M5 dimensions, `.Designator` on M33, set every pad to 10% corners (`lib_set_pad_properties` with `footprint_name`, `corner_radius_pct` and `items:[{pad_name}]`; the reply is long for QFNs).
- Tool signatures: `lib_add_footprint_tracks(footprint_name, tracks, units)`; `lib_add_footprint_text(component_name, library_path, items, units)`; `lib_link_footprint(component_name, footprint_name, footprint_library)`; `lib_link_3d_model(component_name, model_path, rotation_z)`; `lib_move_bodies_to_layer(footprint_names, layer)`; `lib_rename_footprint`; `obj_modify` items use `set` (not properties) with `scope: "lib_component:<name>"`, pin type via `Electrical` (`io`, `power`, `output`, `input`, `passive`); `obj_delete` of library parameters fails.
- Pin 1 orientation for datasheet pad layouts that do not number pins: use the datasheet's top-view pin diagram and state the assumption.
- Fonts: a symbol made with `lib_create_symbol` + `lib_batch_set_params` gets the default font for new MPN/DES parameters, not the house one. Always set `FontId` through `obj_modify`: MPN and DES `FontId 3` (Arial Bold 6, check with `obj_get_font_spec`), designator `FontId 4` (Arial Bold 8), colour 6438964, then read back with `obj_query ... properties [FontId, Color]`.
