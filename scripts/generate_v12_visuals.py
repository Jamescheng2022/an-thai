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
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=10, fill=fill, outline='#cbd5e1', width=1)
    draw.rectangle([x1 + 14, y1, x2 - 14, y1 + 4], fill=outline)


def wrapped_height(text, max_width, font, line_gap=4):
    probe = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    return draw_wrapped_text(probe, text, (0, 0), max_width, font, '#000000', line_gap=line_gap)


def draw_header(draw, W, title, subtitle, large=False):
    draw.rectangle([0, 0, W, 94], fill='#0f172a')
    draw.text((34, 16 if large else 18), title, font=get_font(23 if large else 21, bold=True), fill='#f8fafc')
    draw.text((34, 54), subtitle, font=get_font(16 if large else 13), fill='#cbd5e1')
    draw.text((W - 285, 32), 'AN-THAI ENGINEERING · ILLUSTRATIVE', font=get_font(12, bold=True), fill='#fb923c')


def gen_grid_4_cards(out_name, W, H, title, subtitle, cards, fs=14):
    margin = 30
    gap = 20
    cw = (W - 2 * margin - gap) // 2
    head = fs + 36 if fs > 14 else 48
    if H is None:
        ch = max(head + sum(wrapped_height(b, cw - 56, get_font(fs)) + 9 for b in bl) + 14 for _, _, bl in cards)
        H = 114 + 2 * ch + gap + margin
    else:
        ch = (H - 118 - margin - gap) // 2
    img = Image.new('RGB', (W, H), '#f1f5f9')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, title, subtitle, large=fs > 14)
    for idx, (c_title, color, bullets) in enumerate(cards):
        col, row = idx % 2, idx // 2
        x1 = margin + col * (cw + gap)
        y1 = 114 + row * (ch + gap)
        x2, y2 = x1 + cw, y1 + ch
        draw_card(draw, [x1, y1, x2, y2], '#ffffff', color, width=2)
        draw.text((x1 + 20, y1 + 16), c_title, font=get_font(fs + 1, bold=True), fill=color)
        y = y1 + head
        for b in bullets:
            draw.ellipse([x1 + 22, y + 7, x1 + 28, y + 13], fill=color)
            y = draw_wrapped_text(draw, b, (x1 + 38, y), cw - 56, get_font(fs), '#1e293b', line_gap=4) + 7
    out = OUT_DIR / out_name
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


def gen_stacked_rows(out_name, W, H, title, subtitle, rows, card_h=118, gap=16, fs=14):
    if H is None:
        card_h = fs + 36 + max(wrapped_height(b, W - 104, get_font(fs)) for _, _, b in rows) + 12
        H = 114 + len(rows) * (card_h + gap) + 14
    img = Image.new('RGB', (W, H), '#f1f5f9')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, title, subtitle, large=fs > 14)
    y = 114
    for r_title, color, body in rows:
        draw_card(draw, [30, y, W - 30, y + card_h], '#ffffff', color, width=2)
        draw.text((52, y + 14), r_title, font=get_font(fs + 1, bold=True), fill=color)
        if isinstance(body, list):
            py = y + 44
            for b in body:
                draw.ellipse([54, py + 7, 60, py + 13], fill=color)
                py = draw_wrapped_text(draw, b, (72, py), W - 122, get_font(14), '#1e293b', line_gap=4) + 7
        else:
            draw_wrapped_text(draw, body, (52, y + fs + 32), W - 104, get_font(fs), '#1e293b', line_gap=4)
        y += card_h + gap
    out = OUT_DIR / out_name
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


def gen_three_cols(out_name, W, H, title, subtitle, cols, fs=14):
    if H is None:
        H = 182 + max(sum(wrapped_height(p, 284, get_font(fs)) + 14 for p in pts) for _, _, pts in cols) + 36
    img = Image.new('RGB', (W, H), '#f1f5f9')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, title, subtitle, large=fs > 14)
    for idx, (c_title, color, pts) in enumerate(cols):
        x1 = 28 + idx * 354
        draw_card(draw, [x1, 114, x1 + 336, H - 28], '#ffffff', color, width=2)
        draw.text((x1 + 18, 134), c_title, font=get_font(15, bold=True), fill=color)
        y = 172
        for p in pts:
            draw.ellipse([x1 + 18, y + 7, x1 + 24, y + 13], fill=color)
            y = draw_wrapped_text(draw, p, (x1 + 34, y), 284, get_font(fs), '#1e293b', line_gap=4) + 12
    out = OUT_DIR / out_name
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


if __name__ == '__main__':
    # --- DATA CENTER VERTICAL ---
    gen_grid_4_cards(
        'dc-thailand-delivery-architecture.webp', 1200, None,
        'Data Center Infrastructure in Thailand: Substructure to Superstructure',
        'Coordinated engineering, foundation QA, structural steel, permit adaptation, and monitoring across Bangkok & EEC',
        [
            ('01 · GEOTECHNICAL & DEEP FOUNDATIONS', '#0369a1', [
                'Borehole SPT (ASTM D1586) & soft-clay investigation',
                'High-capacity SLT (ASTM D1143-26) & PDA/CAPWAP (D4945-26)',
                'CSL (D6760-16) & PIT (D5882-16) [withdrawn 2025; per contract]',
            ]),
            ('02 · STRUCTURAL STEEL & MEP RACKS', '#15803d', [
                'Long-span data hall frames & heavy generator/chiller skids',
                'Multi-tier pipe racks, cable-tray bridges & roof frames',
                'EN 10204 3.1 MTC traceability, AWS D1.1 (contract edition) NDT & A123-24 HDG',
            ]),
            ('03 · THAI STATUTORY PERMIT ADAPTATION', '#c2410c', [
                'AISC / Eurocode / GB package adaptation to Thai EIT rules',
                'Licensed engineer review where the scope requires it',
                'Permit route: application to BMA, local authority or IEAT; work follows the issued permit',
                'Section 39 bis notification is a separate route, only where its conditions are met',
            ]),
            ('04 · MONITORING & FIELD INSTRUMENTS', '#6d28d9', [
                'Settlement, inclinometer & piezometer excavation monitoring',
                'Adjacent live facility construction vibration monitoring',
                'Load cells, LVDT datums, strain/accelerometers & DAQ supply',
            ]),
        ],
        fs=17,
    )

    gen_stacked_rows(
        'dc-soft-clay-foundation-verification.webp', 1100, None,
        'Data Center Pile Foundation QA Chain (Soft Clay to Sand Strata)',
        'Verifying bearing capacity and settlement control beneath high-load server halls and power blocks',
        [
            ('STAGE 1 · GROUND MODEL & DIFFERENTIAL SETTLEMENT CHECK', '#0369a1',
             'Confirm compressible clay thickness, groundwater drawdown effects, and stiffness variation across data hall slabs, transformer yards, and chiller plants before fixing pile cut-off levels.'),
            ('STAGE 2 · CONSTRUCTION INTEGRITY SCREENING (PIT & CSL)', '#15803d',
             'Perform risk-targeted PIT (historical D5882-16) and multi-tube CSL (historical D6760-16; both withdrawn 2025 with no replacement, applied per project spec) prior to pile-cap casting to screen defects.'),
            ('STAGE 3 · WORKING & ULTIMATE LOAD VERIFICATION (SLT & PDA)', '#c2410c',
             'Calibrate capacity with Static Load Tests (ASTM D1143/D1143M-26) using in-line load cells and reference datums, extended via PDA/CAPWAP dynamic testing (ASTM D4945-26).'),
            ('STAGE 4 · CAMPUS EXCAVATION & ADJACENT ASSET MONITORING', '#6d28d9',
             'Track retaining wall inclinometers, groundwater standpipes, settlement markers, and ground vibration during phased Phase-II expansion beside live energized data halls.'),
        ],
        fs=17,
    )

    gen_grid_4_cards(
        'dc-structural-steel-mep-racks-qa.webp', 1100, None,
        'Data Center Structural Steel & MEP Skid Procurement Gates',
        'Schedule-critical quality hold points for fast-track data halls, chiller decks, and generator enclosures',
        [
            ('1. TEKLA / BIM INTERFACE LOCK', '#0369a1', [
                'Clash-check busway, piping & cable trays against primary trusses',
                'Isolate early anchor-bolt & template lots ahead of civil pours',
                'Freeze cross-code ASTM / EN / GB grade substitutions in writing',
            ]),
            ('2. EN 10204 3.1 & FASTENER CONTROL', '#15803d', [
                'Stamp-verify plate heat numbers against mill certificates',
                'Verify CEV weldability & Charpy impact for thick base plates',
                'Segregate ASTM F3125/F3125M-26 bolts with lot proof records',
            ]),
            ('3. SHOP WELDING NDT & TRIAL FIT', '#c2410c', [
                'Review WPS/PQR & welder quals under AWS D1.1 (contract edition) / ISO 3834',
                'Enforce VT, MT & UT percentages on crane & heavy skid welds',
                'Trial-assemble critical roof truss nodes and multi-tier pipe racks',
            ]),
            ('4. COATING, HDG & EXPORT PACKING', '#6d28d9', [
                'Audit blast profile & DFT or ASTM A123/A123M-24 galvanizing',
                'Confirm venting/drain holes on hollow HSS frames prior to dipping',
                'Sequence container/flat-rack loading by erection bay & verify VGM',
            ]),
        ],
        fs=17,
    )

    # --- STEEL ARTICLE ---
    gen_grid_4_cards(
        'steel-rfq-mtc-holdpoint-workflow.webp', 1100, 680,
        'Structural Steel RFQ to Pre-Shipment Verification Hold Points',
        '4-stage quality & traceability chain for direct supply or independent buyer-side procurement',
        [
            ('STAGE 01 · RFQ & BOQ LOCK', '#0369a1', [
                'IFC structural drawings & connection details locked first',
                'Steel grades checked (ASTM A36-19/A572-25, EN S355, GB Q355B)',
                'Coating defined (ISO 12944 DFT or ASTM A123/A123M-24 HDG)',
                'Incoterm, delivery port & packing terms fixed in RFQ matrix',
            ]),
            ('STAGE 02 · MTC & HEAT TRACEABILITY', '#15803d', [
                'EN 10204 3.1 Mill Test Certificates matched to mill heat numbers',
                'Chemistry & mechanical yield/tensile/Charpy impact verified',
                'Heat numbers physically stamped or stenciled before cutting',
                'Anchor bolt templates isolated for early foundation release',
            ]),
            ('STAGE 03 · WELDING & NDT HOLD POINTS', '#c2410c', [
                'AWS D1.1:2025 WPS / PQR qualification & welder certs audited',
                'Visual inspection (VT) plus Ultrasonic / Magnetic Particle (UT/MT)',
                'Shop trial-fit of bolted splice plates, gussets & crane girders',
                'Blast profile & Dry Film Thickness (DFT) or zinc coating verified',
            ]),
            ('STAGE 04 · PRE-SHIPMENT & PACKING', '#6d28d9', [
                'Piece-mark tagging & bundle tally matched to packing list',
                'Timber blocking, moisture protection & steel strapping inspected',
                'Container / flat-rack weight & VGM checked vs. port limits',
                'Complete dossier released: MTC + NDT logs + DFT + tally',
            ]),
        ],
    )

    gen_stacked_rows(
        'steel-mtc-grade-bolting-checklist.webp', 1100, 680,
        'EN 10204 3.1 MTC Traceability, Cross-Code Equivalency & Bolting Gates',
        'Physical heat-number chain and fastener verification before cutting, welding, and dispatch',
        [
            ('1. MILL TEST CERTIFICATE (EN 10204 3.1)', '#0369a1', [
                'Ladle chemistry & mechanical yield / tensile / elongation logged per heat',
                'Hard-stamped or paint-stenciled plate heat numbers verified before cutting',
                'Piece-mark cut lists carry batch heat numbers into workshop QA dossiers',
            ]),
            ('2. CROSS-CODE GRADE SUBSTITUTION GATE', '#15803d', [
                'Compare ASTM A36-19 / A572-25 Gr.50 vs EN S275/S355 vs GB Q235B/Q355B',
                'Check Charpy V-notch impact temperature, thickness derating & Z-quality',
                'Verify Carbon Equivalent Value (CEV) and written Engineer-of-Record sign-off',
            ]),
            ('3. HIGH-STRENGTH BOLTS & ANCHOR TEMPLATES', '#c2410c', [
                'Segregate ASTM F3125/F3125M-26 bolt-lot rotational & proof records',
                'Verify hot-dip galvanized nut overtapping lubrication & washer compatibility',
                'Ship foundation anchor bolts, leveling nuts & setting templates ahead of frames',
            ]),
        ],
        card_h=168, gap=14,
    )

    # --- CEMENT & MINING ARTICLE ---
    gen_grid_4_cards(
        'cement-mining-circuit-overview-schematic.webp', 1200, 670,
        'Cement & Mineral Grinding Line: Engineering Data & Process Architecture',
        'Conceptual RFQ sizing schematic linking comminution mechanics, utilities, dedusting, and EP/EPC commissioning',
        [
            ('STAGE A · FEED & ROCK MECHANICS', '#0369a1', [
                'Mineralogy & silica/clay fraction',
                'Bond Work Index (BWI) & Ai abrasion',
                'Dry vs wet-season peak moisture',
            ]),
            ('STAGE B · COMMINUTION & DRYING', '#15803d', [
                'Crusher top size Dmax -> P80 feed',
                'VRM integrated drying & grinding',
                'Ball Mill or Roller Press + V-Sep',
            ]),
            ('STAGE C · AUXILIARIES & DEDUSTING', '#c2410c', [
                'Bucket elevators & surge air-slides',
                'Baghouse cloth load & ID fan margin',
                'Grid LV/MV MCC & PLC safety interlocks',
            ]),
            ('STAGE D · EP / EPC HANDOVER', '#6d28d9', [
                'Civil anchor & tower load matrix',
                'Wear-liner metallurgy & spares kit',
                'ASTM C204-26 Blaine & kWh/t PG test',
            ]),
        ],
    )

    gen_grid_4_cards(
        'cement-mining-grinding-rfq-inputs.webp', 1100, 680,
        'Cement & Mineral Grinding RFQ: Mandatory Process Inputs',
        'Process parameters required prior to preliminary sizing of VRMs, ball mills, roller presses, or crushers',
        [
            ('01 · FEED MATERIAL & GRINDABILITY', '#0369a1', [
                'Specify rock/ore chemistry, Bond Work Index (BWI kWh/t),',
                'abrasiveness index (Ai), and silica/clay fraction cleanly.',
            ]),
            ('02 · MOISTURE & DRYING HEAT DUTY', '#c2410c', [
                'Provide seasonal peak vs average moisture (%). High clay/moisture',
                '(evaluated ~4–6%+) requires VRM or external pre-dryer heat.',
            ]),
            ('03 · FEED & PRODUCT PSD TARGET', '#15803d', [
                'Define top lump size (mm) leaving crusher and target fineness',
                '(Blaine cm²/g per ASTM C204-26 or P80 / P95 micron passing).',
            ]),
            ('04 · THROUGHPUT, UTILITIES & EP/EPC', '#6d28d9', [
                'State rated dry tph, annual hours, LV/MV power & dust limits,',
                'and equipment supply vs EP vs EPC scope and PG boundaries.',
            ]),
        ],
    )

    gen_three_cols(
        'grinding-mill-selection-comparison.webp', 1100, 680,
        'Illustrative Grinding Circuit Architecture Comparison Matrix',
        'Comparing Ball Mill, Vertical Roller Mill (VRM), and Roller Press + Ball Mill interfaces',
        [
            ('CLOSED-CIRCUIT BALL MILL', '#0369a1', [
                'Strengths: Proven mechanical simplicity, flexible multi-grade switching, easy ball/liner replenishment.',
                'Moisture Handling: Limited internal drying; wetter feed needs external pre-dryer or drying chamber.',
                'Typical Fit: Moderate tph lines, blended cement stations, or sites prioritizing familiar upkeep.',
            ]),
            ('VERTICAL ROLLER MILL (VRM)', '#15803d', [
                'Strengths: Combines crushing, grinding, drying, and dynamic air separation in one compact vertical tower.',
                'Moisture Handling: High internal hot-gas drying capacity for wet slag, raw meal, or damp limestone.',
                'Typical Fit: High-tonnage lines where specific power savings and integrated drying govern cost.',
            ]),
            ('ROLLER PRESS + FINISH BALL MILL', '#c2410c', [
                'Strengths: High-pressure bed comminution creates micro-cracks ahead of finish milling, debottlenecking tph.',
                'Moisture Handling: Requires stable choked feed control and strict tramp-iron removal ahead of rolls.',
                'Typical Fit: Brownfield expansion & kWh/t optimization keeping intact ball-mill foundations.',
            ]),
        ],
    )

    gen_stacked_rows(
        'grinding-dedusting-mcc-interface-diagram.webp', 1100, 680,
        'Grinding Circuit Auxiliaries: Conveying, Dedusting & MCC',
        'Secondary throughput constraints commonly missed when upgrading mill tonnage or air-swept circuits',
        [
            ('CONVEYING & RECIRCULATING ELEVATORS', '#0369a1',
             'Size apron feeders, belt conveyors, air slides, and bucket elevators for peak recirculating load rather than average finished tph, preventing spillback on high-circulating loops.'),
            ('DYNAMIC SEPARATOR & AIRFLOW LOOP', '#15803d',
             'Match classifier rotor speed range and duct pressure drop against mill exhaust velocity so coarse reject grit returns cleanly without choking finished product Blaine fineness.'),
            ('PULSE-JET BAGHOUSE & ID FAN MARGIN', '#c2410c',
             'Audit air-to-cloth ratio, compressed air header pressure, high-moisture dew-point insulation, stack mg/Nm³ limit, and induced-draft fan static pressure reserve.'),
            ('LV / MV MCC & PLC INTERLOCKS', '#6d28d9',
             'Define altitude and ambient derating, LV/MV switchgear voltage/frequency (380V–10kV, 50/60Hz), locked lubrication/bearing trips, and belt-weigher calibration access.'),
        ],
    )

    gen_stacked_rows(
        'ep-epc-interface-handover-gate.webp', 1100, 680,
        'EP vs. EPC Project Scope & Commissioning Verification Gates',
        'Interface alignment from process design through mechanical erection, automation interlocks, and performance testing',
        [
            ('1. PROCESS & INTERFACE MATRIX', '#0369a1',
             'Align equipment tie-in flanges, structural loads for civil design, MCC power list, and dust-collection duct routing.'),
            ('2. EQUIPMENT SUPPLY & FACTORY QA', '#15803d',
             'Monitor alloy/wear-part material certificates, gear-reducer shop run tests, rotor balancing, and export sea-freight packing.'),
            ('3. INSTALLATION & ALIGNMENT', '#c2410c',
             'Verify soleplate levelness, mill axis alignment, refractory dry-out curves (if pyro), and conveyor tracking under empty run.'),
            ('4. COMMISSIONING & PERFORMANCE AUDIT', '#6d28d9',
             'Audit PLC safety interlocks, no-load/load ramp, target throughput (tph), specific power (kWh/t), and ASTM C204-26 fineness sampling.'),
        ],
    )

    # --- UNIT 04 TESTING EQUIPMENT & SENSORS ---
    gen_grid_4_cards(
        'daq-sensor-calibration-architecture.webp', 1200, None,
        'Foundation & Structural Testing Equipment: Sensor to DAQ Architecture',
        'System configuration boundaries for SLT load cells, PDA strain/accelerometers, CSL probes, and monitoring loggers',
        [
            ('1. TRANSDUCER & SENSOR MATCHING', '#0369a1', [
                'Match full-scale capacity, sensitivity & temperature rating',
                'Check mounting rings, pile-head couplings & access tube IDs',
                'Inspect watertight IP ratings & shielded armored cables',
            ]),
            ('2. SIGNAL CONDITIONING & DAQ', '#15803d', [
                'Verify sampling frequency headroom for dynamic impact (PDA)',
                'Confirm channel expansion & sync trigger for multi-jack SLT',
                'Protect battery/UPS autonomy during multi-day static holds',
            ]),
            ('3. CALIBRATION TRACEABILITY', '#c2410c', [
                'Require current factory/metrology calibration sheets per serial no.',
                'Pair hydraulic jack + in-line load cell + readout under combined load',
                'Track recalibration intervals and post-impact sensor zero stability',
            ]),
            ('4. TRAINING, SPARES & EXPORT PACKING', '#6d28d9', [
                'Verify spare cables, couplers, epoxy/grease & winch slip rings',
                'Match chargers & plugs to destination mains and nameplate ratings',
                'Document acceptance test, software manual & operator walkthrough',
            ]),
        ],
        fs=17,
    )

    gen_three_cols(
        'slt-pda-csl-instrument-selection-matrix.webp', 1100, None,
        'Matching Field Test Methods to Critical Instrumentation Specs',
        'Key hardware, sensor, and datum checks before ordering static, dynamic, or ultrasonic testing equipment',
        [
            ('STATIC LOAD (D1143/D1143M-26)', '#0369a1', [
                'Force Path: Dedicated in-line load cell verified against calibrated hydraulic pressure gauge.',
                'Settlement Datum: Independent displacement transducers (LVDT / dial gauges) on shaded reference beam.',
                'System Match: Synchronized multi-jack manifold for 400t–1500t industrial & data-center frames.',
            ]),
            ('DYNAMIC & PIT (D4945-26 / D5882-16*)', '#15803d', [
                'PDA Pairing: Matched strain transducers and accelerometers mounted cleanly below impact.',
                'Dynamic Range: Check overload shock limit against ram drop weight and rock driving stresses.',
                'PIT (*Withdrawn 2025): Handheld accelerometer bandwidth matched to project spec.',
            ]),
            ('CSL (*D6760-16) & MONITORING', '#c2410c', [
                'CSL (*Withdrawn 2025): Verify probe OD clearance in Sch.40 steel / PVC access tubes.',
                'Winch Encoder: Depth encoder resolution and waterproof armored cable length matched to pile depth.',
                'Monitoring: Vibrating-wire piezometers, inclinometers & triaxial vibration geophones.',
            ]),
        ],
        fs=17,
    )

    gen_stacked_rows(
        'instrument-calibration-handover-dossier.webp', 1100, 680,
        'Pre-Shipment Verification & Calibration Handover Checklist (Unit 04)',
        'Four mandatory verification checks prior to releasing testing instrumentation and monitoring systems',
        [
            ('STEP 1 · SERIAL-NUMBERED BILL OF MATERIALS CHECK', '#0369a1',
             'Cross-check main DAQ serial number, matched sensor kits, spare cable reels, charger/voltage specs for the destination mains, and software licensing against the confirmed PO.'),
            ('STEP 2 · FACTORY FUNCTIONAL & PAIRED CALIBRATION REVIEW', '#15803d',
             'Verify dated calibration certificates matching each load cell, strain transducer, accelerometer, and vibrating-wire sensor serial number, including linearity and zero-drift.'),
            ('STEP 3 · CONNECTOR COMPATIBILITY & FIELD-KIT COMPLETENESS', '#c2410c',
             'Test wet-mate connectors, winch depth wheel accuracy, accelerometer mounting blocks, and waterproof transit cases before cargo dispatch to avoid site downtime.'),
            ('STEP 4 · COMMISSIONING & OPERATOR TRAINING HANDOVER', '#6d28d9',
             'Confirm baseline field-setup walkthrough, software file-export formats, battery care instructions, and clear local/international technical support contacts upon delivery.'),
        ],
    )

    print('All 13 V1.2 engineering schematic WebPs generated cleanly.')
