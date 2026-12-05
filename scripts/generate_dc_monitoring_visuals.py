"""Generate original programmatic engineering schematics for AN-THAI Data Center live-campus monitoring guide."""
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


def draw_card(draw, box, fill, accent):
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=10, fill=fill, outline='#cbd5e1', width=1)
    draw.rectangle([x1 + 14, y1, x2 - 14, y1 + 4], fill=accent)


def draw_header(draw, W, title, subtitle):
    draw.rectangle([0, 0, W, 94], fill='#0f172a')
    draw.text((34, 18), title, font=get_font(19, bold=True), fill='#f8fafc')
    draw.text((34, 54), subtitle, font=get_font(13), fill='#cbd5e1')
    draw.text((W - 285, 32), 'AN-THAI ENGINEERING · ILLUSTRATIVE', font=get_font(12, bold=True), fill='#fb923c')


def gen_grid_4_cards(out_name, W, H, title, subtitle, cards):
    img = Image.new('RGB', (W, H), '#f1f5f9')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, title, subtitle)
    margin = 30
    gap = 20
    cw = (W - 2 * margin - gap) // 2
    ch = (H - 118 - margin - gap) // 2
    for idx, (c_title, color, bullets) in enumerate(cards):
        col, row = idx % 2, idx // 2
        x1 = margin + col * (cw + gap)
        y1 = 114 + row * (ch + gap)
        x2, y2 = x1 + cw, y1 + ch
        draw_card(draw, [x1, y1, x2, y2], '#ffffff', color)
        draw.text((x1 + 20, y1 + 16), c_title, font=get_font(15, bold=True), fill=color)
        y = y1 + 50
        for b in bullets:
            draw.ellipse([x1 + 22, y + 7, x1 + 28, y + 13], fill=color)
            y = draw_wrapped_text(draw, b, (x1 + 38, y), cw - 56, get_font(14), '#1e293b', line_gap=4) + 8
    out = OUT_DIR / out_name
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


def gen_two_col_vs_schematic(out_name, W, H, title, subtitle, left_box, right_box, footer_note):
    img = Image.new('RGB', (W, H), '#f1f5f9')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, title, subtitle)
    margin = 30
    gap = 24
    cw = (W - 2 * margin - gap) // 2
    top_y = 114
    bot_y = H - 102
    for idx, (b_title, color, sub, items) in enumerate([left_box, right_box]):
        x1 = margin + idx * (cw + gap)
        x2 = x1 + cw
        draw_card(draw, [x1, top_y, x2, bot_y], '#ffffff', color)
        draw.text((x1 + 22, top_y + 18), b_title, font=get_font(16, bold=True), fill=color)
        y = draw_wrapped_text(draw, sub, (x1 + 22, top_y + 46), cw - 44, get_font(13, bold=True), '#475569', line_gap=3) + 14
        for heading, desc in items:
            draw.rounded_rectangle([x1 + 20, y, x2 - 20, y + 96], radius=8, fill='#f8fafc', outline='#e2e8f0', width=1)
            draw.text((x1 + 32, y + 10), heading, font=get_font(14, bold=True), fill='#0f172a')
            draw_wrapped_text(draw, desc, (x1 + 32, y + 34), cw - 68, get_font(13), '#334155', line_gap=3)
            y += 108

    draw_card(draw, [margin, H - 84, W - margin, H - 24], '#ffffff', '#0f172a')
    draw_wrapped_text(draw, footer_note, (margin + 20, H - 68), W - 2 * margin - 40, get_font(13, bold=True), '#1e293b', line_gap=3)
    out = OUT_DIR / out_name
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


def gen_cross_section_layout(out_name, W, H):
    img = Image.new('RGB', (W, H), '#f1f5f9')
    draw = ImageDraw.Draw(img)
    draw_header(
        draw, W,
        'Brownfield Data Center Instrumentation Layout (Not to Scale)',
        'Coupled protection perimeter between energized Phase-I hall and Phase-II piling / excavation'
    )

    # Top schematic zone
    draw_card(draw, [30, 112, W - 30, 442], '#ffffff', '#0f172a')
    # Ground surface line
    gy = 242
    draw.line([(54, gy), (W - 54, gy)], fill='#334155', width=2)

    # Soft clay and bearing sand layers
    draw.rectangle([54, gy + 2, W - 54, 340], fill='#e2e8f0')
    draw.text((64, gy + 8), 'EXISTING GRADE / APRON SLAB', font=get_font(11, bold=True), fill='#475569')
    draw.text((64, 282), 'Soft Clay / Alluvial Horizon (High Pore-Pressure Sensitivity)', font=get_font(12, bold=True), fill='#334155')
    draw.rectangle([54, 340, W - 54, 424], fill='#cbd5e1')
    draw.text((64, 372), 'Stiff Clay / Dense Sand Bearing Stratum (Driven / Bored Pile Toe Zone)', font=get_font(12, bold=True), fill='#1e293b')

    # Phase I Live Hall box on left
    draw.rounded_rectangle([62, 134, 422, gy - 4], radius=6, fill='#dbeafe', outline='#1d4ed8', width=2)
    draw.text((78, 146), 'PHASE-I LIVE DATA HALL (ENERGIZED)', font=get_font(14, bold=True), fill='#1e3a8a')
    draw.text((78, 172), 'Server racks, UPS/battery rooms, chilled-water headers', font=get_font(12), fill='#1e40af')
    draw.text((78, 196), 'Sensors: Triaxial geophones + Optical settlement points', font=get_font(12, bold=True), fill='#0f172a')

    # Retaining wall & Phase II excavation/piling on right
    draw.rectangle([620, gy - 4, 640, 398], fill='#334155')
    draw.text((545, 130), 'RETAINING WALL', font=get_font(12, bold=True), fill='#0f172a')
    draw.text((545, 148), '+ INCLINOMETER', font=get_font(12, bold=True), fill='#b45309')
    draw.line([(630, 170), (630, gy - 4)], fill='#b45309', width=2)

    # Piezometer & utility corridor in buffer zone
    draw.rounded_rectangle([438, 170, 604, gy - 4], radius=6, fill='#fef3c7', outline='#d97706', width=1)
    draw.text((448, 180), 'BUFFER / MEP YARD', font=get_font(12, bold=True), fill='#92400e')
    draw.text((448, 200), 'VW Piezometers +', font=get_font(11), fill='#78350f')
    draw.text((448, 216), 'Surface Markers', font=get_font(11), fill='#78350f')

    # Phase II zone
    draw.rounded_rectangle([668, 134, W - 54, gy - 4], radius=6, fill='#fee2e2', outline='#dc2626', width=2)
    draw.text((684, 146), 'PHASE-II CONSTRUCTION ZONE', font=get_font(14, bold=True), fill='#991b1b')
    draw.text((684, 172), 'Piling rigs, pile-cap excavation, dewatering wells', font=get_font(12), fill='#7f1d1d')
    draw.text((684, 196), 'Controls: PPV alerts, strutting, recharge/cutoff checks', font=get_font(12, bold=True), fill='#0f172a')

    # Vertical boreholes/piles markers
    for px, lbl, col in [(515, 'Piezometer', '#0284c7'), (740, 'Phase-II Pile', '#dc2626'), (860, 'Phase-II Pile', '#dc2626')]:
        draw.rectangle([px, gy + 2, px + 14, 392], fill=col)
        draw.text((px - 22, 398), lbl, font=get_font(11, bold=True), fill=col)

    # Bottom 3 summary cards
    cards = [
        ('1. Vibration Path', '#dc2626', 'Triaxial geophones at Phase-I slab, rack plinths & top floor isolate transient piling PPV and frequency.'),
        ('2. Lateral Wall & Soil', '#d97706', 'Inclinometer casing in wall & ground tracks lateral deflection profiles (ASTM D6230 / ISO 18674-3).'),
        ('3. Groundwater & Settlement', '#0284c7', 'VW piezometers (ISO 18674-4) & precision leveling tie pore-pressure drop to consolidation settlement.'),
    ]
    cw = (W - 60 - 40) // 3
    for i, (ct, cc, cd) in enumerate(cards):
        cx1 = 30 + i * (cw + 20)
        draw_card(draw, [cx1, 462, cx1 + cw, H - 28], '#ffffff', cc)
        draw.text((cx1 + 18, 480), ct, font=get_font(15, bold=True), fill=cc)
        draw_wrapped_text(draw, cd, (cx1 + 18, 512), cw - 36, get_font(13), '#1e293b', line_gap=4)

    out = OUT_DIR / out_name
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


def gen_stacked_rows(out_name, W, H, title, subtitle, rows, card_h=118, gap=16):
    img = Image.new('RGB', (W, H), '#f1f5f9')
    draw = ImageDraw.Draw(img)
    draw_header(draw, W, title, subtitle)
    y = 114
    for r_title, color, body in rows:
        draw_card(draw, [30, y, W - 30, y + card_h], '#ffffff', color)
        draw.text((52, y + 14), r_title, font=get_font(15, bold=True), fill=color)
        draw_wrapped_text(draw, body, (52, y + 44), W - 104, get_font(14), '#1e293b', line_gap=4)
        y += card_h + gap
    out = OUT_DIR / out_name
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name)


if __name__ == '__main__':
    gen_grid_4_cards(
        'dc-live-campus-monitoring-cover.webp', 1200, 670,
        'Phased Data Center Expansion Beside Live Halls: Monitoring Architecture',
        'Pre-construction baselines, real-time vibration, lateral deflection & groundwater controls',
        [
            ('1. PRE-CONSTRUCTION BASELINE (BEFORE MOBILIZATION)', '#0f766e', [
                'Log ambient HVAC, generator test & road vibration spectra across live server halls.',
                'Survey optical settlement benchmarks, existing slab cracks & underground utility elevations.',
                'Confirm OEM vibration/shock tolerances for storage arrays, UPS switchgear & chillers.'
            ]),
            ('2. VIBRATION & FREQUENCY ISOLATION', '#b91c1c', [
                'Deploy triaxial geophones on Phase-I foundation, rack slabs & upper mechanical decks.',
                'Evaluate structural limits (DIN 4150-3:2016-12 / ISO 4866:2010) separately from tighter IT specs.',
                'Gate driven vs. bored piling energy, pre-boring depth & cushion damping on live readings.'
            ]),
            ('3. WALL DEFLECTION & PORE-PRESSURE COUPLING', '#b45309', [
                'Monitor diaphragm/sheet-pile wall lateral shift via inclinometers (ASTM D6230 / ISO 18674-3).',
                'Track soft-clay groundwater drawdown via vibrating-wire piezometers (ISO 18674-4).',
                'Prevent consolidation drag beneath Phase-I chilled-water pipes & external transformer pads.'
            ]),
            ('4. TRIGGER-ACTION RESPONSE PLAN (TARP) & DAQ', '#1d4ed8', [
                'Establish Green / Amber / Red alert thresholds agreed by owner, designer & contractor.',
                'Verify automated DAQ telemetry, 220V/50Hz UPS backup & metrology calibration certificates.',
                'Define mandatory stop-work authority when live-hall operational triggers are approached.'
            ])
        ]
    )

    gen_cross_section_layout('dc-brownfield-instrumentation-layout.webp', 1100, 680)

    gen_two_col_vs_schematic(
        'dc-vibration-ppv-vs-equipment-thresholds.webp', 1100, 680,
        'Structural Damage Codes vs. Live Data Hall Operational Sensitivity',
        'Why structural building standards alone never protect energized IT, cooling & power hardware',
        (
            'STRUCTURAL INTEGRITY CODES', '#1d4ed8',
            'Focus: Preventing architectural cracking or permanent structural distress (DIN 4150-3 / ISO 4866)',
            [
                ('Measured Parameter: Peak Particle Velocity (PPV)',
                 'Evaluates component velocity (mm/s) across frequency bands at foundations and topmost floors (DIN 4150-3:2016-12).'),
                ('Short-Term vs. Long-Term Exposure',
                 'Distinguishes transient piling/compaction impulses from continuous stationary machinery vibrations.'),
                ('Limitation for Live Data Centers',
                 'Structural thresholds can far exceed the micro-vibration levels that disturb sensitive rotating drives or protective relays.')
            ]
        ),
        (
            'LIVE DATA HALL OPERATIONAL LIMITS', '#dc2626',
            'Focus: Zero unplanned downtime on energized IT, mechanical & electrical systems (Project / OEM Spec)',
            [
                ('High-Density Storage & Optical Links',
                 'Mechanical shock or narrow-band resonance can trigger drive head-parking, I/O latency spikes, or optical connector micro-slips.'),
                ('Switchgear, UPS & Chiller Controls',
                 'Vibration switches on cooling towers/chillers and mechanical relays in MV switchgear may trip below structural limits.'),
                ('Required Action: Ambient Baseline + OEM Lock',
                 'Set project-specific PPV/acceleration limits from ambient pre-construction spectra and vendor installation specs.')
            ]
        ),
        'Engineering Rule: Always enforce the stricter envelope between structural code limits and verified live-equipment operational thresholds.'
    )

    gen_stacked_rows(
        'dc-soft-clay-inclinometer-piezometer-coupling.webp', 1100, 680,
        'Soft-Clay Coupled Risk: Wall Movement, Drawdown & Settlement',
        'How excavation & dewatering in Bangkok / EEC soft clays affect adjacent Phase-I aprons and utilities',
        [
            ('STEP 1: EXCAVATION UNLOADING & WALL BULGE (ASTM D6230-21e01 / ISO 18674-3:2017)', '#b45309',
             'Deep pile-cap or basement excavation relieves lateral earth pressure, causing retaining-wall deflection below strut levels. Inclinometer casings track displacement profiles before surface cracks appear.'),
            ('STEP 2: UNCONTROLLED DEWATERING & PORE-PRESSURE DROP (ISO 18674-4:2020)', '#0284c7',
             'Pumping groundwater without hydraulic cutoff lowers pore water pressure in compressible soft clay and silt lenses, increasing effective vertical stress beneath adjacent Phase-I zones.'),
            ('STEP 3: TIME-DELAYED CONSOLIDATION & DIFFERENTIAL UTILITY SETTLEMENT', '#dc2626',
             'Even when main Phase-I data halls sit on deep piles, slab-on-grade yards, fuel lines, chilled-water headers, and electrical duct banks can settle differentially at pile-cap transitions.'),
            ('STEP 4: COUPLED CALIBRATION & MITIGATION CHECK', '#0f766e',
             'Correlating piezometer trends, inclinometer wall toes, and optical prism/leveling surveys separates immediate elastic wall deflection from ongoing consolidation settlement.')
        ]
    )

    gen_stacked_rows(
        'dc-monitoring-trigger-action-escalation-matrix.webp', 1100, 680,
        'Live-Campus Trigger-Action Response Plan (TARP) & Handover Protocol',
        'Pre-agreed alert tiers, telemetry verification & stop-work escalation before Phase-II mobilization',
        [
            ('TIER 0 — PRE-CONSTRUCTION BASELINE & SENSOR CALIBRATION AUDIT', '#475569',
             'Verify ISO-traceable calibration certificates, install & zero inclinometers/piezometers/geophones, and record multi-day ambient vibration and diurnal thermal baseline trends per project spec.'),
            ('GREEN — ROUTINE CONSTRUCTION & DAILY SCHEDULED LOGGING', '#0f766e',
             'All PPV, piezometric, wall deflection, and settlement readings remain inside normal design envelopes; automated logger heartbeats and UPS battery health verified daily.'),
            ('AMBER (REVIEW / ALERT) — STEPPED FREQUENCY & METHOD ADJUSTMENT', '#d97706',
             'Approaching project-defined alert limits triggers immediate engineering review, increased reading cadence, reduced hammer energy / pre-boring, or additional strut preloading.'),
            ('RED (ACTION / STOP-WORK) — IMMEDIATE HOLD & STRUCTURAL VERIFICATION', '#dc2626',
             'Exceeding action threshold suspends adjacent piling/excavation/dewatering immediately until licensed structural & geotechnical engineers confirm Phase-I safety and corrective measures.')
        ]
    )
