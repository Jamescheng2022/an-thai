"""Generate clean, non-fabricated engineering workflow and decision schematics for Steel Structures & Cement/Mining Articles."""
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
    lines = []
    cur = []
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
    draw.text((34, 20), title, font=get_font(22, bold=True), fill='#f8fafc')
    draw.text((34, 54), subtitle, font=get_font(13), fill='#94a3b8')
    draw.text((W - 280, 32), 'AN-THAI ENGINEERING · ILLUSTRATIVE', font=get_font(12, bold=True), fill='#fb923c')


def gen_steel_workflow():
    W, H = 1100, 680
    img = Image.new('RGB', (W, H), '#0b1220')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, 'Structural Steel RFQ to Pre-Shipment Verification Hold Points',
                '4-stage quality & traceability chain for direct supply or independent buyer-side procurement')

    stages = [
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
    ]

    cols = [(32, 120, 526, 372), (558, 120, 1068, 372), (32, 396, 526, 648), (558, 396, 1068, 648)]
    for (x1, y1, x2, y2), (title, color, bullets) in zip(cols, stages):
        draw_card(draw, [x1, y1, x2, y2], '#111c30', color, width=2)
        draw.text((x1 + 20, y1 + 18), title, font=get_font(15, bold=True), fill=color)
        y = y1 + 52
        for b in bullets:
            draw.ellipse([x1 + 22, y + 6, x1 + 28, y + 12], fill=color)
            y = draw_wrapped_text(draw, b, (x1 + 38, y), x2 - x1 - 56, get_font(13), '#e2e8f0', line_gap=3) + 8

    out = OUT_DIR / 'steel-rfq-mtc-holdpoint-workflow.webp'
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


def gen_cement_rfq_inputs():
    W, H = 1100, 680
    img = Image.new('RGB', (W, H), '#0b1220')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, 'Cement & Mineral Grinding RFQ: Six Mandatory Process Inputs',
                'Process parameters required prior to preliminary sizing of VRMs, ball mills, roller presses, or crushers')

    items = [
        ('01 · FEED MATERIAL & GRINDABILITY', '#38bdf8', 'Specify rock/ore chemistry, Bond Work Index (BWI kWh/t), abrasiveness index, and silica/clay content. Guessing grindability risks under-sized mill drives and unbalanced recirculating loads.'),
        ('02 · MOISTURE & DRYING HEAT DUTY', '#fb923c', 'Provide seasonal peak vs average moisture (%). Elevated feed moisture (often evaluated starting around 4–6% with clay) requires internal VRM hot-gas drying or external pre-dryers ahead of ball mills.'),
        ('03 · FEED & PRODUCT PSD TARGET', '#4ade80', 'Define top lump size (mm) leaving primary crusher and target product fineness (Blaine cm²/g or P80 / P95 micron passing) plus allowable oversize.'),
        ('04 · THROUGHPUT & OPERATING HOURS', '#a78bfa', 'State rated dry metric tons per hour (tph), annual operating hours, and seasonal storage buffer so separator and conveyor surge capacities match.'),
        ('05 · UTILITIES, POWER & DUST LIMITS', '#facc15', 'Specify local grid voltage/frequency, ambient temperature/altitude, water availability, and stack particulate emission threshold (mg/Nm³) for baghouse sizing.'),
        ('06 · EP vs. EPC SCOPE BOUNDARY', '#f472b6', 'Lock mechanical supply vs civil foundations, structural steel towers, PLC/MCC automation, erection supervision, and performance guarantee testing rules.'),
    ]

    for idx, (title, color, desc) in enumerate(items):
        col = idx % 2
        row = idx // 2
        x1 = 32 + col * 528
        y1 = 118 + row * 176
        x2 = x1 + 508
        y2 = y1 + 160
        draw_card(draw, [x1, y1, x2, y2], '#111c30', color, width=2)
        draw.text((x1 + 20, y1 + 16), title, font=get_font(15, bold=True), fill=color)
        draw_wrapped_text(draw, desc, (x1 + 20, y1 + 48), 468, get_font(13), '#e2e8f0', line_gap=5)

    out = OUT_DIR / 'cement-mining-grinding-rfq-inputs.webp'
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


def gen_mill_comparison():
    W, H = 1100, 680
    img = Image.new('RGB', (W, H), '#0b1220')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, 'Illustrative Grinding Circuit Architecture Comparison Matrix',
                'Comparing Ball Mill, Vertical Roller Mill (VRM), and Roller Press + Ball Mill interfaces (project confirmation required)')

    cols = [
        ('CLOSED-CIRCUIT BALL MILL', '#38bdf8', [
            'Strengths: Proven mechanical simplicity, flexible fineness control for multiple cement grades, easy liner/ball replenishment.',
            'Moisture Handling: Limited internal drying; higher feed moisture needs separate drying chamber or rotary dryer.',
            'Civil & Footprint: Moderate elevation; long horizontal footprint requiring heavy concrete trunnion piers.',
            'Typical Fit: Moderate capacity lines, blended grinding stations, or sites prioritizing familiar maintenance.',
        ]),
        ('VERTICAL ROLLER MILL (VRM)', '#4ade80', [
            'Strengths: Combines crushing, grinding, drying, and high-efficiency air separation in one vertical tower.',
            'Moisture Handling: High internal hot-gas drying capacity suitable for wet slag, raw meal, or damp limestone.',
            'Civil & Footprint: Compact floor area with taller steel support frame and dynamic foundation isolation.',
            'Typical Fit: Large cement/slag lines where specific power savings and integrated drying govern lifecycle cost.',
        ]),
        ('ROLLER PRESS + FINISH BALL MILL', '#fb923c', [
            'Strengths: High-pressure bed comminution creates micro-cracks before finish milling, raising existing line tph.',
            'Moisture Handling: Requires stable feed distribution and strict tramp-iron removal ahead of high-pressure rolls.',
            'Civil & Footprint: Modular brownfield retrofit friendly; adds pre-grinding tower, V-separator & elevator loop.',
            'Typical Fit: Capacity expansion and energy optimization on existing ball-mill grinding plants.',
        ]),
    ]

    for idx, (title, color, pts) in enumerate(cols):
        x1 = 28 + idx * 354
        y1 = 118
        x2 = x1 + 336
        y2 = 648
        draw_card(draw, [x1, y1, x2, y2], '#111c30', color, width=2)
        draw.text((x1 + 18, y1 + 20), title, font=get_font(15, bold=True), fill=color)
        y = y1 + 60
        for p in pts:
            draw.ellipse([x1 + 18, y + 6, x1 + 24, y + 12], fill=color)
            y = draw_wrapped_text(draw, p, (x1 + 34, y), 284, get_font(13), '#e2e8f0', line_gap=4) + 14

    out = OUT_DIR / 'grinding-mill-selection-comparison.webp'
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


def gen_ep_epc_handover():
    W, H = 1100, 680
    img = Image.new('RGB', (W, H), '#0b1220')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, 'EP vs. EPC Project Scope & Commissioning Verification Gates',
                'Interface alignment from process design through mechanical erection, automation interlocks, and performance testing')

    steps = [
        ('1. PROCESS & INTERFACE MATRIX', '#38bdf8', 'Align equipment tie-in flanges, structural loads for civil design, MCC power list, and dust-collection duct routing.'),
        ('2. EQUIPMENT SUPPLY & FACTORY QA', '#4ade80', 'Monitor alloy/wear-part material certificates, gear-reducer shop run tests, rotor balancing, and export sea-freight packing.'),
        ('3. INSTALLATION & ALIGNMENT', '#fb923c', 'Verify soleplate levelness, mill axis alignment, refractory dry-out curves (if pyro), and conveyor tracking under empty run.'),
        ('4. COMMISSIONING & PERFORMANCE AUDIT', '#a78bfa', 'Audit PLC safety interlocks, no-load/load ramp, target throughput (tph), specific power (kWh/t), and ASTM C204 fineness sampling.'),
    ]

    y = 122
    for title, color, desc in steps:
        draw_card(draw, [36, y, W - 36, y + 118], '#111c30', color, width=2)
        draw.text((58, y + 18), title, font=get_font(16, bold=True), fill=color)
        draw_wrapped_text(draw, desc, (58, y + 48), W - 116, get_font(14), '#e2e8f0', line_gap=4)
        y += 134

    out = OUT_DIR / 'ep-epc-interface-handover-gate.webp'
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


def gen_steel_mtc_grade_bolting():
    W, H = 1100, 680
    img = Image.new('RGB', (W, H), '#0b1220')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, 'EN 10204 3.1 MTC Traceability, Cross-Code Equivalency & Bolting Gates',
                'Physical heat-number chain and fastener verification before cutting, welding, and dispatch')

    blocks = [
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
    ]
    y = 122
    for title, color, pts in blocks:
        draw_card(draw, [34, y, W - 34, y + 162], '#111c30', color, width=2)
        draw.text((56, y + 18), title, font=get_font(16, bold=True), fill=color)
        py = y + 54
        for p in pts:
            draw.ellipse([58, py + 6, 64, py + 12], fill=color)
            py = draw_wrapped_text(draw, p, (76, py), W - 130, get_font(14), '#e2e8f0', line_gap=4) + 10
        y += 178

    out = OUT_DIR / 'steel-mtc-grade-bolting-checklist.webp'
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


def gen_cement_circuit_overview():
    W, H = 1200, 670
    img = Image.new('RGB', (W, H), '#0b1220')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, 'Cement & Mineral Grinding Line: Engineering Data & Process Architecture',
                'Conceptual RFQ sizing schematic linking comminution mechanics, utilities, dedusting, and EP/EPC commissioning')

    cards = [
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
            'Grid MV MCC & PLC safety interlocks',
        ]),
        ('STAGE D · EP / EPC HANDOVER', '#a78bfa', [
            'Civil anchor & tower load matrix',
            'Wear-liner metallurgy & spares kit',
            'ASTM C204 Blaine & kWh/t PG test',
        ]),
    ]
    for idx, (title, color, pts) in enumerate(cards):
        col = idx % 2
        row = idx // 2
        x1 = 36 + col * 574
        y1 = 122 + row * 260
        x2 = x1 + 554
        y2 = y1 + 236
        draw_card(draw, [x1, y1, x2, y2], '#111c30', color, width=2)
        draw.text((x1 + 22, y1 + 20), title, font=get_font(16, bold=True), fill=color)
        py = y1 + 64
        for p in pts:
            draw.ellipse([x1 + 24, py + 7, x1 + 30, py + 13], fill=color)
            py = draw_wrapped_text(draw, p, (x1 + 42, py), 490, get_font(15), '#e2e8f0', line_gap=5) + 16

    out = OUT_DIR / 'cement-mining-circuit-overview-schematic.webp'
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


def gen_dedusting_mcc_interface():
    W, H = 1100, 680
    img = Image.new('RGB', (W, H), '#0b1220')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, 'Grinding Circuit Auxiliaries: Conveying, Dedusting & MCC',
                'Secondary throughput constraints commonly missed when upgrading mill tonnage or air-swept circuits')

    items = [
        ('CONVEYING & RECIRCULATING ELEVATORS', '#38bdf8',
         'Size apron feeders, belt conveyors, air slides, and bucket elevators for peak recirculating load rather than average finished tph, preventing spillback on high-circulating separator loops.'),
        ('DYNAMIC SEPARATOR & AIRFLOW LOOP', '#4ade80',
         'Match classifier rotor speed range and duct pressure drop against mill exhaust velocity so coarse reject grit returns cleanly without choking finished product Blaine fineness.'),
        ('PULSE-JET BAGHOUSE & ID FAN MARGIN', '#fb923c',
         'Audit air-to-cloth ratio, compressed air header pressure, high-moisture dew-point insulation, stack mg/Nm³ limit, and induced-draft fan static pressure reserve.'),
        ('MEDIUM-VOLTAGE MCC & PLC INTERLOCKS', '#a78bfa',
         'Define altitude and ambient derating, MV switchgear voltage/frequency (380V–10kV, 50/60Hz), locked lubrication/bearing trips, and belt-weigher calibration access.'),
    ]
    y = 122
    for title, color, desc in items:
        draw_card(draw, [34, y, W - 34, y + 118], '#111c30', color, width=2)
        draw.text((56, y + 16), title, font=get_font(15, bold=True), fill=color)
        draw_wrapped_text(draw, desc, (56, y + 46), W - 112, get_font(13), '#e2e8f0', line_gap=4)
        y += 134

    out = OUT_DIR / 'grinding-dedusting-mcc-interface-diagram.webp'
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


if __name__ == '__main__':
    gen_steel_workflow()
    gen_cement_rfq_inputs()
    gen_mill_comparison()
    gen_ep_epc_handover()
    gen_steel_mtc_grade_bolting()
    gen_cement_circuit_overview()
    gen_dedusting_mcc_interface()
    print('All 7 schematic WebP visuals generated.')
