# Rearguard house standard (components)

Current as of 2026-11-21. Source of truth in the project: `HOUSE_STANDARD.md` (also holds the dated log).
Font sizes are px, line widths mm, schematic lengths mil. Colours are Altium integers (BGR).

## Colours
| Name | Hex | Altium int | Use |
|---|---|---|---|
| Dark blue | `#344062` | 6438964 | text, borders, pins, leads, parameters |
| Light blue | `#90D5FF` | 16766352 | sheet symbols, IO ports (fill) |
| Symbol body | `#CFE5F3` = RGB 207,229,243 | 15983311 | IC / connector symbol body fill |
| White | `#FFFFFF` | 16777215 | passive symbol body fill |

The old README listed light blue as `#663350`, which is a dark maroon; the user supplied the corrected values above.

## Schematic sheet
Grid 100 mil (2.54 mm), snap 50 mil. Arial Bold. Sizes: page titles 12-24, general 8, sheet entries 8, harness entries 8, component parameters 6, power ports 8, ref designators 8, sheet name 12 UPPERCASE, sheet filename 6 lower-case-with-hyphens. Sheet symbols and IO ports: fill light blue, border dark blue, medium. No repeating sheets.

## Pins only on the left and right edges
User rule 2026-12-07: never put pins on the top or bottom edge of a schematic symbol (messy wire connections). All pins on the left or right edge, hotspots on the 100 mil grid. Ground/power pins that a datasheet drawing shows at the bottom go on the right below the signal pins, after a one-row gap; the body bottom stays 200 mil below the lowest pin. Reference: MAX20049ATEH-VY+-S4 (CMP-01343), user's before/after picture.

## Connector symbols
User rules 2026-12-08: every connector pin is 200 mil long, whatever the pin count (a 2-pin connector too). The connector's rectangular body uses the same house style as an IC body: fill 15983311 (#CFE5F3), border colour 6438964, same line width, pins and text in the house fonts and colours. **Layout rule (user rule 2026-12-10, supersedes 'left and right edges'; observed on 0901301108 redrawn by the user): every connector symbol has ALL pins on the RIGHT side of the rectangle, and the rectangle is 700 mil wide for every connector, whatever the pin count.** Geometry in mil, origin at the top-left corner: rectangle (0,0)-(700,-H) with H = 200 + 100*(N-1) + 200 (top edge 200 above the top pin, bottom edge 200 below the bottom pin); pin k (k = 1..N, numbered top to bottom in order) at y = -200 - 100*(k-1), rotation 0, length 200, root on the body edge x = 700, hotspot x = 900. Pin names use the usual connector style (name = the pin number/name inside the body, Arial Bold 6, id 3). **The pin designator is NOT shown on connector pins (user rule 2026-12-11: it duplicates the name inside the body): set `ShowDesignator` false on every pin (`obj_modify` ePin); the designator value itself stays the pin number. Read it back on all pins.** (Earlier text said 'numbers above the pin': superseded.) Designator at the top-left above the body, MPN and DES below the body (MPN at y = -H-200 and DES 100 mil under it, both left aligned at x = 0). Example 8 pins: body (0,0)-(700,-1100), pins at y -200..-900. Large connectors are split into one part per row (APM6-100-01.5-L-04-0-A-FR: 4 parts of 100 pins).
Connector 3D models (user rule 2026-12-09): vendor STEP if one can be found online, else a detailed model built from the datasheet (housing, contacts, pickup pad, latches, pegs, pin-1 mark); pin/pad alignment is always checked in the 3D bottom view or 2D.

## Pin length rule
PIN LENGTH BY PIN COUNT (user rule 2026-12-08: "all pins are 100mil for 2 pin component symbols and 200mil for anything over 2 pins"; supersedes the 2026-12-04 rule that gave 3-pin parts 100 mil, the all-200 rule of 2026-12-03 and the older chip 300 / BJT-MOSFET 80 mil lengths): every device with exactly 2 pins (R, C, L, diodes, LEDs, polarised caps, ...) has 100 mil pins; every device with 3 or more pins (3-pin ICs and regulators drawn as chips, BJT, MOSFET, 3-pin dual diodes, 4-pin crystals, switches, connectors, ICs ...) has 200 mil pins. The hotspot stays on the 100 mil grid. A 3-pin IC (e.g. an SOT-23 shunt reference or LDO drawn as a chip) follows its pin count: 200 mil. The 2-pin geometry below (R/C body ends x=100/300, hotspots x=0/400; diodes; polarised caps) is correct as it stands. GEOMETRY THAT PREDATES THIS RULE and was drawn with 100 mil (or 80 mil) pins on parts with 3 or more pins: the BJT, MOSFET and 3-pin dual-diode glyphs and the 4-pin switch. Redraw them with 200 mil pins and hotspots on the 100 mil grid, keeping the glyph itself, and show the user the first redrawn symbol of each type before release; until then do not invent a geometry. Existing released parts are not changed silently (for example CMP-01347 TL432IDBZRG4, released 2026-12-08 with 100 mil pins, and the released 3-pin BJT, MOSFET and dual-diode parts).

## Chip (IC) symbols
- LibRef name = the MPN. Ref designator single `?`: `U?`, `J?`, `R?`, `C?`, `L?`, `D?`.
- Body 1000 mil wide when the longest pin name has 6 characters or fewer, 1500 mil wide when it has more than 6 (user rule 2026-12-18, was always 1500), fill 15983311, border 6438964, line width 1 (Small; 0 is Smallest, do not use 0).
- PIN GRID (user rule 2026-11-26): the HOTSPOT of every pin, i.e. its wire end (ConnectionX/Y, the electrical end a wire touches), sits on the 100 mil grid. The pin root (Location, body end) and the length do not have to: 80 mil pins with roots at +-120 are right for BJT/MOSFET leads inside the circle. Check with `obj_query` ePin `Location.X,Location.Y,ConnectionX,ConnectionY,PinLength`; do not move roots onto the grid if that pushes the hotspot off it (SUP53P06-20 rev 3 did: roots +-100, length 80, hotspots +-180; rev 4 is correct, hotspots +-200).
- Pins 200 mil (was 300 mil for chips), dark blue, pitch 100 mil, pin designator offset (120, 0) mil, pin name offset (50, 0) mil, (superseded by the pin text rule below).
- BODY HEIGHT (user rule 2026-11-30, reference NCV1117ST33T3G rev edited by the user): the body rectangle's BOTTOM edge is 200 mil below the bottom-most pin. SIZE RULE (user rule 2026-12-18): count the characters of the LONGEST pin name of the symbol (all parts, as written on the symbol, uppercase). 6 characters or fewer: width 1000, TOP edge 200 mil above the top-most pin's hotspot row (pins at y 0 and -200 give a body from y +200 to -400), right-side hotspots at x=1200. More than 6 characters: width 1500, TOP edge 300 mil above the top-most pin (y +300 to -400 for the same pins), right-side hotspots at x=1700. A name of exactly 6 characters counts as short (the user said 'under 6' and 'over 6'; confirm if it matters). Left edge x=0 and all other definitions unchanged. The same width applies to every part of a multi-part symbol. Symbols built before 2026-12-18 keep their geometry until revised. Applies to every part of a multi-part symbol.
- PIN TEXT (user rule 2026-11-30, read back from the user's corrected NCV1117ST33T3G): pin names AND pin designators are custom-styled on every pin: `Name_FontMode` 1, `Name_CustomFontID` 3 (Arial Bold 6, NOT the library default serif and not Arial 8), `Name_PositionMode` 1 with `Name_CustomPosition_Margin` "500000" (50 mil), `Name_CustomPosition_RotationAnchor` 0, `RotationRelative` 0; `Designator_FontMode` 1, `Designator_CustomFontID` 3, `Designator_PositionMode` 1, `Designator_CustomPosition_Margin` "1000000" (100 mil), anchor 0, relative 0. Set with `obj_modify` ePin per part (filter `OwnerPartId=n`, the scope covers one part at a time), pass margins as strings, read back. Pin colour 6438964. The user's file also carries `Name_CustomColor`/`Designator_CustomColor` 6502151 (#073763, no visible effect unless a colour mode is on): copy it unchanged.
- ALL TEXT UPPERCASE (user rule 2026-11-30): pin NAMES are written in UPPER CASE (INPUT, OUTPUT, ADJUST/GROUND, TAB, VDD, ...), as are DES and any text drawn in the symbol; the MPN keeps the manufacturer's spelling.
- Pin types allowed: Input, Output, IO, Power. Write `io` (tools) or `IO` (ASCII importer); never "Bidirectional". Open question: the user's STM32 keeps all GPIO and OSC pins as IO and BOOT0 as input; datasheet types (OSC_IN input, OSC_OUT output) were not applied.
- Multi-part: Part A = signals (GPIO, logic, SWD, RF), Part B = power (VDD/VSS). Pins grouped by function, not package order, with empty rows between groups (the tools' guidance puts pins on the left and right only).
- Pin 1 top-left with counter-clockwise numbering is how the LQFP48 footprint was built; apply it to ICs unless the datasheet land drawing says otherwise.
- Left pin: Location x=0, rotation 180. Right pin: Location x=body width, rotation 0. Pin Location is where the pin meets the body.
- PIN NUMBER FONT AND ORIENTATION (user rule 2026-12-21): pin designators use Arial Bold 6 (custom font, `Designator_FontMode` 1 with the library's Arial Bold 6 id) at a 50 mil margin and are always horizontal, readable left to right (`RotationAnchor`/`RotationRelative` 0). The library default font (Times New Roman 10, id 1) on a pin number is a defect; MU00525-32.768K (CMP-00607-1) had it and was revised to CMP-00607-2.
- Designator: Arial Bold 8 (font id 4), `#344062`, near the body top-left. MPN and DES parameters below the body.

## All other symbols (R, C, L, diodes, transistors, connectors, ...) - 100 mil pins for 2-pin parts, 200 mil for 3+ pins, NOT the chip rules
Geometry below is the existing R / C style (2-pin parts, 100 mil pins); 2-pin diodes follow the same pin length and dark-blue style, while transistors, connectors and every other part with 3 or more pins take 200 mil pins (see Pin length rule). Their glyph sizes are not yet written down.
- Pins 100 mil long, connection points x=0 and x=400, pin 1 left, pin 2 right. Pins, leads and body border `#344062`, line width 1.
- Designators on R and C: Arial Bold 8 (font id 4), `#344062`.
- Resistor: body rectangle x 130..270, y -25..25, white fill, 30 mil lead polylines (100-130, 270-300). Designator `R?` at (120, 70). MPN at (0,-130), DES at (0,-200).
- Capacitor (user layout, reference part `C0603C104K5RACTU`, adopted 2026-11-22; the scratch library that held it is deleted, the workspace symbol of `GRM31CR72A105KA01L` / CMP-00477 carries the same layout): IEC parallel plates, plate lines x=140 and x=170 (30 mil gap), y -50..50; lead polylines y=0 from x=50 to 140 and 170 to 250. Pins length 100, pin 1 body-end at x=100 rotation 180, pin 2 body-end at x=200 rotation 0 (wire ends at x=0 and x=300); pin name and designator hidden. Designator `C?` at (70, 90). MPN at (0,-180), DES at (0,-250), hidden Comment at (-50,-150). All lines width 1 `#344062`. The old layout (plates x=190/220, pins at x=0 and 400) is superseded; the plate centre (155) is 5 mil right of the pin centre (150) in the reference, copy it exactly.
- Inductor: same pin geometry; keep the existing library glyph.

## Parameters
- Resistor and 0 ohm jumper DES: the rating is the POWER in mW at 70 C from the datasheet (e.g. `RES-0R-JUMPER-100MW-0603`), never the current (user correction 2026-12-07; the rated/max current of a jumper goes in the description only).
- Only `DES` and `MPN` are visible. A hidden `Comment` mirrors the MPN. No other parameters (the project standard says "no other parameters"; the old library carried `Available Preview Images` and a hash). `Designator` and `Description` are component fields, not parameters.
- Arial Bold 6 (font id 3), `#344062`, no auto-arrange.
- `DES` is ALL UPPERCASE including units, no spaces, hyphen-separated: `IC-DUAL-OPAMP-LOW-POWER-130MHZ-75MA-RAIL-TO-RAIL-SOIC8`, `RES-24R-1%-100MW-100PPM-0603`, `CAP-0.1UF-50V-10%-X7R-0603`, `IC-MCU-32B-CORTEX-M3-64KB-FLASH-20KB-RAM-48-LQFP`.
- `MPN` is the exact orderable part number from the datasheet (no truncation, no letter O for zero).
- Description: one clear line from the datasheet.

## Footprints
Mechanical layer pairs (top/bottom). Names are "Top <purpose>" / "Bottom <purpose>"; kinds set except M15/16 and M25/26. The kind names below are the ones `lib_set_mech_layers` accepted and read back for the project libraries.

| Pair | Purpose | Kind |
|---|---|---|
| M5/M6 | Dimensions ("Top Dimensions" / "Bottom Dimensions") | Dimensions Top / Dimensions Bottom (a PAIR; the single kind "Dimensions" leaves M5 unpaired on the board, user report 2026-12-16 on CMP-00601) |
| M9/M10 | Glue points | Glue Points |
| M13/M14 | 3D body | 3D Body |
| M15/M16 | Mechanical info | not set |
| M19/M20 | Component outline | Component Outline |
| M25/M26 | Keepout | not set |
| M27/M28 | Courtyard | Courtyard |
| M33/M34 | Designator | Designator |
| M35/M36 | Assembly | Assembly |
| M37/M38 | Component centre | Component Center |
Plus Overlay, Paste, Solder.

Drawing rules (every generated footprint):
- Lands: the manufacturer's recommended land pattern when the datasheet draws one (custom pads, compared against the drawing); otherwise IPC-7351B nominal. Pad shape roundrect, 10% corners. Mask and paste by rule. Pin 1 top-left, pins counter-clockwise for ICs.
- Overlay (TopOverlay) 0.2 mm line, box with its centre-line 0.15 mm outside the pad bounding box (for chips), never over copper.
- Every mechanical-layer line is 0.1 mm.
- Courtyard (M27) rectangle, = max(IPC courtyard, overlay outer edge rounded up to 0.05 mm).
- Component outline (M19) = body outline, nominal L x W.
- Component centre (M37): cross with 0.3 mm arms plus circle radius 0.15 mm.
- Designator (M33): text `.Designator`, 1 mm, below-left of the courtyard.
- Dimensions (M5), rule changed 2026-11-24: the BODY X size above the part and the BODY Y size to the left, 1 mm text (`%.2fmm`), 0.1 mm lines. The extension lines start exactly on the M19 (Top Component Outline) edges, so the dimension is true to M19. Horizontal dimension line at y = cy+0.85, vertical at x = -(cx+0.75); arrow length min(0.5, half body X) / min(0.4, half body Y). Pad dimensions are retired. For a body not centred on the origin (e.g. TO-220AB) draw the extension lines at the real M19 edges.
- Assembly (M35): outline as generated by the tool, 0.1 mm.
- 3D body (M13): STEP model; M9, M15, M25 left empty.
- 2-pin chip passive rule that reproduces the 0603 reference (cx, cy = courtyard half-extents, 0603: 1.45, 0.75; px = pad centre x): overlay centre-line = pad bounding box + 0.15 mm in x and y; designator at (-(cx+0.75), -(cy+1.15)) = (-2.2, -1.9) for the 0603; horizontal dimension line at y = cy+0.85; vertical dimension line at x = -(cx+0.75); dimensions follow the M19 body (see Dimensions (M5)). Implemented in `scripts/tools/fp_house.py`. For ICs use the tool's overlay (0.2 mm corner marks, as on LQFP48) unless the user says otherwise; the 0.15 mm box rule has only been applied to chip passives.
- Vocabulary: "IC" means a chip symbol (multi-pin, body box); "2-pin chip passive" means R, C, L in 0201-1206. The word "chip" alone is avoided here.

## Naming
- 2-pin chip passives 0201, 0402, 0603, 0805, 1206: `<TYPE><SIZE>`: `RES0603`, `CAP0402`, `IND0805`. 2512 is still an open question (not a standard MLCC or chip inductor size; the project standard lists it, the README text does not).
- Everything else: package name from the datasheet, e.g. `LQFP48`, `DO-214AA`, `SOT-23-6`.
- Symbol LibRef = MPN.

## Reference values already agreed
| Item | Value |
|---|---|
| 0603 chip pads | 0.80 x 0.95 mm at +/-0.80 mm (1.60 centre span, 0.95 pad height, matches the reference image) |
| LQFP48 lands (ST Figure 56) | 1.2 x 0.3 mm, pitch 0.5, centres +/-4.25 mm |
| STM32F103C8T6 symbol (copied from the user's library, restyled) | part A body (0,-2700)-(1500,600), part B (0,-1000)-(1500,0), read back with `obj_query`; the project log's "2700 / 800" refers to a discarded shell |

## Rules the tools enforce (do not fight them)
- Build from the datasheet: every package needs a source page; use the datasheet's land drawing when it has one.
- Symbol pins are checked against the datasheet pin table. The agent may switch it off only as allowed in SKILL.md (Never bypass a tool check: user permission 2026-12-13, in code via `preferences.json` key `checks_off`) and puts it back after the build. Never bypass it otherwise.

## Values in mils (for ASCII component files and the importer)
1 mm = 39.3701 mil. File coordinates may carry decimals; give values to 2 decimals unless exact (3 decimals for widths).

| Item | mm | mil |
|---|---|---|
| Overlay line width | 0.2 | 7.874 |
| Mechanical-layer line width | 0.1 | 3.937 |
| Centre-mark cross arm | 0.3 | 11.81 |
| Centre-mark circle radius | 0.15 | 5.91 |
| Designator / dimension text height | 1 | 39.37 |
| Overlay offset from pad bounding box | 0.15 | 5.91 |
| Courtyard rounding step | 0.05 | 1.97 |
| Pad corner radius | 10 % | 10 % (unchanged) |
| 0603 pad size (w x h) | 0.80 x 0.95 | 31.50 x 37.40 |
| 0603 pad centres x | +/-0.80 | +/-31.50 |
| 0603 courtyard | +/-1.45 x +/-0.75 | +/-57.09 x +/-29.53 |
| 0603 overlay centre-line | +/-1.35 x +/-0.625 | +/-53.15 x +/-24.61 |
| 0603 body | 1.6 x 0.8 | 62.99 x 31.50 |
| 0603 M19 outline | +/-0.8 x +/-0.4 | +/-31.50 x +/-15.75 |
| 0603 designator (x, y) | (-2.2, -1.9) | (-86.61, -74.80) |
| 0603 dimension line y | 1.6 | 62.99 |
| LQFP48 pad size (l x w) | 1.2 x 0.3 | 47.24 x 11.81 |
| LQFP48 pad centres | +/-4.25 | +/-167.32 |
| LQFP48 pitch | 0.5 | 19.69 |

Schematic (already mils, no conversion): pin lengths 100 for 2-pin parts and 200 for 3 or more pins (older: chip 300), pin pitch 100, chip body width 1000 or 1500 (longest pin name 6 characters or fewer / more than 6, rule of 2026-12-18), pin designator offset 120, pin name offset 50, passive geometry as in "All other symbols" (R body x 130..270, y -25..25; C: see Capacitor above, pins at x=100 and 200 body ends; R pins at x=0 and 400), grid 100, snap 50.

Widths in ASCII files: schematic line width is the Small index `Width 5` (an Altium size code, not mils of drawing width). Footprint line widths are real mils: 7.874 (overlay) and 3.937 (mechanical).

## Footprint names (2026-11-22)
Footprint name = the package name only, never the MPN: `RES0603`, `CAP0603`, `SMB`, `SMA`, `D0008A`, `SOT26`, `LQFP48`. A rename `<package>-<MPN>` was tried and withdrawn by the user.

## Part split rule (2026-11-24)
Part split rule (decided 2026-11-24): split into Part A signals / Part B power ONLY for microcontrollers and microprocessors (many pins, few special-function pins). Analog and interface ICs with several power domains and special-function pins (video decoders, serializers, converters) stay as ONE single-part symbol for clarity. Op-amp triangles stay in the user's library style.

## Crystal symbols (user edit 2026-12-03, reference ABM8G-28.63636MHZ-18-D2Y-T, CMP-01317)
4-pin crystal, pins 1 and 3 are the crystal terminals, pins 2 and 4 are internally joined (datasheet GND pins). Pins 200 mil, passive, `ShowName` false, names stay "1".."4" (NOT GND: the engineer may wire 2 and 4 differently; the symbol shows they are joined). Pin 1: body end (200,0), hotspot (0,0), rotation 180. Pin 3: body end (400,0), hotspot (600,0). Pins 2 and 4 point down: body ends (200,-100) and (400,-100), hotspots (200,-300) and (400,-300). Glyph (colour 6438964, line width 1): plates (250,75)-(250,-75) and (350,75)-(350,-75); leads (200,0)-(250,0) and (350,0)-(400,0); resonator rectangle x 275..325, y -50..50, white fill; bracket line (200,-100)-(400,-100) joining pins 2 and 4. BODY BOX: rectangle (170,-130)-(430,170) enclosing the pin body ends and the glyph, fill 15983311, border 6438964 (the user's own edit had 6502151; the house colour wins), Line Small. PIN DESIGNATORS: Arial Bold 6, custom position margin 50/0 mil; on the vertical pins 2 and 4 `Designator_CustomPosition_RotationRelative` 1 so the digits read horizontally. MPN at (110,-420), DES at (110,-490), Comment hidden at (-50,-150). Footprint: the datasheet land pattern with pad 1 bottom-left, counter-clockwise (ABM8G). Tool recipe (tested from scratch 2026-12-03, reproduced the user's edit exactly): `lib_create_symbol` (prefix Y), `lib_add_symbol_rectangle` items [box, resonator] with grid 0 BEFORE the pins, `lib_add_pins` grid 0 (length 200, show_name false), `lib_add_symbol_lines` grid 0 (plates, leads, bracket), `lib_batch_set_params`, `obj_modify` ePin (colour, designator font/position, RotationRelative 1 on pins 2 and 4), designator font 4 colour 6438964 at (170,200) with `lib_set_label_formats`, delete `Component_1`, save, close, `set_pin_margin_y.py`.

## Polarised capacitors: tantalum, supercaps, electrolytics (user rule 2026-12-04, reference TP3E477M6R3C0100AS / CMP-01320)
SYMBOL (confirmed by the user, use it for ALL polarised capacitors including supercaps): the polarised glyph of EEE-1EA220SP: pin 1 = + on the left (body end (100,0), hotspot (0,0)), pin 2 = - on the right (body end (200,0), hotspot (300,0)), 100 mil pins, straight plate at x=140 (y -50..50), thick filled plate for the minus side, leads (50,0)-(140,0) and (190,0)-(250,0), a small + sign at (100..120,70) / (110,60..80). Pin numbers hidden, MPN at (0,-180), DES at (0,-250), house colour. Copy EEE-1EA220SP / TP3E477M6R3C0100AS with `lib_copy_component` or the build file.
FOOTPRINT: pad 1 = + (anode), pad 2 = -. The two 0.2 mm yellow TopOverlay bars on the pad 1 side (same rule as the diode/LED cathode marks): one bar across the body width in the gap next to pad 1 (CAPT7343-43: x=-1.7 mm, y +-2.15), one outside the overlay outline 0.2 mm clear of its outer edge (x=-4.95, y +-1.0); the user confirmed this line marks the + side. Plus a white polarity band on the 3D model at the pad 1 end. Footprint name `CAPT7343-43` (Vishay molded tantalum case E, pads 2.5 x 4.0 at +-3.15). The user first said "Top Designator" for the layer; the line he meant is the yellow TopOverlay bar in the screenshot, nothing is drawn on M33 except `.Designator`.

## Diode symbols (2026-11-24)
Diode glyphs (user reference `scratch/Diodes.SchLib`, adopted 2026-11-24; B340A-13-F is the reference): pins 100 mil, pin 2 = anode on the LEFT (body end x=100), pin 1 = cathode on the RIGHT (body end x=400), wire ends x=0 and x=500. Lead lines (100,0)-(200,0) and (300,0)-(400,0). Triangle polygon (200,-50)(300,0)(200,50), SOLID, area colour 15983311 (#CFE5F3), line `#344062` width 1. Cathode bar (300,50)-(300,-50). Variants: generic = bar only; Zener = bar plus hooks (300,50)-(280,70) and (300,-50)-(320,-70); Schottky = bar with square hooks (300,50)-(320,50)-(320,40) and (300,-50)-(280,-50)-(280,-40) (see the library); LED = generic plus two arrows; TVS = two opposed triangles with Zener hooks, pins 1 at x=500. Designator `D?`. Cathode pad is pad 1 on the footprint. The symbol is a polygon (`eSchPolygon`) plus lines: `obj_delete` of old glyphs needs eSchPolygon AND eLine AND ePolyline.
LED GLYPH (user rule 2026-11-30): the generic diode glyph plus TWO light arrows. Each arrow is a 2-vertex polyline (e.g. (270,50)-(340,120) and a parallel one, pointing away from the diode) with Line = Small (`LineWidth` 1), `StartLineShape` None, `EndLineShape` Solid Arrow and `LineShapeSize` 0 = Smallest (Altium Properties: Line Size Shape = Smallest). The default size 1 (Small) draws oversized arrowheads and is wrong. Set with `obj_modify` object_type ePolyline scope `lib_component:<name>` filter `LineShapeSize=1` set `{LineShapeSize: 0}` and read back `LineWidth, EndLineShape, LineShapeSize` (the three diode-glyph polylines keep `LineShapeSize` 0 and `EndLineShape` None). Reference symbol: 150060GS75000.
PIN DESIGNATOR Y MARGIN = 0 ON EVERY PIN OF EVERY SYMBOL (user rule 2026-12-01: ICs, resistors, capacitors, diodes, inductors, switches, all types): in Altium's pin properties 'Margin (X/Y)' of the Designator the Y value must be 0 mil (Altium's default for new pins is 39.37 mil, which lifts the pin numbers off the pin). The eda-agent API only exposes the X margin (`Designator_CustomPosition_Margin`), so Y is set by patching the closed SchLib: run `python3 scripts/tools/set_pin_margin_y.py <file.SchLib>` after the last save and with the library CLOSED in Altium (it rewrites the `PinVerticalMarginData` stream, `PINDESIGNATORVERTICALMARGIN=0`), then reopen it to check (Altium re-saves '=0'), and publish that file. A symbol copied from a patched file inherits the 0. Symbols released before 2026-12-01 still have 39.37 mil and are not changed silently.
[2026-12-08: pin length is now 200 mil for parts with 3 or more pins; the geometry below predates that rule, see Pin length rule.] SWITCH SYMBOLS (user edit 2026-12-01, reference CMP-00601 / 434153017835-S, read back from the user's corrected symbol): 4-pin tactile switch with two terminals per side, drawn as a contact on a rectangle body. Pins 100 mil, passive, names hidden (`ShowName` false), designators shown. Left pins 1 (y 0) and 3 (y +100) at body x=100 (hotspots x=0), right pins 2 (y 0) and 4 (y +100) at body x=400 (hotspots x=500): terminals 1+3 and 2+4 are internally connected and the glyph draws each pair joined by a vertical line, the contact blade drawn between the two lower pins (SPST-NO). BODY RECTANGLE: x from the pin body ends (100) to (400), TOP AND BOTTOM EDGES 100 mil above the top pin row and 100 mil below the bottom pin row (y -100..+200 for pins at 0 and +100), solid fill 15983311, Line Small (`LineWidth` 1). PIN DESIGNATOR: custom font Arial Bold 6 (`Designator_FontMode` 1, `Designator_CustomFontID` 3), `Designator_PositionMode` 1, margin X/Y = 50 mil / 0 mil (`Designator_CustomPosition_Margin` "500000", anchor 0, relative 0), as the user set it (the original 25/39.37 mil placed the numbers above the pins). Designator `SW?` (font 4) at (120, 70); MPN (0, -330) and DES (0, -400) below the body, font id 3; Comment hidden. COLOUR (user decision 2026-12-01): rectangle border, glyph lines, pins and text all use the house colour 6438964 (#344062 = RGB 52, 64, 98); the user's own edit carried 6502151 (#073763) by accident. In Altium's colour picker the house colour is not on the palette: use More Colors / Custom and enter R 52, G 64, B 98 (hex 344062).
CATHODE MARKS ON FOOTPRINTS (user rule 2026-11-30): every polarised 2-pad diode/LED footprint has pad 1 = cathode and TWO 0.2 mm TopOverlay (yellow) bars on the pad 1 side, never over copper: (1) a bar across the body width in the gap between the pads next to pad 1 (LED0603: x = -0.1 mm, y +-0.55), and (2) a second bar OUTSIDE the overlay outline, 0.2 mm clear of the outline's outer edge (LED0603: x = -1.75 mm, y +-0.55); plus a cathode band on the pad 1 end of the 3D model. Reference: LED0603-P2 (T/wLED0603P2). Footprints cannot be revised in Altium 365: a mark added later is a new item (-P, -P2) and the components using it are re-released. The older diode footprints SOD-123-1, SOD-323-1, SMA-1, SMC-1 and LED0603-1 / LED0603-P-1 do not have both marks yet.

## BJT symbols (2026-11-24, corrected)
[2026-12-08: pin length is now 200 mil for parts with 3 or more pins; the geometry below predates that rule, see Pin length rule.] 
General style (reference: the user's `MMBT3906`):
1. A circle around the whole transistor: arc centre (250,0), radius 130, 0-360, width 1.
2. Base pin: body end (100,0) pointing left, length 100 (wire end x=0). Collector and emitter pins: length 80, body ends (roots) at (300,+-120), so the wire ends (hotspots) are at (300,+-200) ON the 100 mil grid (confirmed by the user 2026-11-26 on SUP53P06-20 rev 4; the root being off grid is fine). Base lead (100,0)-(200,0), base bar (200,100)-(200,-100), diagonals (200,20)-(300,120) and (200,-20)-(300,-120), all width 1.
3. PNP: emitter on TOP; arrow on the emitter diagonal pointing DOWN towards the junction (solid triangle (225,45)(235.6,76.8)(256.8,55.6)). NPN: collector on TOP, emitter at the BOTTOM, arrow pointing AWAY from the junction (solid triangle (275,-95)(264.4,-63.2)(243.2,-84.4)).
4. Pins 1 base, 2 emitter, 3 collector (SOT-23 onsemi style 6). Designator `Q?` at (350,80); MPN (350,-300) and DES (350,-370) VISIBLE; Comment hidden.
5. ALL colours are the house `#344062` (6438964): lines, arc, arrow, pins, text.

## MOSFET symbols (2026-11-24, proposed, same style as the BJT)
[2026-12-08: pin length is now 200 mil for parts with 3 or more pins; the geometry below predates that rule, see Pin length rule.] 
RULE (user, 2026-11-26): EVERY MOSFET symbol, N-channel or P-channel, draws the body diode between drain and source. P-channel: anode at the drain, cathode at the source. N-channel (mirror of the P-channel drawing): anode at the source, cathode at the drain; keep the channel arrow, pins and hotspots on the 100 mil grid as below, and confirm the N-channel pin positions with the user on the first N-FET. JFETs have no body diode.

P-channel enhancement, drawn inside the BJT circle (arc centre (250,0), r 130). Gate pin 100 mil, body end (100,0) pointing left, lead (100,0)-(150,0), gate plate (150,60)-(150,-60); three channel segments at x=175: (75..45), (15..-15), (-45..-75); source (top) and drain (bottom) pins 80 mil with body ends (roots) at (300,+-120) so the wire ends (hotspots) at (300,+-200) are on the 100 mil grid (SUP53P06-20 rev 4 is the reference); connections (175,+-60)-(300,+-60) and (300,+-60)-(300,+-120); body tie (175,0)-(300,0) and (300,0)-(300,60) with a solid arrow (240,0)(215,12)(215,-12) pointing away from the channel (P-channel; mirror it for N-channel). Source on top, drain at the bottom. BODY DIODE (user edit 2026-11-26, ZXMP3A13F symbol rev 4 / CMP-00475-4 is the reference, picture in the log): a small diode glyph between source and drain on the right of the channel, anode at the drain (bottom), cathode at the source (top), arrow pointing up; pin hotspots unchanged: G (0,0), S (300,+200), D (300,-200) relative to the placed part (read back from the workspace part). Designator `Q?` (350,80), MPN (350,-300), DES (350,-370), house colour, FontId 3 / 4. Pinouts: ZXMP3A13F 1 G, 2 S, 3 D (SOT23); SUP53P06-20 1 G, 2 D, 3 S (TO-220AB). Both built with the "Symbol vs pin table" check OFF (the datasheets print no pin numbers).
200 MIL MOSFET GEOMETRY (user approved 2026-12-16 on CPH6350-TL-W / CMP-03310, the first MOSFET under the 200 mil rule; it is now the MOSFET reference, the 80/100 mil geometry above is history): the ZXMP3A13F glyph unchanged (circle, gate plate, channel, arrow, body diode; body-diode polylines in the house colour 6438964, not 6502151), pins 200 mil: gate root (100,0), hotspot (-100,0); source root (300,100), hotspot (300,300) (lead (300,60)-(300,100)); drain root (300,-100), hotspot (300,-300) (lead (300,-60)-(300,-100)). SEVERAL DRAIN (or source) PINS (user choice 2026-12-16): one separate pin per package pin, never stacked or hidden: a drain bar (300,-100)-(x_last,-100) and the extra pins at x = 400, 500, 600 ... pointing down (roots y -100, hotspots y -300), each designator shown (CPH6350: drain pins 1, 2, 5, 6 at x 300/400/500/600, gate 3, source 4). MPN (350,-450), DES (350,-520). The gate protection zener a datasheet may show is NOT drawn (user choice 2026-12-16); say it in the description.

N-CHANNEL MOSFET (user rule 2026-12-08, first N-FET BSN20BKR, scratch/work_bsn20bkr.SchLib): N-channel symbols are the P-channel drawing mirrored vertically, DRAIN on top, SOURCE at the bottom (P-channel keeps source on top: current flows source to drain). Pin hotspots G (0,0), D (300,+200), S (300,-200); D pin body end (300,120) rotation 90, S pin body end (300,-120) rotation 270, both 80 mil. Body tie (175,0)-(300,0)-(300,-60) goes to the SOURCE. Channel arrow points TOWARD the channel (solid triangle (215,0)(240,12)(240,-12), fill 6438964). Body diode at x=340, anode at source (bottom), cathode at drain (top): triangle (330,-30)(350,-30)(340,5) fill 15983311, bar (330,5)-(350,5), leads (300,-60)-(340,-60)-(340,-30) and (340,5)-(340,60)-(300,60). The diode glyph position is the author's layout; confirm with the user on first release.

Pin numbers on transistors, FETs and 3-pin diodes (user, 2026-11-24; reference CMHZ4705): pin designators VISIBLE (`ShowDesignator` true), `Designator_PositionMode` 1, `Designator_FontMode` 1, `Designator_CustomFontID` 3 (Arial Bold 6), `Designator_CustomPosition_Margin` "250000" (pass it as a STRING; a number fails), `Designator_CustomPosition_RotationAnchor` 0, `Designator_CustomColor` 0. Numbers must read upright: `Designator_CustomPosition_RotationRelative` 1 on vertical pins (Orientation 1 and 3), 0 on horizontal pins (0 and 2). Pin names stay hidden. Set with `obj_modify` (object_type ePin, scope `lib_component:NAME`, `filter` "Orientation=1"). MPN and DES visible (FontId 3, `#344062`), the hidden Comment carries the MPN text; a duplicated `Comment` parameter ("*") may exist on 3-pin parts: set both to the MPN and hide them.

TO-220AB (Vishay 71195 p.6, built 2026-11-24): vertical mount, origin pad 2, pads 2.0 mm / holes 1.4 mm at 2.54 pitch, body 10.28 x 4.45 mm with the leads 0.69 mm towards the front face, M19 box y -1.54..2.91. The tab (drain) has no copper. Tool family `to220` has no 3D model: `lib_create_3d_model` (needs CadQuery, extra `models3d`) with prisms for plastic/tab, cut for the tab hole, `drawing` must give body_x, body_y and height (overall height includes the 3.57 mm shoulder standoff) and only `body`-role solids count towards body_x/body_y.

Chip passive lands (user decision 2026-11-25): RES/CAP 0201-1206 pads are IPC-7351B nominal (density N), never a vendor-specific land pattern, because one footprint serves several vendors.

[2026-12-08: pin length is now 200 mil for parts with 3 or more pins; the geometry below predates that rule, see Pin length rule.] Three-pin dual diodes, ALL types with 3 pins (user rule 2026-12-04, reference BAT54S read back from the user's corrected symbol; supersedes the BAV99WT1G layout of 2026-11-25 whose pin 3 junction sat off grid). SERIES pair (BAT54S, BAV99): pin 1 = anode of the first diode, left: body end (100,0), hotspot (0,0). Pin 2 = cathode of the second diode, right: body end (600,0), hotspot (700,0). First diode: lead (100,0)-(200,0), triangle (250,-50),(350,0),(250,50), cathode bar (350,50)-(350,-50) (Schottky: 20 mil hooks on both ends of the bar, as in the single-diode glyph), lead (350,0)-(450,0). Second diode: triangle (450,-50),(550,0),(450,50), bar x=550, lead (500,0)-(600,0). The junction is the middle of the lead between the glyphs at (400,0), ON the 100 mil grid. Common pin 3 hangs straight down from the junction: a vertical line (400,0)-(400,-200), pin body end (400,-200), pointing down, hotspot (400,-300) on the grid. No jog, nothing off grid. Pin names are the function (ANODE, CATHODE, CATHODE-ANODE) with `ShowName` false; designators custom Arial Bold 6, margin X 25 mil / Y 0 mil on all three pins (confirmed by the user's property panel screenshot 2026-12-04, deliberate for this symbol type, not the 50 mil of other symbols), pin 3 designator orientation 90 degrees (`RotationRelative` 1) so it reads horizontally. MPN at (100,-500), DES at (100,-590), Comment hidden. Pin length: the 2026-12-04 rule that kept 3-pin parts at 100 mil is superseded by the 2026-12-08 rule (200 mil for 3 or more pins): redraw with 200 mil pins and show the user first (see Pin length rule). COMMON-CATHODE and COMMON-ANODE pairs: not drawn yet; apply the same rules (two glyphs centred about x=400, third pin straight down from a junction on the 100 mil grid, nothing off grid) and show the user before release. Pin 1 / pin 2 polarity still follows the package datasheet.

## Default passive selection (user guideline, 2026-11-27; updated 2026-12-07)
When a passive is needed and no MPN is given, pick from these and build/release it in the house style (0603 footprints RES0603 / CAP0603):
- SMD MLCC chip capacitors (KEMET, C-Series, e.g. C0603C103J5RACTU): 0603, 10 % tolerance, X7R, rated voltage 6.3 V minimum but aim higher: choose a typical 25-50 V part. (X7R is not made for small values: below about 100 pF use C0G/NP0; above 10 uF in 0603 only X5R exists; flag such exceptions in the description and the log.)
- SMD chip resistors (0603, 1 %, 0.1 W, 100 ppm/degC; range 0 to 1 GOhm, 0.1 W to 0.5 W when a bigger power is needed): manufacturer YAGEO RC series (e.g. RC0603FR-0780K6L, 0 ohm jumper RC0603JR-070RL). YAGEO confirmed by the user 2026-12-07 (KEMET has no 0603 chip resistor line).
- MANUFACTURER PREFERENCE (user rules 2026-12-07): KEMET for SMD MLCC chip capacitors, YAGEO for SMD chip resistors. Another manufacturer only when the user names one, the part is not made by them, or the value/rating is not available; say so in the log.
- Only components built in the house style count as "exists" when checking the workspace: parts released by this skill (CMP-00475 and later, DES parameter in house format, house symbol and footprint). Older colleague parts (CMP-001-..., CMP-009-..., CAP-/RES-/IND-00xxx) are not house style even when the footprint is 0603. Older colleague parts are IGNORED completely when checking for duplicates: build the new house-style component even if a colleague part with the same MPN exists, duplicates are accepted (user, 2026-12-11: "older colleague-made parts, please dont consider them, create new components in the house style even if duplicates are created"). Do not skip a kit or batch MPN because a colleague part has it; only a house-style part released by this skill (CMP-00475 and later, house symbol, house footprint, MPN and DES) counts as existing.
- The old colleague components are to be deleted one day and completely re-modelled by Claude: when a part is needed always create a new house-style component, never reuse an old one (user, 2026-11-27).

## Resistor series (Yageo RC, user decisions 2026-12-10)
- Yageo RC_L 0402 (`RC0402FR-07<value>L`, 1 %, datasheet V.14 14 Nov 2025): rating is 1/16 W = 62.5 mW (NOT 0.1 W; the 0.1 W figure is the 0603), TCR +-100 ppm only above 10 ohm (1-10 ohm is +-200 ppm: leave out), so the range is 10.2 ohm to 10 Mohm. DES `RES-<code>-1%-62.5MW-100PPM-0402`.
- Value set: 1 % parts are orderable in E24 and E96. A "all values" request means E96 plus the E24-only values (per decade 120,160,180,220,240,270,300,330,360,390,430,470,510,560,620,680,820,910): 684 values for 0402. The 0603 batch is E96-only; offer the E24-only extras.
- Ordering code: `RC0402FR-07` + value + `L`, R/K/M is the decimal point (10R2, 100R, 1K, 4K99, 1M05, 10M). Description `Yageo RC series thick film chip resistor, <value> ohm|kohm|Mohm, 1 %, 0.0625 W, 100 ppm/degC, 0402`.
- When existing workspace parts overlap a request, skip only the ones that are to house style (symbol `<mpn>-1`, footprint `RES0402-1`, MPN + DES parameters, Comment = MPN, type Resistors); rebuild the rest.
