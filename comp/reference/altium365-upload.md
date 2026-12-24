# Upload a finished part to Altium 365 (Nexar route)

Runs as the LAST step of /comp, by itself, when `altium365_check_setup` returns ok. If it does not, say so
in one line and skip (the part stays in the scratch libraries). Setup: README text box section 15.
Needs the eda-agent footprint fix (`desCreateFootprint` returns `footprintId`). Reported upstream as https://github.com/salitronic/eda-agent/issues/458 and marked DONE (2026-11-27): it ships in a newer eda-agent; the local clone (49+ commits behind origin/main) gets it with `server_update` (ask the user first; the update also changes tool behaviour).

## Preconditions (check every time)
1. The part passed `lib_check_schlib` / `lib_check_pcblib`, the symbol links to the footprint, pin/pad parity ok.
2. `altium365_check_setup` ok. Workspace URL from `altium365_list_workspaces` (one workspace: use it).
3. Parameters: ONLY `MPN` and `DES` (user decision 2026-11-25, no Manufacturer or others). Do not pass `type`.
   Description = the symbol description. `componentComment` = the MPN (it fills the component's Name field in Altium 365; user requirement 2026-11-26).
4. Never upload a whole library: one SchLib and one PcbLib per part, written to `scratch/upload/` (throwaway files: delete `scratch/upload/` and the scratch work libraries right after the release is read back, no wait for acceptance; the workspace is the source of truth)
   (footprint: `lib_save_footprint_library`; symbol: `app_create_document` SCHLIB with add_to_project false,
   `lib_copy_component`, `lib_delete_component` Component_1, save).

## Duplicate checks (read-only, before anything is sent)
- Component: `desLibrary{components(first:2300){nodes{name}}}` via `altium365_run_query`. If a component with the
  same MPN parameter already exists, STOP and ask (updating = new revision, `altium365_set_component_parameters`).
- Footprint: if a footprint item with the same name (package name, e.g. `SOT23`) already exists
  (`desLibrary{footprints(first:2000, where:{...})}`), REUSE its revision id instead of publishing again.
  Item names are unique across symbols, footprints and components, so never publish a second one.
- Symbol item name = the MPN. The component can NOT also be named the MPN (HRID clash): components are named
  `CMP-NNNNN`.

## Order
1. Folder ids: `altium365_list_library_folders`, match by PATH (never hard-code ids). Symbol folder
   `Components/Models/Symbols`, footprint folder `Components/Models/Footprints`, component folder from the table below.
2. `altium365_publish_library_file` kind symbol (folder Symbols, name = MPN) and kind footprint (folder Footprints,
   name = footprint name): preview, then `confirm=true`. Keep the returned ids (revision ids).
3. Next component number: take the highest `CMP-NNNNN` (five digits) from the names query, +1 (on 2026-11-25 the
   last was CMP-00474, ZXMP3A13F became CMP-00475). If the release answers `AddALU_ItemsDuplicate`, add 1 and retry.
4. `altium365_release_component` with workspaceUrl, componentParentFolderId, componentItemName `CMP-NNNNN`,
   componentComment (= MPN), componentDescription, parameters [{name:"MPN"},{name:"DES"}], symbol {id}, footprints [{id}].
   Preview, then `confirm=true`.
5. Verify: `altium365_get_component` (name `CMP-NNNNN-1`, only MPN and DES), and offer the Explorer check.
6. Log in `HOUSE_STANDARD.md` in the root of the skills repo (never in the Rearguard project folder): item names, folders, date. Report in two lines.

## Choosing the component folder (best match, decide from the part, never ask unless truly ambiguous)
Workspace paths under `Components/`; choose by the part's function (datasheet), most specific first:

| Part | Folder |
|---|---|
| BJT, MOSFET, JFET, IGBT, digital transistor | `Transistors` |
| Diode, Zener, TVS, Schottky, rectifier | `Diodes` (LED: `Diodes/LED`; vehicle ECU diodes: `Diodes/Diodes_vay_ecu` only if the user says so) |
| LED, photodiode, optocoupler, display | `Optoelectronics` |
| Resistor, thermistor, varistor | `Resistors` |
| Capacitor (ceramic, electrolytic, tantalum) | `Capacitors` |
| Inductor, ferrite bead, choke | `Inductors` |
| Filter, EMI filter, common-mode choke | `Filters` |
| Fuse, PTC fuse | `Fuses` |
| Crystal, oscillator, resonator | `Crystals&Oscillators` |
| Relay | `Relays` |
| Switch, button | `Switches` |
| Transformer | `Transformers` |
| Battery, holder | `Batteries` |
| Audio parts | `Audio` |
| RF parts, antennas, RF connectors, baluns | `Radio&RF` |
| Connector, header, jack, socket | `Connectors` (harness connectors/terminals: `Harness components/...`) |
| Regulator, buck/boost, LDO, PMIC, converter modules | `Integrated Circuits/Power Supply` |
| Op amp, comparator, instrumentation amp | `Integrated Circuits/Amplifiers` |
| Microcontroller, SoC, FPGA, processor | `Integrated Circuits/Processors` |
| Memory (flash, SRAM, DRAM, EEPROM) | `Integrated Circuits/Memory` |
| Interface/transceiver (CAN, LIN, UART, SerDes, USB, Ethernet PHY, video decoder/serializer) | `Integrated Circuits/Interface` |
| Logic gates, level shifters, buffers | `Integrated Circuits/Logic` |
| Gate/motor/LED drivers, load switches | `Integrated Circuits/Drivers` |
| Clock generators, PLL, timers, RTC | `Integrated Circuits/Clock&Timing` |
| Sensors (temperature, IMU, current, pressure) | `Integrated Circuits/Sensors` |
| Wi-Fi, BLE, cellular, GNSS modules/ICs | `Integrated Circuits/Wireless` |
| Mechanical parts, hardware | `Mechanical` |
| Test points, jumpers, misc hardware | `Miscellaneous` |
| Anything else or unclear | `Uncategorized` |
Say which folder was chosen and why in the report (one line). The folder list can change: always confirm the path
exists in `altium365_list_library_folders` and fall back to `Components/Uncategorized` if it does not.

## Pitfalls (all met on 2026-11-25)
- No tool and no API call deletes or renames a symbol, footprint or component. A wrong upload has to be removed
  by hand in Explorer, so run the duplicate checks and use the right names the first time.
- `altium365_list_components` shows only 10 components; read names with `altium365_run_query` as above.
- Nexar data may not be kept more than 24 h: large replies are saved in the session's tool-results folder; tell
  the user to delete them (they cannot be deleted from the session).
- Explorer's list does not refresh by itself after an upload: press its refresh button before checking.

## Duplicate check detail (learned with MMBT3904, 2026-11-25)
`desLibrary{components(first:5, where:{name:{eq:"<MPN>"}}){nodes{id name}}}` also matches components whose MPN/name field
is the MPN, even when their item name is CMP-xxx (MMBT3904 was already CMP-014-00026 in the workspace, from a vendor
library). If it returns anything, read it with `altium365_get_component` and STOP: report it to the user and ask
(reuse, update as a new revision, or upload anyway under a new CMP number). Do not upload a second component silently.
The footprint/symbol `eq` filter did not find items that exist (names carry a revision suffix), so for those compare with
the folder contents in Explorer or use a `name` containing search through the library query before publishing.

## User decisions (2026-11-25)
- An existing component with the same MPN in the workspace (older parts made by colleagues without the house style) does
  NOT block the upload: publish ours as a new `CMP-NNNNN` (next number) and mention the old one in the report. Never
  overwrite or change another person's component.
- Footprint height fields stay 0 (the user relies on the 3D STEP model): never run `lib_update_footprint_heights_from_3d`.
- Parameters MPN and DES only.
- First proven end to end with MMBT3904 -> CMP-00476 (Components/Transistors); symbol item MMBT3904, footprint item TO-236.
- Component templates (`componentTemplateId`, Managed Content/Templates/Component Templates) are NOT used and not edited:
  the user finds them buggy, slow and complicated (2026-11-25). Release without a template, as done so far.
- Placed Altium 365 components showed their Comment (Times New Roman 10) although the symbol's Comment is hidden
  (seen on CMP-00476-1 in main.SchDoc; fixed on the instance with `obj_modify` eParameter Name=Comment IsHidden true).
  Suspected cause: `componentComment` in the release. From the next upload on, leave `componentComment` OUT, then place
  the part and read `eSchComponent` Comment.IsHidden. If it is hidden, keep it out for good; if not, note the result here
  and hide the Comment on each placed instance on request.

## Batch upload (done for the SNVA717 BOM, 22 parts)
- Per part: one-symbol SchLib (`app_create_document` has no items, so call it once per file; then `lib_copy_component` and
  `lib_delete_component` Component_1 with `items`, then `app_save_document` per file; do NOT use `app_save_all`, it would save
  the user's unsaved sheets), one PcbLib per unique footprint (`lib_save_footprint_library` with `items`).
- Publish every unique footprint once and reuse its revision id in all components that use it (RES1206, CAP1206, TP-TH).
- Numbers: next free CMP-NNNNN in sequence; a release the classifier refuses is left out (note the gap).

## Name field (2026-11-26, user requirement)
The Name field of an Altium 365 component is the release's `componentComment`. ALWAYS set it to the MPN. The test of
leaving it out (CMP-00477..00498 were released that way) left Name blank. The `comment` of an existing component cannot be
changed through the API tools: `altium365_set_component_parameters` only edits parameters (a parameter called Comment does
not fill it and only adds a stray parameter), and a release needs a new item name. Fix such parts by hand in the component
editor, or accept them. The earlier note about leaving `componentComment` out is superseded: if the Comment then shows
on a placed part, hide it on the instance (`obj_modify` eParameter Name=Comment IsHidden true) instead.

## File name must equal the item name (2026-11-27, CMP-00520 / CPH3225A)
`altium365_publish_library_file` stores the file as `Released/<file name>`. A symbol or footprint published from `work.SchLib` / `work.PcbLib` under the item name CPH3225A / CAPP3225 released without error, but Explorer then showed the models as "Item not found" in the preview panes and the component placed nothing on a sheet. Always build the upload pair as `<ItemName>.SchLib` / `<ItemName>.PcbLib` (the footprint name for the PcbLib, the MPN for the SchLib) in `scratch/upload/`, and check the part with Explorer (preview panes filled) before relying on it. Check the preview panes in Explorer BEFORE deleting the upload files (user rule 2026-12-11: delete them once publish and release are read back ok); if the preview is empty, rebuild before deleting. Deleted or draft items keep their name for good: a second publish answers `AddALU_ItemsDuplicate item HRID` and the only way out is a new name (CPH3225A became symbol `CPH3225A-S`, footprint `CAPP3225` became `EDLC3225`, CMP-00520 became CMP-00521). A listing query (`startsWith`) that does not find the item you just published is the sign of this broken state.

## Who publishes (2026-11-27, user decision)
Publish and release run from the main session only. Sub-agents may research and build files, but their publish/release calls are refused by the permission classifier, so they hand over a results line and the main session uploads.

## Item names are unique across symbols, footprints and components (2026-11-27/28)
Altium 365 refuses a symbol whose item name equals any footprint (or component) item name (`AddALU_ItemsDuplicate item HRID`). Footprints are named by package, never by MPN, so a symbol named by MPN cannot clash. If a footprint was published under an MPN, publish the symbol as `<MPN>-S` (rename the library reference with lib_copy_component new_name, save as `<MPN>-S.SchLib`) and keep the MPN in the MPN parameter and the component Comment. A slash in an MPN becomes `_` in symbol item and file names only. Sub-agents may publish footprints but the main session releases symbols/components (see "Who publishes").

- 2026-12-04: WRONG FOLDER. CMP-01320 (TP3E477M6R3C0100AS) and CMP-01321 (F930J227MCCAJ6) were released with the Resistors folder id (copied from the previous release call) instead of Capacitors. Always take `componentParentFolderId` from `folders.json` by the folder PATH of THIS part (`Components/Capacitors` = ...64EB6BC3-D75D-42F1-99DB-1A75258BC794, `Components/Resistors` = ...C351DE65-1307-4503-91E2-6E70B179141C), never reuse the previous call's id, and decode the id (base64 tail after `|`) to check it before `confirm=true`. A released component cannot be moved by the API: the user moves it in Explorer.

## Notes 2026-12-09 (150060AS73220 -> CMP-01350)
- Other people release components while you work: before the release query `CMP-NNNNN-1` with `eq` for the next 3 or 4 numbers (CMP-01349 appeared after CMP-01348). A number whose component was deleted stays reserved (`AddALU_ItemsDuplicate` for CMP-01347), so skip it.
- A deleted component leaves its symbol and footprint behind. If the symbol name (MPN) is taken, publish `<MPN>-S2` (precedent ABM8G, TL432IDBZRG4-S2) and tell the user to delete the old one.
- Reading an existing footprint: `desLibrary(workspaceUrl){footprints(where:{name:{eq:"LED0603-P2-1"}}){nodes{dataDownloadUrl}}}` gives a signed URL to a zip holding the PcbLib; olefile reads `<name>/Data` (pad record type 2, geometry block: X and Y at offset 13 and 17, top size at 21 and 25, in 1/10000 mil). Nexar data: delete the download afterwards (24 h rule). `DesComponent` has no `parameters` field (use `altium365_get_component`); `folder{path}` works.
- LED component folder: existing 0603 LEDs are split between `Components/Optoelectronics` (CMP-01270, CMP-01300, CMP-01350) and `Components/Diodes/LED` (CMP-01283); new LEDs go to `Optoelectronics`.

## CATEGORY (component type) - user correction 2026-12-09
The folder is NOT the category. Altium 365 shows "Category" from the component TYPE (`componentType`), which stays null (= "Uncategorized") unless the release passes `componentTypeId` (String, GUID of a type from `desLibrary{componentTypes(first:300){nodes{componentTypeId path name}}}`). Every release must pass the type that matches the folder, next to `componentParentFolderId` (do NOT pass `type`). Ids (this workspace, top-level types, 2026-12-09):
Resistors BE30497E-DB9B-4372-9BD8-D8B836B18EBD; Capacitors 24C51BB7-57FA-4BFA-94AC-977A056405C3; Inductors AAEBD436-7FF8-4AE7-9C4F-C53E832B375F; Diodes 8BABAD48-B524-4D52-9293-9E103BB56E78; LED B1244448-9337-46CA-9E46-42129B43AB19; Optoelectronics 50AD5545-D6A4-486B-B7C3-F0C86C038802; Transistors 2613A106-1D9E-4B31-90F6-7E3C0E647E4F; Connectors F8F8A486-2A07-4F29-BF85-E2EAA01E40AA; Fuses 672EB78B-A9A7-4F73-A4ED-CAC757AF1DED; Switches 676B2E28-7A61-4C83-9E64-9D4270FC9D10; Relays EE737D24-2557-457A-8616-F6885924714A; Transformers 1DE9DEA6-B373-4267-91F4-E5B532D0875E; Crystals & Oscillators FBF1D8E1-19BF-49C6-B980-342D09746BCF; Radio&RF 98DDAEB3-76E0-4B67-8371-6755E21195AB; Mechanical 9DF233E5-D4A9-4D35-A385-85504207DF5A; Miscellaneous 974f8c15-ddc8-4ce8-95f2-f1fe882e704f; Test Points 7C1D4BE5-C76B-4824-95FD-7195D0B7C4E1; Sensors 991DE367-895A-4823-937F-A5811D8BAA62; Batteries f4818d38-d5d7-4a11-9ae9-e35aebae4dda; Audio 5670FFA6-6F08-4305-9CE5-8B0DE7C0FA5F; Integrated Circuits (parent) 6EBE8F4E-156C-4F0F-9001-258398410752 with children Power Supply 5669E14F-9758-42FA-B694-CDC3AF4FB9C7, Amplifiers BC722BA3-308D-4D9B-AD63-B192309A37CE, Processors 9CF7378F-E38A-4C38-972E-EADB17558E57, Memory 16295E71-1AD2-402A-8D97-D29C97EBFDA6, Interface 8CD67416-7612-4555-9A18-56A422C6651B, Logic 789FE3E2-890F-46FD-9C64-410C67D24E8F, Drivers 3D89B971-945B-41B7-BCAD-7D08208AFB08, Clock&Timing 15D77B2F-663E-4996-A216-E97ACBE6AB1B, Wireless 1D812C24-426C-4A8E-8E4A-90DAD51594FB. Ignore the "(mm)" and "tbd/..." legacy types.
- A released component's type CANNOT be changed through the API (re-release answers AddALU_ItemsDuplicate; `altium365_set_component_parameters` only edits parameters). All components released before 2026-12-09 (CMP-00xxx..CMP-01352 and the Yageo batch CMP-01353..) have type null; fix by hand in Explorer (select, change category) if wanted. Verify new releases with `components(...){nodes{name componentType{componentTypeId path name}}}`.

## Notes 2026-12-10 (0901420008 -> a release needs a footprint)
- `desReleaseComponent` refuses a release without a footprint ("Input requires either 'FootprintFiles' or 'Footprints'"), so a symbol-only component cannot be released. A cable-side part with no PCB pads (crimp housing, plug) still needs a footprint: build one with the housing outline, courtyard, pin-1 mark and the STEP body but no pads (confirm the choice with the user first). Publishing the symbol first is harmless but cannot be undone.

## Series batches of passives (Yageo RC0402FR-07xxxL, 682 parts, 2026-12-10)
- Tool shapes (the exact call forms): `altium365_publish_library_file(kind="symbol", workspace_url, folder_id, name, file_path, confirm=true)`; `altium365_release_component(release={workspaceUrl, componentParentFolderId, componentTypeId, componentItemName, componentComment, componentDescription, parameters[MPN,DES], symbol{id}, footprints[{id}]}, confirm=true)` (everything inside `release`). Copy a symbol-revision id exactly, never retype it ("Cannot find symbol" twice).
- Recipe: one template symbol (workspace house symbol, SchLib saved locally) -> per chunk of 25: `lib_copy_component` into `master<K>.SchLib` (shared args once beside `items`, only `new_name` per item), `lib_batch_set_params` (assignments `{component_name, param_name, param_value}` for MPN, Comment, DES, Description + `library_path`), copy each part to its own `up\<mpn>.SchLib` (creates the file), delete `Component_1` (`component_name` once, `library_path` per item), save + close each (`app_save_document`/`app_close_document` take no `items`: one call per part), `set_pin_margin_y.py`, publish, release. About 100 calls per 25 parts: give a builder agent at most 2 chunks (4 stalled at the chunk boundary). Builders must run Altium calls serially, never delete files, and never touch the licence. Reserve CMP numbers up front (todo.json with `n`), check the first number is free.
- An existing symbol `<mpn>-1` answers `AddALU_ItemsDuplicate` on publish: if that symbol is an older colleague part (not house style), do NOT reuse it: publish the house symbol as `<MPN>-S2` (precedent 2026-12-11: C0402C103K4RACTU-S2, C0402C104K4RACTU-S2, C0603C271J5GACTU-S2, C0603C102J3GACTU-S2, KEMET kits 28/29) and then REVISE the existing component to it (rule of 2026-12-15, no duplicate components: the 2026-12-11 precedent of a second CMP with a duplicate MPN is withdrawn; see Revising an existing component); if it is a house-style symbol, reuse its revision id for the new component (audit it against the template first; the 2026-12-10 audit found all ten existing RC0402 symbols identical to the template). Legacy components (old `SYM-`/`PCC-` links, no MPN/DES parameters) are NOT house style: rebuild them as new components, skip only components that link `<mpn>-1` + `RES0402-1` and carry MPN and DES.
- A symbol copied from another package keeps the template's internal footprint link (RES0603); the released component still links the footprint id you pass. Cosmetic only, noted in HOUSE_STANDARD.md.
- Read-back of a batch: first, middle and last of each chunk through `desLibrary(workspaceUrl){components(where:{name:{eq:"CMP-NNNNN-1"}}){nodes{id name comment description componentType{name} details{symbols{name} footprints{name}}}}}`; parameters through `altium365_get_component(component_id=<id>)`.

## Notes from the WS-TASU run (2026-12-13)
- `altium365_run_query` needs `desLibrary(workspaceUrl:"...")`; name filters take `eq` only (no `startsWith`). Check many names at once with aliases: `c1:components(first:1,where:{name:{eq:"CMP-02761-1"}}){nodes{name}}`. `altium365_list_library_folders` output is ~60 KB: parse the saved tool-result file with python and match by path.
- Per-part upload pair, fast route: `app_create_document` SCHLIB (add_to_project false) x N, one `lib_copy_component items[...]` with source_library/dest_library, one `lib_delete_component items[Component_1 ...]`, `app_save_all`, then one `lib_save_footprint_library items[...]`. Publish all six, release, read back through `componentType{name} folder{path} details{symbols{name} footprints{name}}`.
- Parts whose footprint has unnumbered mechanical tab pads (M1/M2) cannot be linked while "Symbol pins vs pads" is on: switch `pins_pads` off in preferences.json `checks_off`, link, restore to "" and read back.
- Close work libraries with `discard_changes true` before deleting scratch.

## Notes from the WE-VD run (2026-12-14)
- `altium365_publish_library_file` takes ONE file per call (no items): a 79-part family is about 140 publishes plus 79 releases. Share footprints between parts (name them with every varying dimension, e.g. `WE-VD-<size>MM-P<pitch>-S<stagger>-T<thickness>-H<height>`).
- Map revision ids to names by querying `desLibrary(workspaceUrl:...)` with `name:{contains:"..."}` (item names carry a `-1` suffix); generate the release payloads with Python from the id tables, then release in order.
- Check duplicate MPNs for the whole batch before publishing (aliases in one query); next CMP number must be verified free.
- Varistors: folder Components/Resistors, type Resistors, 2 pins, designator RV?. The glyph (resistor body plus diagonal) was released without user review: show it first next time.
- `set_pin_margin_y.py` reports 0 patched pins for tool-created SchLibs (no PinVerticalMarginData stream): margin stays unverified, say so.
- Custom radial footprints need `footprint_drawing` off (config in code, restore afterwards, say so).

## Wave-2 lessons (2026-12-14)
- `altium365_publish_library_file` and `altium365_release_component` accept parallel calls in one message (20-30 at a time worked); they are not Altium-bound, so they can run while Altium builds.
- Colleagues release CMP numbers concurrently: check the first free number right before releasing (`desLibrary{components(where:{name:{eq:"CMP-NNNNN-1"}})}`), and when a release answers `AddALU_ItemsDuplicate`, give that part the next free number at the end of the batch; never renumber released parts.
- A builder blocked by "Footprint vs drawing" on hole-only datasheet land patterns: rerun as a retry workflow with `footprint_drawing` in `checks_off`, restore to "" and read it back.
- Parts that differ only by package variant can share one DES (accepted, 9 pairs in WPME-FISM).

## Revising an existing component (user rule 2026-12-15: no duplicates, always a revision)
- Why: `desReleaseComponent` answers `AddALU_ItemsDuplicate` for an existing item name (`CMP-009-00308`), and a second CMP number for the same MPN is a duplicate. The way to change a released component is a new revision.
- Needs the eda-agent `dev` build (local fork at C:\Users\EEWorkstation\src\eda-agent and /home/eeworkstation/src/eda-agent, branch dev; tools `altium365_set_component_parameters`, `altium365_set_component_links`, `altium365_list_life_cycle_transitions`, `altium365_set_life_cycle_state`). Never `server_update apply` / `uv tool upgrade eda-agent`: it replaces the dev build with upstream and drops the links and life-cycle tools. Check `app_ping` shows `mcp_server_version` ending `.dev0`. Install recipe: memory `project_eda_agent_dev_branch.md`.
- Lookup first: `components(first:5,where:{comment:{eq:"<MPN>"}})` with `id name comment description folder{name} componentType{name} details{parameters{name value} symbols{name id} footprints{name id}}`. House style = symbol `<MPN>-1` (or `-S2-1` of ours) + house footprint (`RES0402-1`, ...) + only MPN and DES parameters. Legacy = `SYM-`/`PCC-` links, dozens of parameters.
- Revision steps (all `confirm=true`; preview first when unsure): (1) publish the house symbol (name `<MPN>-S2` when a non-house `<MPN>-1` exists) and footprint if missing; (2) `altium365_set_component_parameters(component_id=<latest revision id>, parameters=[MPN, DES], release_note, replace_existing=true)` returns the NEW revision id; (3) `altium365_set_component_links(set_symbol, new id, symbol revision id)`; (4) `add_footprint` the house footprint with `add_at_index` 0, then `remove_footprint` every legacy footprint id; (5) read back with `desComponentById(id:<new id>)`: name `CMP-...-N+1`, parameters, symbol, footprints. The new revision stays Draft (the Component Lifecycle: Draft, Prototype, Production, Obsolete); promotion is the user's call.
- Fixing a released symbol or footprint IN PLACE (same item, next revision, e.g. TACT-4P-4.5X1.45-H1.7-1 -> -2): `altium365_update_library_file(kind, item_id=<latest revision id>, file_path=<fixed .SchLib/.PcbLib>, release_note, confirm=true)`, then move the component onto it with the manual revision (steps (2)-(5) above: set_component_parameters, add_footprint/set_symbol the NEW revision id, remove_footprint the old id, read back). Do NOT rely on `altium365_upgrade_components_to_latest`: with the component name filter it answered "already the latest revision" (new id) and "No components found" (old id) and moved nothing (PowerDI5-2 / CMP-00481, 2026-12-16). Keep the release note short (about 60 characters): a long one is refused with "'Note' value is too long" and nothing is published. Both are in the dev build since eb18af2. Until a5118ea a 502/504 gateway timeout made the tool send the change twice, so it reported "not the latest revision" / "already the latest revision" although the change WAS applied (CMP-00601, 2026-12-16): after any error from these two tools, read the item back before sending again.
- Limits: Comment (MPN), folder, component type and Description cannot be changed on a revision with these tools; say so. A search by `comment` returns only the latest revisions.
- First use: ERJ-2RKF5362X, CMP-009-00308-3 to -4 (2026-12-15), confirmed working by the user.

### Audit before skipping (user rule 2026-12-15)
An existing component for the MPN is never skipped on trust, and never judged by its name alone (`<MPN>-1` / `RES0402-1` are not proof). Read BOTH linked models (symbol and footprint ids from `desComponentById`), compare each with the house standard, and record what was checked. Pass on both = skip and report the items checked. Fail on either = revise: publish the missing house symbol and/or footprint (a house symbol that exists under the same name as a non-house one goes in as `<MPN>-S2`), then `set_component_parameters` + `set_component_links` as above. Example: wave 3 skipped 434153017835 (CMP-00601) unaudited; that was wrong under this rule.

## Batch revisions and life-cycle changes (2026-12-16, legacy revision run)
The MCP tools take one item per call. For many items run the batch scripts with the eda-agent tool venv's Windows Python (same client and operations as the MCP tools, auth from the same Nexar login): `/mnt/c/Users/EEWorkstation/AppData/Roaming/uv/tools/eda-agent/Scripts/python.exe scripts/tools/a365_lifecycle.py items.json <transition_id> component [--send]` (items = [{item_id, name, comment}]; Draft->Obsolete is 8128A98A-69F1-4293-844F-0CCC769BA0E0) and `... scripts/tools/a365_revise.py plan.json [--send]` (publishes/updates/reuses footprints, publishes symbols, then per component set_component_parameters replace MPN+DES, set_symbol, add_footprint index 0, remove old footprints, read back; state in plan.json.state.json, so a rerun continues). Always dry-run first (no --send). Run them from the MAIN session only. Keep each run under the 10-minute shell limit or run it in the background; after a timeout read the state file: a step done but not saved shows as "Footprint is already linked" etc. on rerun, fix the state flag and rerun. A read timeout on a change can still have applied it (CMP-214-000129): read back before resending.

## File name of an uploaded revision (learned 2026-12-24, CMP-00595)
`altium365_update_library_file` (and `update_operation`) stores the file under the NAME OF THE FILE YOU UPLOAD. It must be exactly `<item name>.PcbLib` / `<item name>.SchLib`, with NO revision suffix (`SOT26.PcbLib`, never `SOT26-1.PcbLib`). A download of revision 2 is named after revision 1 or carries a suffix, so rename before re-uploading. A suffixed name shows "Item not found" for the footprint in Altium and the schematic-to-PCB update fails with footprint pins not matched, while the API and the download still look fine. After any footprint revision, open the component preview in Altium Explorer to confirm the footprint draws.
