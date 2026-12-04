"""Generate original programmatic engineering schematics for AN-THAI V1.2 (Data Centers, Steel, Cement/Mining, Instruments)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / 'assets/images/insights'
OUT_DIR.mkdir(parents=True, exist_ok=True)


def get_font(size, bold=False):
    candidates = (
        ['C:/Windows/Fonts/segoeuib.ttf', 'C:/Windows/Fonts/arialbd.ttf']
        if bold else
        ['C:/Windows/Fonts/segoeui.ttf', 'C:/Windows/Fonts/arial.ttf']
    )
    for c in candidates:
        if Path(c).is_file():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def draw_wrapped_text(draw, text, pos, max_width, font, fill, line_gap=4):
    words = text.split()
    lines, cur = [], []
    for w in words:
        trial = ' '.join(cur + [w])
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_width or not cur:
            cur.append(w)
        else:
            lines.append(' '.join(cur))
            cur = [w]
    if cur:
        lines.append(' '.join(cur))
    x, y = pos
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), line, font=font)
        y += (bbox[3] - bbox[1]) + line_gap
    return y


def draw_card(draw, box, fill, outline, width=2):
    draw.rounded_rectangle(box, radius=10, fill=fill, outline=outline, width=width)


def draw_header(draw, W, title, subtitle):
    draw.rectangle([0, 0, W, 92], fill='#0f172a')
    draw.text((34, 20), title, font=get_font(21, bold=True), fill='#f8fafc')
    draw.text((34, 54), subtitle, font=get_font(13), fill='#94a3b8')
    draw.text((W - 275, 32), 'AN-THAI ENGINEERING · ILLUSTRATIVE', font=get_font(12, bold=True), fill='#fb923c')


def gen_grid_4_cards(out_name, W, H, title, subtitle, cards):
    img = Image.new('RGB', (W, H), '#0b1220')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, title, subtitle)
    margin = 34
    gap = 24
    cw = (W - 2 * margin - gap) // 2
    ch = (H - 122 - margin - gap) // 2
    for idx, (c_title, color, bullets) in enumerate(cards):
        col, row = idx % 2, idx // 2
        x1 = margin + col * (cw + gap)
        y1 = 118 + row * (ch + gap)
        x2, y2 = x1 + cw, y1 + ch
        draw_card(draw, [x1, y1, x2, y2], '#111c30', color, width=2)
        draw.text((x1 + 20, y1 + 18), c_title, font=get_font(15, bold=True), fill=color)
        y = y1 + 52
        for b in bullets:
            draw.ellipse([x1 + 22, y + 6, x1 + 28, y + 12], fill=color)
            y = draw_wrapped_text(draw, b, (x1 + 38, y), cw - 56, get_font(13), '#e2e8f0', line_gap=3) + 8
    out = OUT_DIR / out_name
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


def gen_stacked_rows(out_name, W, H, title, subtitle, rows, card_h=118, gap=16):
    img = Image.new('RGB', (W, H), '#0b1220')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, title, subtitle)
    y = 118
    for r_title, color, body in rows:
        draw_card(draw, [34, y, W - 34, y + card_h], '#111c30', color, width=2)
        draw.text((56, y + 16), r_title, font=get_font(15, bold=True), fill=color)
        if isinstance(body, list):
            py = y + 48
            for b in body:
                draw.ellipse([58, py + 6, 64, py + 12], fill=color)
                py = draw_wrapped_text(draw, b, (76, py), W - 130, get_font(13), '#e2e8f0', line_gap=4) + 8
        else:
            draw_wrapped_text(draw, body, (56, y + 48), W - 112, get_font(13), '#e2e8f0', line_gap=4)
        y += card_h + gap
    out = OUT_DIR / out_name
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


def gen_three_cols(out_name, W, H, title, subtitle, cols):
    img = Image.new('RGB', (W, H), '#0b1220')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, title, subtitle)
    for idx, (c_title, color, pts) in enumerate(cols):
        x1 = 28 + idx * 354
        draw_card(draw, [x1, 118, x1 + 336, H - 32], '#111c30', color, width=2)
        draw.text((x1 + 18, 138), c_title, font=get_font(15, bold=True), fill=color)
        y = 178
        for p in pts:
            draw.ellipse([x1 + 18, y + 6, x1 + 24, y + 12], fill=color)
            y = draw_wrapped_text(draw, p, (x1 + 34, y), 284, get_font(13), '#e2e8f0', line_gap=4) + 14
    out = OUT_DIR / out_name
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


if __name__ == '__main__':
    # --- DATA CENTER VERTICAL ---
    gen_grid_4_cards(
        'dc-thailand-delivery-architecture.webp', 1200, 670,
        'Data Center Infrastructure in Thailand: Substructure to Superstructure',
        'Coordinated engineering, foundation QA, structural steel, permit adaptation, and monitoring across Bangkok & EEC',
        [
            ('01 · GEOTECHNICAL & DEEP FOUNDATIONS', '#38bdf8', [
                'Borehole SPT & soft-clay consolidation investigation',
                'High-capacity SLT (ASTM D1143) & PDA/CAPWAP (ASTM D4945)',
                'CSL ultrasonic tube logging (ASTM D6760) & PIT screening',
            ]),
            ('02 · STRUCTURAL STEEL & MEP RACKS', '#4ade80', [
                'Long-span data hall frames & heavy generator/chiller skids',
                'Multi-tier pipe racks, cable-tray bridges & roof frames',
                'EN 10204 3.1 heat traceability, AWS D1.1 NDT & A123 HDG',
            ]),
            ('03 · THAI STATUTORY PERMIT ADAPTATION', '#fb923c', [
                'AISC / Eurocode / GB package adaptation to Thai EIT rules',
                'Licensed Thai PE structural review & Or.1 submission support',
                'BMA, IEAT (EEC estates) & municipal technical clarifications',
            ]),
            ('04 · MONITORING & FIELD INSTRUMENTS', '#a78bfa', [
                'Settlement, inclinometer & piezometer excavation monitoring',
                'Adjacent live facility construction vibration monitoring',
                'Load cells, LVDT datums, strain/accelerometers & DAQ supply',
            ]),
        ],
    )

    gen_stacked_rows(
        'dc-soft-clay-foundation-verification.webp', 1100, 680,
        'Data Center Pile Foundation QA Chain (Soft Clay to Sand Strata)',
        'Verifying bearing capacity and settlement control beneath high-load server halls and power blocks',
        [
            ('STAGE 1 · GROUND MODEL & DIFFERENTIAL SETTLEMENT CHECK', '#38bdf8',
             'Confirm compressible clay thickness, groundwater drawdown effects, and stiffness variation across data hall slabs, transformer yards, and chiller plants before fixing pile cut-off levels.'),
            ('STAGE 2 · CONSTRUCTION INTEGRITY SCREENING (PIT & CSL)', '#4ade80',
             'Perform 100% or risk-targeted PIT (ASTM D5882) on driven piles and multi-tube CSL (ASTM D6760) on heavy bored piles prior to pile-cap casting to detect soil inclusions, necking, or soft toe.'),
            ('STAGE 3 · WORKING & ULTIMATE LOAD VERIFICATION (SLT & PDA)', '#fb923c',
             'Calibrate compression/uplift capacity with high-capacity Static Load Tests (ASTM D1143) using independent in-line load cells and reference beam checks, extended across production lots via PDA/CAPWAP (ASTM D4945).'),
            ('STAGE 4 · CAMPUS EXCAVATION & ADJACENT ASSET MONITORING', '#a78bfa',
             'Track retaining wall inclinometers, groundwater standpipes, settlement markers, and ground vibration during phased Phase-II expansion beside live energized data halls.'),
        ],
    )

    gen_grid_4_cards(
        'dc-structural-steel-mep-racks-qa.webp', 1100, 680,
        'Data Center Structural Steel & MEP Skid Procurement Gates',
        'Schedule-critical quality hold points for fast-track data halls, chiller decks, and generator enclosures',
        [
            ('1. TEKLA / BIM INTERFACE LOCK', '#38bdf8', [
                'Clash-check busway, piping & cable trays against primary trusses',
                'Isolate early anchor-bolt & template lots ahead of civil pours',
                'Freeze cross-code ASTM / EN / GB grade substitutions in writing',
            ]),
            ('2. EN 10204 3.1 & FASTENER CONTROL', '#4ade80', [
                'Stamp-verify plate heat numbers against mill certificates',
                'Verify CEV weldability & Charpy impact for thick base plates',
                'Segregate ASTM F3125 high-strength bolts with lot proof records',
            ]),
            ('3. SHOP WELDING NDT & TRIAL FIT', '#fb923c', [
                'Review WPS/PQR & welder qualifications under AWS D1.1 / ISO 3834',
                'Enforce VT, MT & UT percentages on crane & heavy skid welds',
                'Trial-assemble critical roof truss nodes and multi-tier pipe racks',
            ]),
            ('4. COATING, HDG & EXPORT PACKING', '#a78bfa', [
                'Audit blast profile & Dry Film Thickness (DFT) or ASTM A123 HDG',
                'Confirm venting/drain holes on hollow HSS frames prior to dipping',
                'Sequence container/flat-rack loading by erection bay & verify VGM',
            ]),
        ],
    )

    # --- STEEL ARTICLE ---
    gen_grid_4_cards(
        'steel-rfq-mtc-holdpoint-workflow.webp', 1100, 680,
        'Structural Steel RFQ to Pre-Shipment Verification Hold Points',
        '4-stage quality & traceability chain for direct supply or independent buyer-side procurement',
        [
            ('STAGE 01 · RFQ & BOQ LOCK', '#38bdf8', [
                'IFC structural drawings & connection details locked before pricing',
                'Steel grade spec verified (ASTM A36/A572, EN S355, GB Q355B)',
                'Coating scope defined (ISO 12944 DFT or ASTM A123 HDG)',
                'Incoterm, delivery port & packing constraints fixed in RFQ matrix',
            ]),
            ('STAGE 02 · MTC & HEAT TRACEABILITY', '#4ade80', [
                'EN 10204 3.1 Mill Test Certificates matched to mill heat numbers',
                'Plate chemistry & mechanical yield/tensile/Charpy impact verified',
                'Heat numbers physically stamped or stenciled before cutting',
                'Anchor bolt templates separated for early civil foundation delivery',
            ]),
            ('STAGE 03 · WELDING & NDT HOLD POINTS', '#fb923c', [
                'WPS / PQR qualification and welder certificates audited on shop floor',
                'Visual inspection (VT) and Ultrasonic / Magnetic Particle NDT (UT/MT)',
                'Shop trial-fit of bolted splice plates, gussets & crane girders',
                'Blast cleaning profile & Dry Film Thickness (DFT) or zinc check',
            ]),
            ('STAGE 04 · PRE-SHIPMENT & PACKING', '#a78bfa', [
                'Piece-mark tagging & bundle tally matched against packing list',
                'Timber blocking, moisture protection & steel strapping inspected',
                'Container / flat-rack weight & VGM verified against port limits',
                'Complete dossier released: MTC + NDT logs + DFT + packing tally',
            ]),
        ],
    )

    gen_stacked_rows(
        'steel-mtc-grade-bolting-checklist.webp', 1100, 680,
        'EN 10204 3.1 MTC Traceability, Cross-Code Equivalency & Bolting Gates',
        'Physical heat-number chain and fastener verification before cutting, welding, and dispatch',
        [
            ('1. MILL TEST CERTIFICATE (EN 10204 3.1)', '#38bdf8', [
                'Ladle chemistry & mechanical yield / tensile / elongation logged per heat',
                'Hard-stamped or paint-stenciled plate heat numbers verified before cutting',
                'Piece-mark cut lists carry batch heat numbers into workshop QA dossiers',
            ]),
            ('2. CROSS-CODE GRADE SUBSTITUTION GATE', '#4ade80', [
                'Compare ASTM A36 / A572 Gr.50 vs EN S275/S355 vs GB Q235B/Q355B rules',
                'Check Charpy V-notch impact temperature, thickness derating & Z-quality',
                'Verify Carbon Equivalent Value (CEV) and written Engineer-of-Record sign-off',
            ]),
            ('3. HIGH-STRENGTH BOLTS & ANCHOR TEMPLATES', '#fb923c', [
                'Separate ASTM F3125 Gr. A325 / A490 bolt-lot rotational & proof records',
                'Verify hot-dip galvanized nut overtapping lubrication & washer compatibility',
                'Ship foundation anchor bolts, leveling nuts & setting templates ahead of frames',
            ]),
        ],
        card_h=162, gap=16,
    )

    # --- CEMENT & MINING ARTICLE ---
    gen_grid_4_cards(
        'cement-mining-circuit-overview-schematic.webp', 1200, 670,
        'Cement & Mineral Grinding Line: Engineering Data & Process Architecture',
        'Conceptual RFQ sizing schematic linking comminution mechanics, utilities, dedusting, and EP/EPC commissioning',
        [
            ('STAGE A · FEED & ROCK MECHANICS', '#38bdf8', [
                'Mineralogy & silica/clay fraction',
                'Bond Work Index (BWI) & Ai abrasion',
                'Dry vs wet-season peak moisture',
            ]),
            ('STAGE B · COMMINUTION & DRYING', '#4ade80', [
                'Crusher top size Dmax -> P80 feed',
                'VRM integrated drying & grinding',
                'Ball Mill or Roller Press + V-Sep',
            ]),
            ('STAGE C · AUXILIARIES & DEDUSTING', '#fb923c', [
                'Bucket elevators & surge air-slides',
                'Baghouse cloth load & ID fan margin',
                'Grid LV/MV MCC & PLC safety interlocks',
            ]),
            ('STAGE D · EP / EPC HANDOVER', '#a78bfa', [
                'Civil anchor & tower load matrix',
                'Wear-liner metallurgy & spares kit',
                'ASTM C204 Blaine & kWh/t PG test',
            ]),
        ],
    )

    gen_grid_4_cards(
        'cement-mining-grinding-rfq-inputs.webp', 1100, 680,
        'Cement & Mineral Grinding RFQ: Six Mandatory Process Inputs',
        'Process parameters required prior to preliminary sizing of VRMs, ball mills, roller presses, or crushers',
        [
            ('01 · FEED MATERIAL & GRINDABILITY', '#38bdf8', [
                'Specify rock/ore chemistry, Bond Work Index (BWI kWh/t),',
                'abrasiveness index (Ai), and silica/clay fraction before mill sizing.',
            ]),
            ('02 · MOISTURE & DRYING HEAT DUTY', '#fb923c', [
                'Provide seasonal peak vs average moisture (%). Elevated moisture',
                '(often evaluated from ~4–6% with clay) requires VRM or pre-dryer heat.',
            ]),
            ('03 · FEED & PRODUCT PSD TARGET', '#4ade80', [
                'Define top lump size (mm) leaving crusher and target fineness',
                '(Blaine cm²/g per ASTM C204 or P80 / P95 micron passing).',
            ]),
            ('04 · THROUGHPUT, UTILITIES & EP/EPC', '#a78bfa', [
                'State rated dry tph, annual hours, local LV/MV power & dust limits,',
                'and equipment supply vs EP vs EPC scope and PG test boundaries.',
            ]),
        ],
    )

    gen_three_cols(
        'grinding-mill-selection-comparison.webp', 1100, 680,
        'Illustrative Grinding Circuit Architecture Comparison Matrix',
        'Comparing Ball Mill, Vertical Roller Mill (VRM), and Roller Press + Ball Mill interfaces',
        [
            ('CLOSED-CIRCUIT BALL MILL', '#38bdf8', [
                'Strengths: Proven mechanical simplicity, flexible multi-grade switching, easy ball/liner replenishment.',
                'Moisture Handling: Limited internal drying; higher feed moisture needs external pre-dryer or drying chamber.',
                'Typical Fit: Moderate tph lines, blended cement stations, or sites prioritizing familiar maintenance.',
            ]),
            ('VERTICAL ROLLER MILL (VRM)', '#4ade80', [
                'Strengths: Combines crushing, grinding, drying, and dynamic air separation in one compact vertical tower.',
                'Moisture Handling: High internal hot-gas drying capacity suitable for wet slag, raw meal, or damp limestone.',
                'Typical Fit: High-tonnage lines where specific power savings and integrated drying govern lifecycle cost.',
            ]),
            ('ROLLER PRESS + FINISH BALL MILL', '#fb923c', [
                'Strengths: High-pressure bed comminution creates micro-cracks ahead of finish milling, debottlenecking line tph.',
                'Moisture Handling: Requires stable choked feed control and strict tramp-iron removal ahead of rolls.',
                'Typical Fit: Brownfield capacity expansion and kWh/t optimization retaining intact ball-mill foundations.',
            ]),
        ],
    )

    gen_stacked_rows(
        'grinding-dedusting-mcc-interface-diagram.webp', 1100, 680,
        'Grinding Circuit Auxiliaries: Conveying, Dedusting & MCC',
        'Secondary throughput constraints commonly missed when upgrading mill tonnage or air-swept circuits',
        [
            ('CONVEYING & RECIRCULATING ELEVATORS', '#38bdf8',
             'Size apron feeders, belt conveyors, air slides, and bucket elevators for peak recirculating load rather than average finished tph, preventing spillback on high-circulating separator loops.'),
            ('DYNAMIC SEPARATOR & AIRFLOW LOOP', '#4ade80',
             'Match classifier rotor speed range and duct pressure drop against mill exhaust velocity so coarse reject grit returns cleanly without choking finished product Blaine fineness.'),
            ('PULSE-JET BAGHOUSE & ID FAN MARGIN', '#fb923c',
             'Audit air-to-cloth ratio, compressed air header pressure, high-moisture dew-point insulation, stack mg/Nm³ limit, and induced-draft fan static pressure reserve.'),
            ('LV / MV MCC & PLC INTERLOCKS', '#a78bfa',
             'Define altitude and ambient derating, LV/MV switchgear voltage/frequency (380V–10kV, 50/60Hz), locked lubrication/bearing trips, and belt-weigher calibration access.'),
        ],
    )

    gen_stacked_rows(
        'ep-epc-interface-handover-gate.webp', 1100, 680,
        'EP vs. EPC Project Scope & Commissioning Verification Gates',
        'Interface alignment from process design through mechanical erection, automation interlocks, and performance testing',
        [
            ('1. PROCESS & INTERFACE MATRIX', '#38bdf8',
             'Align equipment tie-in flanges, structural loads for civil design, MCC power list, and dust-collection duct routing.'),
            ('2. EQUIPMENT SUPPLY & FACTORY QA', '#4ade80',
             'Monitor alloy/wear-part material certificates, gear-reducer shop run tests, rotor balancing, and export sea-freight packing.'),
            ('3. INSTALLATION & ALIGNMENT', '#fb923c',
             'Verify soleplate levelness, mill axis alignment, refractory dry-out curves (if pyro), and conveyor tracking under empty run.'),
            ('4. COMMISSIONING & PERFORMANCE AUDIT', '#a78bfa',
             'Audit PLC safety interlocks, no-load/load ramp, target throughput (tph), specific power (kWh/t), and ASTM C204 fineness sampling.'),
        ],
    )

    # --- UNIT 04 TESTING EQUIPMENT & SENSORS ---
    gen_grid_4_cards(
        'daq-sensor-calibration-architecture.webp', 1200, 670,
        'Foundation & Structural Testing Equipment: Sensor to DAQ Architecture',
        'System configuration boundaries for SLT load cells, PDA strain/accelerometers, CSL probes, and monitoring loggers',
        [
            ('1. TRANSDUCER & SENSOR MATCHING', '#38bdf8', [
                'Match full-scale capacity, sensitivity & temperature rating',
                'Check mechanical mounting rings, pile-head couplings & access IDs',
                'Inspect watertight IP ratings & shielded armored cable lengths',
            ]),
            ('2. SIGNAL CONDITIONING & DAQ', '#4ade80', [
                'Verify sampling frequency headroom for dynamic impact (PDA)',
                'Confirm channel expansion & synchronous trigger for multi-jack SLT',
                'Protect power autonomy (battery/UPS) during multi-day static holds',
            ]),
            ('3. CALIBRATION TRACEABILITY', '#fb923c', [
                'Require current factory/metrology calibration sheets per serial no.',
                'Pair hydraulic jack + in-line load cell + readout under combined load',
                'Track recalibration intervals and post-impact sensor zero stability',
            ]),
            ('4. TRAINING, SPARES & EXPORT PACKING', '#a78bfa', [
                'Verify spare cables, couplers, epoxy/grease kits & winch slip rings',
                'Confirm AC power/charger specs (220V 50Hz Thailand/ASEAN) & cases',
                'Document acceptance test, software manual & operator walkthrough',
            ]),
        ],
    )

    gen_three_cols(
        'slt-pda-csl-instrument-selection-matrix.webp', 1100, 680,
        'Matching Field Test Methods to Critical Instrumentation Specs',
        'Key hardware, sensor, and datum checks before ordering static, dynamic, or ultrasonic testing equipment',
        [
            ('STATIC LOAD (ASTM D1143)', '#38bdf8', [
                'Force Path: Dedicated in-line load cell verified against calibrated hydraulic pressure gauge.',
                'Settlement Datum: Independent displacement transducers (LVDT / dial gauges) mounted to thermally shielded reference beam.',
                'System Match: Synchronized multi-jack manifold for 400t–1500t industrial & data-center reaction frames.',
            ]),
            ('DYNAMIC & PIT (ASTM D4945/D5882)', '#4ade80', [
                'PDA Pairing: Matched strain transducers and piezoelectric/piezoresistive accelerometers mounted cleanly below impact.',
                'Dynamic Range: Check overload shock limit against ram drop weight and hard rock driving stresses.',
                'PIT Probes: Select handheld accelerometer bandwidth and instrumented hammer head stiffness per pile diameter.',
            ]),
            ('CSL & MONITORING (ASTM D6760)', '#fb923c', [
                'CSL Probes: Confirm probe OD clearance inside Schedule 40 steel / PVC access tubes with dual centralizers.',
                'Winch Encoder: Depth encoder resolution and waterproof armored cable length matched to max bored pile depth.',
                'Monitoring: Automated vibrating-wire piezometers, inclinometers & triaxial vibration geophones for continuous logs.',
            ]),
        ],
    )

    gen_stacked_rows(
        'instrument-calibration-handover-dossier.webp', 1100, 680,
        'Pre-Shipment Verification & Calibration Handover Checklist (Unit 04)',
        'Four mandatory verification checks prior to releasing testing instrumentation and monitoring systems',
        [
            ('STEP 1 · SERIAL-NUMBERED BILL OF MATERIALS CHECK', '#38bdf8',
             'Cross-check main DAQ serial number, matched sensor kits, spare cable reels, charger/voltage specs (220V/50Hz), and software dongle or licensing records against the confirmed PO configuration.'),
            ('STEP 2 · FACTORY FUNCTIONAL & PAIRED CALIBRATION REVIEW', '#4ade80',
             'Verify dated calibration certificates matching each load cell, strain transducer, accelerometer, and vibrating-wire sensor serial number, including linearity and zero-drift tolerances.'),
            ('STEP 3 · CONNECTOR COMPATIBILITY & FIELD-KIT COMPLETENESS', '#fb923c',
             'Test wet-mate connectors, winch depth wheel accuracy, accelerometer mounting blocks, and waterproof transit cases before cargo dispatch to prevent mobilization downtime at site.'),
            ('STEP 4 · COMMISSIONING & OPERATOR TRAINING HANDOVER', '#a78bfa',
             'Confirm baseline field-setup walkthrough, software file-export formats, battery care instructions, and clear local/international technical support contacts upon delivery.'),
        ],
    )

    print('All 12 V1.2 engineering schematic WebPs generated cleanly.')
