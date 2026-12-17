# Building components through the eda-agent MCP tools

Use this route for one-off parts or fixes. For batches from datasheet data, the ASCII importer
(`reference/ascii-format.md`, `scripts/import/`) is the alternative. Either way the result must
match `reference/house-standard.md`.

## Before touching Altium
1. Datasheet first. Download the manufacturer PDF into `<project>/scratch/ds*/` with plain `curl`
   (no spoofed user agent; if a site returns 403, ask the user to drop the PDF there). Extract text with
   `python3 ~/.claude/skills/comp/scripts/tools/extract.py <pdf> <out.txt>` run from outside the download folder
   (PyMuPDF; run without `-I`). WSL has no `pdftotext` or `jq`, and `/tmp` is wiped when WSL restarts.
2. Read the pin table, package drawing and land-pattern figure. Cite page numbers. Never use
   Comment/Description/Value from a library, distributor pages or memory as a source.
3. Work in a fresh scratch pair of libraries in `scratch/` (created with `app_create_document`). The workspace is the source of truth; there are no project libraries (`libs/`) to write to.
4. Check what is in front: `app_get_active_document`. A tool given a `library_path` of a file that is not
   open can silently act on whatever library is in front (it once ran on a project library instead, read-only).
   Open files with `app_set_active_document`.
5. Length units: `length_units` is per session and defaults to mil. A length with no unit in its name is read in the
   session unit, whatever the tool description says (1.6 became 0.04064 mm in a mil session). Set mm for footprint
   work and mil for schematic work, and after ANY switch read one coordinate back to confirm. The
   `lib_add_footprint_*` writers default to mil: pass `units: "mm"`.

## New library files
`app_create_document` kind `SCHLIB` / `PCBLIB`, `add_to_project: false` (keeps the project file clean).
Delete the default `Component_1` / `PCBComponent_1` it ships with. Set the mechanical layer scheme
once with `lib_set_mech_layers` (names, kinds, pairs; see the layer table in the standard). M5/M6 is the pair `Dimensions Top` / `Dimensions Bottom` (never the single kind "Dimensions"); after the last save run `scripts/tools/check_mech_pairs.py` on the closed PcbLib and publish only on "ok".

## Footprint recipe (2-pin chip passives and other packages)
1. `footprint_check_package` with the PackageSpec (family chip, qfp, soic, ...; dims as `[min, nom, max]`;
   `source` {document, revision, page, ref, path}). Chip fields: `body_x`, `body_y`, `lead_span_x` (L),
   `lead_length` (B), `lead_width` (W), `height` (T). QFP adds `pins`, `pitch`, `lead_span_y`, and `vendor`
   {pad_length, pad_width, pitch, span, span_y, cite}. `span` is pad centre to pad centre
   (outer extent - pad length). If the datasheet has a land page, `source.page` must be that page;
   if it has none (or only refers elsewhere) say "no land pattern for this package" in `source.ref`.
2. Datasheet drawn land pattern: render it (`datasheet_view_page`; needs `pypdfium2` in the eda-agent
   Python), build `family: custom` with `custom_pads` plus `drawing_numbers` and `drawing_dims`, run
   `footprint_compare_drawing`, read the picture, pass its `compared` id to the create call. The custom family
   builds no 3D model: link an existing STEP with `lib_link_3d_model`.
3. `lib_create_footprint_from_package` with `assembly_layer` Mechanical35, `courtyard_layer` Mechanical27,
   `drafting {"silk_width": 0.2}`, `model_3d: auto`. Four resistor footprints went through in one `items` call, but
   a five-capacitor call and then a single capacitor both crashed Altium at the pad step (access violation in
   `ScriptingSystem.DLL`). Build ONE footprint per call, and after a crash restart Altium before retrying.
4. House fixes after creation (all verified with `lib_get_footprint_primitives`):
   - `lib_move_bodies_to_layer` Mechanical13 (the STEP lands on Mechanical1).
   - `lib_delete_footprint_primitives` (always give `object_type` AND `layer`, `confirm: true`): tracks on
     Mechanical27 (0.05 mm default), text on Mechanical35 (designator belongs on M33), TopOverlay tracks on
     0805 and bigger (the tool draws two silk lines that clash with the house box).
   - Draw the house layers: `scripts/tools/fp_house.py` prints track and text items for chips from a size
     list (`fps_res.json` shows the format). `lib_add_footprint_tracks` takes ONE footprint per call (no
     `items`); arc, text, delete and pad tools do take `items`.
   - Pad corners 10%: `lib_set_pad_properties` with `footprint_name` + `pad_name`, `shape roundrect`,
     `corner_radius_pct 10`.
   - Text boxes: Altium anchors text with ~0.54 mm below and ~1.2 mm above the anchor for 1 mm text, so
     dimension text needs anchor y = line y + 0.8 or more. Check boxes in `lib_get_footprint_primitives`.
5. `lib_check_pcblib`, `lib_render_footprint` (look at the PNG; its text rotation is not reliable), then
   `app_save_document <path>`.

## Symbol recipe
- ICs: `lib_create_symbol` (parts), `lib_add_symbol_rectangle` (body BEFORE pins; fill 15983311,
  border 6438964, `line_width 1`), `lib_add_pins` (left x=0 rotation 180, right x=width rotation 0, length 200,
  type `io`/`input`/`output`/`power`, `owner_part_id`). `lib_add_pins` is refused unless the pin table check
  passes against the datasheet page (it cannot parse some tables such as ST's multi-line Table 5); only the user
  can switch that check off. Alternative the user may approve: `lib_copy_component` from a symbol already in
  their library, then restyle.
- Other parts: `lib_create_passive_symbol` (resistor, capacitor, inductor, diode, ...), then conform to the
  100 mil style with `obj_modify` (rectangle, polylines via `obj_create`, pin colour, designator position and
  font). Make one finished template and `lib_copy_component` it for siblings; only parameters change.
- Parameters: `lib_batch_set_params` sets the component fields `Designator` and `Description`, the `Comment`, and
  creates the hidden parameters `MPN` and `DES`; then `obj_modify` eParameter
  `IsHidden=false|FontId=3|Color=6438964|Location.X|Location.Y` for MPN and DES only (Comment stays hidden). Only
  DES, MPN and Comment may exist as parameters.
- Link: `lib_link_footprint` binds by NAME and checks pin/pad parity against whichever open PcbLib has that
  name first. Keep names unambiguous or close the other library.
- ALWAYS read colours and positions back (`obj_query`): `obj_modify` once reported `matched 1` and did not
  write the body fill.
- `lib_check_schlib`, then `app_save_document`.

## Faults and what to do
| Symptom | Cause / action |
|---|---|
| `ALTIUM_TIMEOUT`, "polling loop not running", `app_ping` not responding | run `app_recover_script` at once, never ask (user 2026-12-11), re-ping, then retry |
| Modal "Information ... Send and Close" (access violation in ScriptingSystem.DLL) | Altium bug; do NOT press "Send and Close" (sends a report). Close with the X / "Close"; restart Altium if it repeats; save nothing partial |
| "Trying to Reconnect to Notification Service" toast | harmless |
| `lib_add_pins`: "give datasheet" or "no column headed ..." | pin-table check; see above, never bypass. The user can switch it off (Config tab of the "EDA Agent MCP" window, or `workspace/preferences.json` key `checks_off`: `symbol_pins`). PERMISSION (user, 2026-12-09 and 2026-12-13): the agent may switch checks off itself, in code (edit preferences.json `checks_off`, see SKILL.md Never bypass a tool check) or on the Config tab, only when a check blocks a build for a stated reason, and must put it back after the build and say so |
| Footprint created but "incomplete" (pads missing after a crash) | restart Altium, delete the incomplete footprint with `lib_delete_footprint`, never save that library first, rebuild one footprint alone |
| Parallel calls | one Altium: keep writes to one library serial (each footprint tool switches the current footprint) |

## Finish
Update the `HOUSE_STANDARD.md` progress log in the skills repo root (not Rearguard) (what was built, values verified, open points), and
tell the user what was changed and what is still unverified. Do not commit scratch libraries or PDFs unless asked.

## Quirks learned 2026-11-24
- `lib_add_footprint_tracks` takes ONE footprint per call (`footprint_name`, `tracks`, `units`); `lib_add_footprint_text` takes `component_name`, `library_path`, `items`, `units`. `length_units` takes `to`, `datasheet_view_page` takes `path` (Windows path), `app_set_active_document` takes `file_path`.
- `lib_link_footprint` needs the SchLib focused (`app_set_active_document` first); `lib_add_footprint_tracks`/text need the PcbLib focused or `library_path`.
- `obj_modify` pin property `Designator_CustomPosition_Margin` only accepts a string ("250000").
- A footprint family without a model (to220) builds no STEP; use `lib_create_3d_model`, which needs CadQuery installed in the eda-agent environment (`pip install -e ".[models3d]"`, then `/mcp` reconnect).
- Tab/metal solids do not count towards the `drawing` body_x/body_y check; only role `body` does.
- `lib_create_3d_model` prisms: always give `axis` explicitly ("y": profile (x,z) over y0..y1; "x": profile (y,z) over x0..x1); without it CadQuery fails with `BRepSweep_Translation`. A `cut` solid needs `cut_from` and the same axis. The PcbLib must be the focused document. TO-220AB built this way (plastic, tab with hole, stepped leads, pin-1 dot); then `lib_move_bodies_to_layer` Mechanical13 and `lib_update_footprint_heights_from_3d`.
- 3D model builds with many leads: define one lead in `groups` and place it with `instance` {group, rot (about z, 0/90/180/270), dx, dy}; `ink`/`laser` roles are for `dot`/`text` marks only (use `white` for a cathode band box); a dot must sit >= 0.02 mm inside the face it marks. `lib_update_footprint_heights_from_3d` takes mode `raise` or `match`.
- Adding graphics to one part of a multi-part symbol: `lib_set_current_component(component_name, part=N)` first, then `lib_add_symbol_lines` (line items accept color, width). Check each part against the others (LMH6643MA part B once missed the V+/V- stubs).
- Recolouring symbols to the house colour: `obj_modify` takes ONE object_type per item (no lists); use `filter` "Color!=6438964" with `set` {"Color":6438964}, scope `lib_component:NAME` (and `NAME@2` for part 2), over eLine, ePolyline, sch_polygon, sch_arc, eRectangle, ePin; fills (AreaColor) are separate.
- Verify pad positions against land patterns by checking what each printed dimension spans (centre-to-centre, gap or outer): IND1028 was once built with the 7.2 gap read as a centre distance.

## Altium 365 (Nexar route), learned 2026-11-25 with ZXMP3A13F
- Flow that worked: one-part SchLib and PcbLib files (never upload a whole library: `lib_save_footprint_library` for the footprint; for the symbol `app_create_document` SCHLIB with add_to_project false, `lib_copy_component`, `lib_delete_component` the default Component_1, save) -> `altium365_publish_library_file` kind symbol / footprint into Components/Models/Symbols and /Footprints (preview first, then confirm) -> `altium365_release_component` with componentParentFolderId (folder id from `altium365_list_library_folders`, e.g. Components/Transistors), componentItemName, componentComment/Description, parameters [{name,value}] (do NOT pass `type`: it is an unquoted enum and the tool quotes it), symbol {id}, footprints [{id}] (revision ids returned by the publish).
- Item names are unique across symbols, footprints and components (HRID): a component named like its symbol fails with AddALU_ItemsDuplicate. Components are named CMP-NNNNN (the number is the item name, the component reads back as CMP-NNNNN-1). To find the next number, read all component names with `altium365_run_query` `desLibrary(workspaceUrl:..){components(first:2300){nodes{name}}}` and take max+1 (CMP-00474 was the last on 2026-11-25; the plain list_components tool shows only 10).
- No tool or API call deletes a symbol, footprint or component: delete by hand in Explorer. A published item cannot be renamed by the tools.
- eda-agent bug fixed locally (2026-11-25, uncommitted in the clone): `desCreateFootprint` returns `footprintId`, not `id`; patched in `altium365.py` (`publish_operation`) and `tools/altium365.py`.
- Nexar terms: data returned by the API may not be kept more than 24 h; large replies are saved by the harness under the session's tool-results folder, delete them afterwards.
- NEVER run `lib_update_footprint_heights_from_3d` (it acts on every footprint in the library; the user keeps all Height fields at 0 and relies on the STEP model). Save single documents with `app_save_document`, not `app_save_all`, when an unwanted change sits in memory.

## Swapping a placed managed part for another component (2026-11-27)
The API cannot rewrite ItemGUID/RevisionGUID and Update From Libraries only moves to the latest revision of the SAME item (and runs project-wide). To point a sheet at a new CMP-NNNNN: rename the old designator (`OLD_R1`), `sch_place_vault_components` the new part at the same x/y/rotation with the real designator (`part_id` for multipart), `sch_mirror_component` if the old one was mirrored, compare pin ConnectionX/Y old vs new, `obj_delete` filter `Designator~OLD_*`, hide Comment, save each sheet with `app_save_document`. `sch_reload_document` saves before reloading: it is not an undo.

## Never fan out Altium work (2026-11-27)
One Altium instance serves every MCP call. Running ~15 sub-agents against it at once crashed it (modal "Access violation in ADVPCB.DLL", only button "Send and Close"), made calls act on another worker's focused library, and left the bridge dead for hours. Fan out only the research (datasheet download, reading pin tables and land patterns into a JSON spec per part, curl and Python only); build, upload and release serially in ONE agent or in the main session. Reserve CMP numbers up front only if nothing else is releasing in parallel.

## Throttling and crash policy for Altium (2026-11-27, user instruction)
Altium is unstable under load, so drive it slowly and one user at a time:
- `python3 scripts/tools/pace.py 4` before every Altium MCP call sleeps until 4 s have passed since the last one (shared stamp file `~/.last_altium_call`). Use `items` to batch edits into fewer calls.
- Restart Altium ONLY after a real crash (a modal error dialog that stays, or a dead bridge): user rule 2026-11-27, no scheduled restarts. Pace the calls instead.
- No renders, 3D views or screenshots unless debugging; close finished documents, keep at most 2 open.
- Crash dialogs: the user allows pressing any button including "Send and Close" (`app_list_open_dialogs`, `app_press_dialog_button`). If the bridge stays dead: kill X2.exe, start `C:\Program Files\Altium\AD26\X2.EXE`, wait for `app_ping`, `app_recover_script`, then check which files and workspace items already exist before redoing anything.
- Research (datasheets, dimensions, pin tables as JSON specs) may fan out to many agents; every Altium call stays serial (see "Never fan out Altium work").

Sub-agents cannot publish or release to Altium 365: the Claude Code permission classifier refuses `altium365_publish_library_file` / `altium365_release_component` confirm=true from workers. Workers build and verify the SchLib/PcbLib files and write a results line per part (schlib path, DES, description, folder, footprint id, assigned CMP); the MAIN SESSION publishes and releases (user decision 2026-11-27), then reads every component back from the workspace.

- 2026-12-07: `lib_link_footprint` needs the PcbLib that holds the footprint to be OPEN (e.g. `C:\Users\Public\Documents\Altium\vay-telematic-box-chip-down\Libraries\Vay_Telematic_Box_Chip_down.PcbLib` for RES/CAP/IND house footprints): open it with `app_set_active_document` first, then re-focus the SchLib. A failed link followed by `lib_check_schlib` crashed Altium once (access violation in ADVPCB.DLL, Altium exited, unsaved edits lost): save the SchLib before the link.

- 2026-12-08 (user standing instruction): a document refused with "being edited by another Claude session" is taken over with `app_claim_document` immediately, every time; no waiting, no asking. After a rebuild, close the SchLib, rerun `set_pin_margin_y.py`, and `app_release_document` when finished if another session may want it.

## Large connectors / 400-pad footprints (2026-12-08, APM6-100, CMP-01349)
- Samtec prints: `https://suddendocs.samtec.com/prints/<family>-xxx-...-xr-mkt.pdf` (product print) and `...-footprint.pdf` (recommended PCB layout + stencil) load with plain curl; guess the `-footprint` suffix before asking the user for a PDF.
- Passing 400 custom pads inline twice (compare + create) is too large. Compare and create a small subset (corner pads, one pitch, one pitch per row, NPTH holes) with `footprint_compare_drawing` (+ `names_page`/`names_region` for A01-style names), then add the rest with `lib_add_footprint_pads` (shared fields top level, items only designator/x/y; `x_size`/`y_size`/`shape` default to 60 mil square, so set them afterwards with `lib_select_footprint_primitives` objects [{object_type pad, layer TopLayer}] + `lib_set_pad_properties selected=true`; replies are huge, read the saved file with python). Verify every pad against the formula from `lib_get_pad_geometry` (saved file).
- Unplated holes: pad with `hole_size`, `plated false`, `clear_name true`; `lib_check_pcblib` then reports "missing pad name" for them, which is expected. Column/solder-paste stencils: `paste_manual true` + `paste_top_enabled false` on the pads, rectangles via `lib_add_footprint_fills` layer TopPaste.
- Multi-part connector symbol: `lib_copy_component` from an existing symbol (avoids the pin-table check), `obj_delete` its pins/rectangles, `lib_set_symbol_parts part_count N`, rectangles with `owner_part_id`, then `lib_add_pins` with items [{pins_on_part, pins}] (length 200 and passive are defaults). Pin styling per part: scope `lib_component:NAME` for part 1, `NAME@n` for n>=2. MPN/DES stay on part 1.
- `lib_check_schlib`, save, close, `set_pin_margin_y.py`, then `lib_link_footprint` happens BEFORE the final save (parity check needs the PcbLib open).
- Release paging: `altium365_run_query` components(first:2300) stops at 2299; use `pageInfo{endCursor}` and `after:` for the rest before taking max CMP number.
- 2026-12-09 detailed connector 3D (APM6, CMP-01351): the session unit must be mm for `lib_create_3d_model` (`length_units to=mm`), else `drawing` dims are read as mil. Housing = base extrude + wall extrudes/boxes (a `cut` solid made the CadQuery bounding box void), 10-blade `groups` instanced 4 x 10 for 400 contacts, `terminals` plate height 0.09 for the tails, cylinder pickup disc, `dot` pin1 mark. `terminals` also plates the NPTH holes, which shows as pegs. Released footprints/symbols cannot change: rename (`lib_rename_footprint` needs the PcbLib focused via `app_set_active_document`, `lib_rename_component`), `lib_link_footprint`, save, upload as new names (`-R2`) and release the next CMP number.

## Altium licence - user rule 2026-12-09 (order set by the user)
- When: the Altium title ends "- Viewer" or "- No License", or `app_create_document` fails with "Client.OpenNewDocument returned Nil", or a run is about to create or edit documents.
- If the License Management tab is not open in Altium, open it ONLY via the small pull-down at the top right of Altium (the arrow next to the account icon) -> "Licenses..." (user correction 2026-12-10: the `Help|Licensing` menu is wrong, never use it; it does nothing after a restart with "No License"). The popup does not appear in `app_screenshot` and `app_ui canvas` clicks close it: take a DPI-aware full-screen capture (PowerShell, SetProcessDPIAware, CopyFromScreen) to see it, and click with a real mouse click (SetCursorPos + mouse_event; screen px = app_screenshot picture px - 11, window top-left offset). Arrow at window coords about (2545,66), "Licenses..." about 148 px below it. After a restart the EDA Agent MCP window pops up on top: minimise it first (EnumWindows, ShowWindow 6). Never `invoke_element` the menu item named " " (it is Minimize). Earlier test 2026-12-09: Use License on 7NCK-YVRG then Release, both verified after Refresh (Use: title becomes "Viewer", row shows In Use 1/1; Release: title "No License", 0/1). Refresh and Use/Release buttons: locate by screenshot (positions change with the docked panels).
- Order of licences to try (user): 1) **7NCK-YVRG**; if it is already in use, 2) **GFLK-JW5X**; if that is in use, 3) **V96V-EWVW**; otherwise 4) any other licence row that has a free seat (the company may buy new ones), in list order. A row is free when Seats reads 0/1 and it has a "Use License" button; a row at 1/1 or with the red "There are no seats available" banner is somebody else's, skip it. Never release a seat you did not take.
- CAVEAT (found 2026-12-09): 7NCK-YVRG and 9WBX-5YHP are Altium Designer *Viewer* seats (read-only, title "- Viewer"): with them `app_create_document` still returns Nil. If creating still fails after taking a Viewer seat, release it and carry on down the list (the Professional rows: GFLK-JW5X, V96V-EWVW, 3L72-JNUM, the one used to build CMP-01350) and tell the user.
- ALWAYS click the "Refresh" link (top right of the License Management page) BEFORE and AFTER every Use License / Release click, wait about 4 s, and `app_screenshot` + read the PNG each time: the page goes stale and a click on a stale row does nothing. Row order changes after a refresh (the seat in use moves to the top), so locate the row by its licence id in the new screenshot before clicking.
- Mechanics: the page is web content (buttons are not UIA controls). The docked Explorer panel hides the right side: `app_ui` action `canvas` dragging the page's horizontal scrollbar (args x 900, y 1480, to_x 1500, to_y 1480, relative_to window) folds it away. Then click with `app_ui` `canvas` (relative_to window; picture pixels = screenshot pixels, i.e. displayed coordinates x 1.04): Refresh about (1586, 327); the buttons are in a column near x 1520 (Release / right button) and x 1510 (Use License), y = row centre (first row about 655, rows 111 px apart).
- Verify after each action: title ("Altium Designer Professional (26.12.2)" vs "- Viewer" vs "- No License"), the row's Seats (1/1 In Use or 0/1) and the heading ("You are using N licenses" / "You are not using a license").
- Bring Altium forward YOURSELF (user, 2026-12-10: "you should be able to do this yourself, just click an Altium icon at the bottom"), and be persistent: never ask the user to do it. Altium's main window can be left restored at a TINY size (about 140x150 px at the screen centre, only File/View/Project/W/Help showing, mistaken for the EDA Agent window): list the windows of the Altium process (EnumWindows + GetWindowThreadProcessId, print title and rect), then `ShowWindow(hwnd, 3)` (maximise) + `SetForegroundWindow` on the one titled "License Management - Altium Designer ...". The EDA Agent MCP window is separate (title "EDA Agent MCP"; it is usually already iconic). Maximised on a 2560x1600 screen (screenshot shown at 2420x1512, multiply by 1.06): Refresh (2451,318); first licence row Use License / Release (2375,648); rows about 116 px apart (display y 611, 765, 875, 985, 1095). Refresh, screenshot, click, wait about 8 s, Refresh, screenshot: V96V-EWVW went from 0/1 to In Use 1/1 with the title "Altium Designer Professional" on the first click.
- Do NOT release the seat (user, 2026-12-13: "don't release the licence, just take a license and keep it"; the admin panel auto-releases every licence after 1 h of no activity). Take a seat when needed and keep it; if Altium shows "No License" later, take one again.
- After an Altium restart the bridge loop is gone: `app_recover_script` restarts it (worked 2026-12-09 with no help from the user).

## Notes 2026-12-09 (APF6-100-03.5-L-04-0-A-TR -> CMP-01352, 400 pins, 4-part symbol)
- UNITS TRAP: the session unit decides every unscaled length. `length_units to=mm` before footprint work with mm numbers, `to=mil` before symbol work. A 400-pad footprint was first built 25.4x too small (mm read as mil); the pad read-back (`lib_get_pad_geometry`, x 0.798 instead of 31.4325) showed it. Always read one pad back in the unit you expect.
- Huge custom footprints: `lib_create_footprint_from_package` with ONE custom pad (check off), then `lib_add_footprint_pads` per row (`units mm`, pad keys designator, x, y, x_size, y_size, shape round; NPTH: plated false, hole_size, empty designator). `lib_add_pins` with `pins_on_part` keeps each pin dict short.
- `lib_create_3d_model` terminals plate also plates NPTH holes: cut them with `cut` cylinders (cut_from the housing).
- `lib_set_mech_layers` kind names: "<Kind> Top/Bottom" for every pair, M5/M6 included: `Dimensions Top` (M5, name "Top Dimensions") with `Dimensions Bottom` (M6, name "Bottom Dimensions") in the SAME call. (Until 2026-12-16 this note said the single kind "Dimensions"; that left M5/M6 out of the component layer pairs, so a placed footprint showed M5 as a plain mechanical layer. Fixed footprints are revised with `altium365_update_library_file`.) Check the pair offline: the PcbLib `Library/Data` stream must hold `MECHPAIRnL1=MECHANICAL5|MECHPAIRnL2=MECHANICAL6`.
- Set pin margin Y with `set_pin_margin_y.py` AFTER the last SchLib save and close; any later save by Altium undoes it (re-run it, then copy the file to the upload name).
- Config window of "EDA Agent MCP" (PID of Altium, DPI-aware PowerShell: ShowWindow 9, SetForegroundWindow, capture, SetCursorPos+mouse_event click) can switch "Footprint vs drawing" / "Symbol vs pin table" On/Off; window rect from GetWindowRect (DPI-aware), button = image offset + window origin.
- Licence: keep the seat until the component is released (user, 2026-12-09), then (superseded 2026-12-13: do not release, see above) Release (Refresh before and after); V96V-EWVW showed "In Use" and went to 0/1 and "No License" after Release.
- "Footprint vs drawing" live check wanted a drawing_dims entry for 0.635, 2.2, 2.4, 0.356 although offline drawing_dims.py flagged only 2.4: unresolved; the user had me switch it off for this build, switched back ON after.
- Open item: stencil apertures (0.330 x 0.838 rect per pad, 0.125 thick) NOT built; pads use their default round paste.
- 2026-12-09 (user): MINIMISE the "EDA Agent MCP" window before any click in Altium's main window. With it on top, Use License clicks silently did nothing (three tries); after minimising it worked. PowerShell: `ShowWindow(hwnd,6)` (hwnd from EnumWindows, title "EDA Agent MCP"); bring it forward (ShowWindow 9) only for the Config tab.

## Licence click: lock screen and capture pitfalls (2026-12-10/11)
- `cap.ps1`-style full-screen capture needs an output path argument; if it fails with "The handle is invalid", the Windows session is LOCKED (check `Get-Process LockApp`). Clicks then go to the lock screen, not Altium: `app_ui` refuses with "active window belongs to process <LockApp>". Never try to unlock; tell the user, leave the seat held and say so, and finish the Release when they unlock.
- `app_screenshot` still captures the Altium window while the screen is locked, but a locked session cannot be clicked. The Altium window can sit at (-11,-11) with picture size 2582x1550: screen point = picture point - 11. Always verify with a fresh screenshot after the click.
- Builder sub-agents may leave documents open (the template SchLib was open in Altium after the batch): close them with `app_close_document` before the licence step so License Management is the active tab.

Auditing a workspace symbol or footprint when `sch_place_vault_components` / `lib_get_vault_component` return NOT_FOUND_IN_VAULT (learned 2026-12-16 on CMP-00601, even with Altium connected to the workspace): query `desLibrary{components(where:{comment:{eq:"<MPN>"}}){nodes{details{symbols{name dataDownloadUrl imageFullSizeUrl} footprints{name dataDownloadUrl}}}}}`, curl the `dataDownloadUrl` (a zip holding the .SchLib / .PcbLib) and the PNG, unzip into a scratch folder and read it offline (olefile: `<name>/Data` records; 10 units = 100 mil) or open it with `app_set_active_document`. The downloaded house footprint is also what `lib_link_footprint` needs for pin/pad parity when rebuilding a symbol.
