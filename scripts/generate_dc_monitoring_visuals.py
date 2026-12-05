"""Generate desktop and mobile-legible programmatic engineering schematics for AN-THAI Data Center live-campus monitoring guide."""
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


def draw_wrapped_text(draw, text, pos, max_width, font, fill, line_gap=5):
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


def draw_mobile_header(draw, W, title, subtitle):
    draw.rectangle([0, 0, W, 114], fill='#0f172a')
    draw.text((20, 12), 'AN-THAI ENGINEERING · ILLUSTRATIVE', font=get_font(12, bold=True), fill='#fb923c')
    y = draw_wrapped_text(draw, title, (20, 34), W - 40, get_font(17, bold=True), '#f8fafc', line_gap=3)
    draw_wrapped_text(draw, subtitle, (20, y + 6), W - 40, get_font(12), '#cbd5e1', line_gap=2)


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
        draw.text((x1 + 22, y1 + 18), c_title, font=get_font(16, bold=True), fill=color)
        y = y1 + 54
        for b in bullets:
            draw.ellipse([x1 + 22, y + 8, x1 + 29, y + 15], fill=color)
            y = draw_wrapped_text(draw, b, (x1 + 40, y), cw - 60, get_font(15), '#1e293b', line_gap=5) + 12
    out = OUT_DIR / out_name
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name, img.size)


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
    print('Generated', out.name, img.size)


def gen_cross_section_layout(out_name, W, H):
    img = Image.new('RGB', (W, H), '#f1f5f9')
    draw = ImageDraw.Draw(img)
    draw_header(
        draw, W,
        'Brownfield Data Center Instrumentation Layout (Not to Scale)',
        'Coupled protection perimeter between energized Phase-I hall and Phase-II piling / excavation'
    )

    draw_card(draw, [30, 112, W - 30, 442], '#ffffff', '#0f172a')
    gy = 242
    draw.line([(54, gy), (W - 54, gy)], fill='#334155', width=2)

    draw.rectangle([54, gy + 2, W - 54, 340], fill='#e2e8f0')
    draw.text((64, gy + 8), 'EXISTING GRADE / APRON SLAB', font=get_font(11, bold=True), fill='#475569')
    draw.text((64, 282), 'Soft Clay / Alluvial Horizon (High Pore-Pressure Sensitivity)', font=get_font(12, bold=True), fill='#334155')
    draw.rectangle([54, 340, W - 54, 424], fill='#cbd5e1')
    draw.text((64, 372), 'Stiff Clay / Dense Sand Bearing Stratum (Driven / Bored Pile Toe Zone)', font=get_font(12, bold=True), fill='#1e293b')

    draw.rounded_rectangle([62, 134, 422, gy - 4], radius=6, fill='#dbeafe', outline='#1d4ed8', width=2)
    draw.text((78, 146), 'PHASE-I LIVE DATA HALL (ENERGIZED)', font=get_font(14, bold=True), fill='#1e3a8a')
    draw.text((78, 172), 'Server racks, UPS/battery rooms, chilled-water headers', font=get_font(12), fill='#1e40af')
    draw.text((78, 196), 'Sensors: Triaxial geophones + Optical settlement points', font=get_font(12, bold=True), fill='#0f172a')

    draw.rectangle([620, gy - 4, 640, 398], fill='#334155')
    draw.text((545, 130), 'RETAINING WALL', font=get_font(12, bold=True), fill='#0f172a')
    draw.text((545, 148), '+ INCLINOMETER', font=get_font(12, bold=True), fill='#b45309')
    draw.line([(630, 170), (630, gy - 4)], fill='#b45309', width=2)

    draw.rounded_rectangle([438, 170, 604, gy - 4], radius=6, fill='#fef3c7', outline='#d97706', width=1)
    draw.text((448, 180), 'BUFFER / MEP YARD', font=get_font(12, bold=True), fill='#92400e')
    draw.text((448, 200), 'VW Piezometers +', font=get_font(11), fill='#78350f')
    draw.text((448, 216), 'Surface Markers', font=get_font(11), fill='#78350f')

    draw.rounded_rectangle([668, 134, W - 54, gy - 4], radius=6, fill='#fee2e2', outline='#dc2626', width=2)
    draw.text((684, 146), 'PHASE-II CONSTRUCTION ZONE', font=get_font(14, bold=True), fill='#991b1b')
    draw.text((684, 172), 'Piling rigs, pile-cap excavation, dewatering wells', font=get_font(12), fill='#7f1d1d')
    draw.text((684, 196), 'Controls: PPV alerts, strutting, hydraulic stability plan', font=get_font(12, bold=True), fill='#0f172a')

    for px, lbl, col in [(515, 'Piezometer', '#0284c7'), (740, 'Phase-II Pile', '#dc2626'), (860, 'Phase-II Pile', '#dc2626')]:
        draw.rectangle([px, gy + 2, px + 14, 392], fill=col)
        draw.text((px - 22, 398), lbl, font=get_font(11, bold=True), fill=col)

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
    print('Generated', out.name, img.size)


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
    print('Generated', out.name, img.size)


def gen_mobile_cards(out_name, title, subtitle, cards):
    """Render a 400px-wide mobile-first stacked schematic with large 15px-17px fonts."""
    W = 400
    # Pre-measure exact vertical height dynamically so cards fit tightly with zero overflow
    tmp = Image.new('RGB', (W, 100), '#f1f5f9')
    td = ImageDraw.Draw(tmp)
    y = 128
    measured = []
    for c_title, color, body_lines in cards:
        ty_end = draw_wrapped_text(td, c_title, (28, y + 14), W - 56, get_font(15, bold=True), color, line_gap=4)
        by = ty_end + 8
        for line in body_lines:
            by = draw_wrapped_text(td, line, (28, by), W - 56, get_font(14), '#1e293b', line_gap=4) + 6
        card_end = by + 10
        measured.append((y, card_end, c_title, color, body_lines))
        y = card_end + 14
    H = y + 6
    img = Image.new('RGB', (W, H), '#f1f5f9')
    draw = ImageDraw.Draw(img)
    draw_mobile_header(draw, W, title, subtitle)
    for y1, y2, c_title, color, body_lines in measured:
        draw_card(draw, [14, y1, W - 14, y2], '#ffffff', color)
        by = draw_wrapped_text(draw, c_title, (28, y1 + 14), W - 56, get_font(15, bold=True), color, line_gap=4) + 8
        for line in body_lines:
            by = draw_wrapped_text(draw, line, (28, by), W - 56, get_font(14), '#1e293b', line_gap=4) + 6
    out = OUT_DIR / out_name
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name, img.size)


if __name__ == '__main__':
    # 1. Cover (1200x670, tighter vertical rhythm & larger readable text)
    gen_grid_4_cards(
        'dc-live-campus-monitoring-cover.webp', 1200, 670,
        'Phased Data Center Expansion Beside Live Halls: Monitoring Architecture',
        'Pre-construction baselines, vibration isolation, wall deflection & groundwater controls',
        [
            ('1. PRE-CONSTRUCTION BASELINE', '#0f766e', [
                'Log ambient HVAC, generator test & road vibration spectra across live server halls.',
                'Survey optical settlement benchmarks, apron cracks & utility elevations.',
                'Confirm OEM vibration/shock tolerances for storage, UPS switchgear & chillers.'
            ]),
            ('2. VIBRATION & FREQUENCY ISOLATION', '#b91c1c', [
                'Deploy triaxial geophones on Phase-I foundation, rack slabs & upper mechanical decks.',
                'Apply ISO 4866 measurement rules & DIN 4150-3 building limits beside stricter IT specs.',
                'Gate driven/bored/PDA impact energy and cushion damping on live waveforms.'
            ]),
            ('3. WALL DEFLECTION & PORE-PRESSURE', '#b45309', [
                'Track retaining-wall bulge via inclinometers (ASTM D6230-21e01 / ISO 18674-3).',
                'Monitor clay/sand aquifer heads via VW piezometers (ISO 18674-4:2020).',
                'Protect Phase-I chilled-water headers, fuel lines & apron slabs from downdrag.'
            ]),
            ('4. TRIGGER-ACTION PLAN (TARP) & DAQ', '#1d4ed8', [
                'Lock Green / Amber / Red alert limits across owner, designer & piling contractor.',
                'Verify automated DAQ telemetry, 220V/50Hz UPS backup & SI-traceable calibration.',
                'Halt triggering piling/excavation on Red alert; keep pumps under stability plan.'
            ])
        ]
    )

    # 2. Layout desktop + mobile
    gen_cross_section_layout('dc-brownfield-instrumentation-layout.webp', 1100, 680)
    gen_mobile_cards(
        'dc-brownfield-instrumentation-layout-mobile.webp',
        'Brownfield Campus Monitoring Zones',
        'Phase-I live hall protection beside Phase-II ground works',
        [
            ('ZONE 1: PHASE-I LIVE DATA HALL', '#1d4ed8', [
                'Energized racks, UPS/battery rooms & chilled-water headers.',
                'Sensors: Triaxial geophones (foundation + top deck) & optical settlement benchmarks.'
            ]),
            ('ZONE 2: BUFFER / MEP YARD & WALL', '#b45309', [
                'Inclinometer casings inside retaining wall & adjacent soil (ASTM D6230 / ISO 18674-3).',
                'VW piezometers across soft clay & bearing sand (ISO 18674-4).'
            ]),
            ('ZONE 3: PHASE-II PILING & EXCAVATION', '#dc2626', [
                'Piling rigs, pile-cap excavation & dewatering perimeter.',
                'Controls: PPV alerts, strutting & engineer-approved hydraulic stability plan.'
            ])
        ]
    )

    # 3. Vibration comparison desktop + mobile
    gen_two_col_vs_schematic(
        'dc-vibration-ppv-vs-equipment-thresholds.webp', 1100, 680,
        'Structural Damage Codes vs. Live Data Hall Operational Sensitivity',
        'Why structural standards alone are not sufficient to protect energized IT, cooling & power hardware',
        (
            'STRUCTURAL INTEGRITY CODES', '#1d4ed8',
            'Measurement framework (ISO 4866:2010) & structural PPV limits (e.g., DIN 4150-3:2016-12)',
            [
                ('DIN 4150-3:2016-12 Structural Limits',
                 'Provides guideline PPV limits (mm/s) by frequency band at foundations and topmost floors to prevent structural distress.'),
                ('ISO 4866:2010 Measurement Guidance',
                 'Defines instrumentation, transducer mounting, and signal processing principles; relies on adopted codes for limits.'),
                ('Limitation for Live Data Centers',
                 'Building structural limits can exceed micro-vibration levels that disturb sensitive drives or protective relays.')
            ]
        ),
        (
            'LIVE DATA HALL OPERATIONAL LIMITS', '#dc2626',
            'Focus: Zero unplanned downtime on energized IT, mechanical & electrical systems (Project / OEM Spec)',
            [
                ('High-Density Storage & Optical Links',
                 'Mechanical shock or narrow-band resonance can trigger drive head-parking, I/O latency spikes, or optical micro-slips.'),
                ('Switchgear, UPS & Chiller Controls',
                 'Vibration switches on cooling towers/chillers and mechanical relays in MV switchgear may trip below structural limits.'),
                ('Required Action: Ambient Baseline + OEM Lock',
                 'Set project-specific PPV/acceleration limits from ambient pre-construction spectra and vendor installation specs.')
            ]
        ),
        'Engineering Rule: Enforce the stricter envelope between adopted structural limits and verified OEM operational tolerances.'
    )
    gen_mobile_cards(
        'dc-vibration-ppv-vs-equipment-thresholds-mobile.webp',
        'Structural Codes vs. Live IT Limits',
        'Why structural PPV codes alone are not sufficient',
        [
            ('DIN 4150-3:2016-12 (STRUCTURAL LIMITS)', '#1d4ed8', [
                'Provides frequency-dependent PPV limits at foundations and topmost floors to prevent architectural/structural distress.'
            ]),
            ('ISO 4866:2010 (MEASUREMENT GUIDE)', '#0284c7', [
                'Establishes transducer placement and vibration evaluation methods; does not itself prescribe numerical damage limits.'
            ]),
            ('LIVE DATA HALL OEM TOLERANCES', '#dc2626', [
                'Storage drives, optical interconnects, UPS relays & chillers can trip well below structural limits.',
                'Rule: Enforce the stricter envelope between structural limits and verified OEM tolerances, using ambient baselines to inform alert levels.'
            ])
        ]
    )

    # 4. Soft-clay coupling desktop + mobile
    soft_clay_rows = [
        ('STEP 1: EXCAVATION UNLOADING & WALL BULGE (ASTM D6230-21e01 / ISO 18674-3:2017)', '#b45309',
         'Deep pile-cap or basement excavation relieves lateral earth pressure, causing retaining-wall deflection below strut levels. Inclinometer casings track displacement profiles before surface cracks appear.'),
        ('STEP 2: UNCONTROLLED DEWATERING & PORE-PRESSURE DROP (ISO 18674-4:2020)', '#0284c7',
         'Pumping groundwater without hydraulic cutoff lowers pore water pressure in compressible soft clay and silt lenses, increasing effective vertical stress beneath adjacent Phase-I zones.'),
        ('STEP 3: TIME-DELAYED CONSOLIDATION & DIFFERENTIAL UTILITY SETTLEMENT', '#dc2626',
         'Even when main Phase-I data halls sit on deep piles, slab-on-grade yards, fuel lines, chilled-water headers, and electrical duct banks can settle differentially at pile-cap transitions.'),
        ('STEP 4: COUPLED CALIBRATION & MITIGATION CHECK', '#0f766e',
         'Correlating piezometer trends, inclinometer wall toes, and optical prism/leveling surveys separates immediate elastic wall deflection from ongoing consolidation settlement.')
    ]
    gen_stacked_rows(
        'dc-soft-clay-inclinometer-piezometer-coupling.webp', 1100, 680,
        'Soft-Clay Coupled Risk: Wall Movement, Drawdown & Settlement',
        'How excavation & dewatering in Bangkok / EEC soft clays affect adjacent Phase-I aprons and utilities',
        soft_clay_rows
    )
    gen_mobile_cards(
        'dc-soft-clay-inclinometer-piezometer-coupling-mobile.webp',
        'Soft-Clay Coupled Settlement Risk',
        'Wall movement & dewatering impact on live Phase-I yards',
        [
            ('1. EXCAVATION WALL BULGE', '#b45309', [
                'Retaining-wall deflection tracked by inclinometers (ASTM D6230-21e01 / ISO 18674-3:2017) before cracks surface.'
            ]),
            ('2. PORE-PRESSURE DRAWDOWN', '#0284c7', [
                'Dewatering without cutoff drops piezometric heads (ISO 18674-4:2020), increasing effective stress in clay.'
            ]),
            ('3. DIFFERENTIAL UTILITY SETTLEMENT', '#dc2626', [
                'Slab-on-grade yards, chilled-water headers & duct banks settle unevenly beside pile-supported halls.'
            ]),
            ('4. COUPLED VERIFICATION', '#0f766e', [
                'Combine piezometer, inclinometer & optical leveling to separate wall bulge from consolidation.'
            ])
        ]
    )

    # 5. TARP escalation desktop + mobile
    tarp_rows = [
        ('TIER 0 — PRE-CONSTRUCTION BASELINE & CALIBRATION AUDIT', '#475569',
         'Verify SI/national-standard-traceable calibration records, install & zero inclinometers/piezometers/geophones, and record multi-day ambient vibration and diurnal thermal baselines per project spec.'),
        ('GREEN — ROUTINE CONSTRUCTION & DAILY SCHEDULED LOGGING', '#0f766e',
         'All PPV, piezometric, wall deflection, and settlement readings remain inside normal design envelopes; automated logger heartbeats and UPS battery health verified daily.'),
        ('AMBER (REVIEW / ALERT) — STEPPED FREQUENCY & METHOD ADJUSTMENT', '#d97706',
         'Approaching project-defined alert limits triggers immediate engineering review, increased reading cadence, reduced hammer energy / pre-boring, or additional strut preloading.'),
        ('RED (ACTION / STOP-WORK) — HALT TRIGGERING WORK & PROTECT STABILITY', '#dc2626',
         'Suspends triggering piling or open-cut excavation immediately; keep dewatering & pressure-relief controls under the geotechnical engineer approved emergency stability procedure until safety is verified.')
    ]
    gen_stacked_rows(
        'dc-monitoring-trigger-action-escalation-matrix.webp', 1100, 680,
        'Live-Campus Trigger-Action Response Plan (TARP) & Handover Protocol',
        'Pre-agreed alert tiers, telemetry verification & stop-work escalation before Phase-II mobilization',
        tarp_rows
    )
    gen_mobile_cards(
        'dc-monitoring-trigger-action-escalation-matrix-mobile.webp',
        'Live-Campus TARP Escalation Tiers',
        'Pre-agreed vibration & geotechnical alert protocol',
        [
            ('TIER 0: BASELINE & CALIBRATION', '#475569', [
                'Verify SI/national-standard-traceable calibration records and log multi-day ambient vibration & thermal baselines.'
            ]),
            ('GREEN: ROUTINE LOGGING', '#0f766e', [
                'Readings inside design envelope; daily DAQ heartbeat and 220V/50Hz UPS health checks.'
            ]),
            ('AMBER: METHOD ADJUSTMENT', '#d97706', [
                'Increase reading cadence, lower hammer energy / pre-bore, or install supplemental struts.'
            ]),
            ('RED: STOP TRIGGERING WORK', '#dc2626', [
                'Halt triggering piling or open-cut excavation at once; keep dewatering & pressure relief under the geotechnical engineer approved emergency stability procedure.'
            ])
        ]
    )
