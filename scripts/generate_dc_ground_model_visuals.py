"""Generate desktop and mobile-legible programmatic engineering schematics for AN-THAI Data Center soft-clay ground model & proof-load sequencing guide."""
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
    draw.rectangle([0, 0, W, 118], fill='#0f172a')
    draw.text((20, 12), 'AN-THAI ENGINEERING · ILLUSTRATIVE', font=get_font(12, bold=True), fill='#fb923c')
    y = draw_wrapped_text(draw, title, (20, 34), W - 40, get_font(16, bold=True), '#f8fafc', line_gap=3)
    draw_wrapped_text(draw, subtitle, (20, y + 5), W - 40, get_font(12), '#cbd5e1', line_gap=2)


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


def gen_zones_cross_section(out_name, W, H):
    img = Image.new('RGB', (W, H), '#f1f5f9')
    draw = ImageDraw.Draw(img)
    draw_header(
        draw, W,
        'Soft-Clay Differential Settlement & Downdrag Zones (Not to Scale)',
        'Illustrative load & soil-interface map across Bangkok / EEC data center building blocks'
    )

    draw_card(draw, [30, 112, W - 30, 446], '#ffffff', '#0f172a')
    gy = 236
    draw.line([(54, gy), (W - 54, gy)], fill='#334155', width=2)

    # Soil horizons
    draw.rectangle([54, gy + 2, W - 54, 276], fill='#e2e8f0')
    draw.rectangle([54, 276, W - 54, 344], fill='#cbd5e1')
    draw.rectangle([54, 344, W - 54, 384], fill='#fef3c7')
    draw.rectangle([54, 384, W - 54, 430], fill='#bfdbfe')

    # Piles drawn first inside left/right pile zones (unobstructed central label band x=240..880)
    for px in [86, 146, 206]:
        draw.rectangle([px, gy + 2, px + 14, 418], fill='#1d4ed8')
    draw.rectangle([924, gy + 2, 938, 368], fill='#dc2626')
    draw.text((878, 369), 'Short / Lens Stop', font=get_font(11, bold=True), fill='#dc2626')

    # Unobstructed stratum labels
    lbl_x = 248
    draw.text((lbl_x, gy + 10), 'FILL SURCHARGE & WEATHERED CLAY CRUST (Consolidation Driver)', font=get_font(11, bold=True), fill='#334155')
    draw.text((lbl_x, 290), 'SOFT MARINE CLAY HORIZON (Compressible · Downdrag / Negative Skin Friction Zone)', font=get_font(12, bold=True), fill='#1e293b')
    draw.text((lbl_x, 355), 'INTERMEDIATE STIFF CLAY / THIN SAND LENS (Premature Refusal Trap)', font=get_font(11, bold=True), fill='#92400e')
    draw.text((lbl_x, 398), 'DENSE SAND BEARING STRATUM (Target Tip Zone Verified by CPTu + Trial SLT)', font=get_font(12, bold=True), fill='#1e3a8a')

    # Superstructure zones
    draw.rounded_rectangle([66, 130, 396, gy - 4], radius=6, fill='#dbeafe', outline='#1d4ed8', width=2)
    draw.text((82, 142), 'SERVER HALL & UPS / BATTERY BLOCK', font=get_font(13, bold=True), fill='#1e3a8a')
    draw.text((82, 166), 'Heavy mat / pile-cap column loads on deep piles', font=get_font(12), fill='#1e40af')
    draw.text((82, 190), 'Limit: Strict rack/slab angular distortion tolerance', font=get_font(12, bold=True), fill='#0f172a')

    draw.rounded_rectangle([422, 164, 678, gy - 4], radius=6, fill='#fef3c7', outline='#d97706', width=2)
    draw.text((436, 174), 'UTILITY CORRIDOR / APRON', font=get_font(12, bold=True), fill='#92400e')
    draw.text((436, 196), 'Chilled-water headers & MV ducts', font=get_font(11), fill='#78350f')
    draw.text((436, 212), 'Differential shear risk at wall entry', font=get_font(11, bold=True), fill='#b45309')

    draw.rounded_rectangle([704, 130, W - 54, gy - 4], radius=6, fill='#fee2e2', outline='#dc2626', width=2)
    draw.text((720, 142), 'EXTERIOR CHILLER / GEN YARD', font=get_font(13, bold=True), fill='#991b1b')
    draw.text((720, 166), 'Mixed shorter piles or grade slab on compacted fill', font=get_font(12), fill='#7f1d1d')
    draw.text((720, 190), 'Risk: Fill surcharge triggers soft-clay settlement', font=get_font(12, bold=True), fill='#0f172a')

    cards = [
        ('1. Intermediate Lens Trap', '#d97706', 'Sparse boreholes miss undulating sand lenses; stopping piles early creates severe settlement mismatch.'),
        ('2. Fill-Induced Downdrag', '#dc2626', 'Site grading fill consolidates soft clay around pile shafts, reversing upper friction into downward drag.'),
        ('3. Utility Transition Shear', '#1d4ed8', 'Rigid pipes crossing from pile-supported halls into settling aprons need flexible joints or transition slabs.'),
    ]
    cw = (W - 60 - 40) // 3
    for i, (ct, cc, cd) in enumerate(cards):
        cx1 = 30 + i * (cw + 20)
        draw_card(draw, [cx1, 464, cx1 + cw, H - 28], '#ffffff', cc)
        draw.text((cx1 + 18, 482), ct, font=get_font(15, bold=True), fill=cc)
        draw_wrapped_text(draw, cd, (cx1 + 18, 514), cw - 36, get_font(13), '#1e293b', line_gap=4)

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
    bot_y = H - 104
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

    draw_card(draw, [margin, H - 86, W - margin, H - 24], '#ffffff', '#0f172a')
    draw_wrapped_text(draw, footer_note, (margin + 20, H - 70), W - 2 * margin - 40, get_font(13, bold=True), '#1e293b', line_gap=3)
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
    tmp = Image.new('RGB', (W, 100), '#f1f5f9')
    td = ImageDraw.Draw(tmp)
    y = 132
    measured = []
    for c_title, color, body_lines in cards:
        ty_end = draw_wrapped_text(td, c_title, (28, y + 14), W - 56, get_font(15, bold=True), color, line_gap=4)
        by = ty_end + 8
        for line in body_lines:
            by = draw_wrapped_text(td, line, (28, by), W - 56, get_font(14), '#1e293b', line_gap=4) + 6
        card_end = by + 10
        measured.append((y, card_end, c_title, color, body_lines))
        y = card_end + 14
    H = y + 8

    img = Image.new('RGB', (W, H), '#f1f5f9')
    draw = ImageDraw.Draw(img)
    draw_mobile_header(draw, W, title, subtitle)
    for y1, y2, c_title, color, body_lines in measured:
        draw_card(draw, [14, y1, W - 14, y2], '#ffffff', color)
        ty_end = draw_wrapped_text(draw, c_title, (28, y1 + 14), W - 56, get_font(15, bold=True), color, line_gap=4)
        by = ty_end + 8
        for line in body_lines:
            by = draw_wrapped_text(draw, line, (28, by), W - 56, get_font(14), '#1e293b', line_gap=4) + 6
    out = OUT_DIR / out_name
    img.save(out, 'WEBP', quality=88)
    print('Generated', out.name, img.size)
    return img.size


if __name__ == '__main__':
    # 1. Cover (1200x670)
    gen_grid_4_cards(
        'dc-soft-clay-ground-model-cover.webp', 1200, 670,
        'Soft-Clay Data Center Foundations: Ground Model & Proof-Load Gates',
        'Integrating SPT, CPTu, lab consolidation, and trial-pile sequencing for Thailand & global delta sites',
        [
            ('01 · CONTINUOUS GROUND MODEL', '#0f766e', [
                'Pair borehole SPT (ASTM D1586-18e01) with continuous CPTu profiling (ASTM D5778-20).',
                'Map clay crust, soft marine clay, intermediate sand lenses, and piezometric gradients.'
            ]),
            ('02 · CONSOLIDATION & DOWNDRAG', '#b45309', [
                'Verify compressibility via 1D consolidation tests (ASTM D2435/D2435M-25).',
                'Account for fill-surcharge downdrag and differential utility transitions.'
            ]),
            ('03 · TRIAL PILE & PROOF SEQUENCING', '#1d4ed8', [
                'Sequence pre-production SLT (ASTM D1143-26) / O-cell (D8169-26) before mass piling.',
                'Pair D4945-26 field data with separately specified CAPWAP/signal-matching analysis.'
            ]),
            ('04 · THAI PERMIT & QA HANDOVER', '#475569', [
                'Freeze verified soil & pile basis prior to Thai BMA/IEAT permit applications.',
                'Separate editorial methodology research from AN-THAI commercial service scope.'
            ])
        ]
    )

    # 2. Inline 1: Soft-Clay Differential Settlement Zones (desktop + mobile)
    gen_zones_cross_section('dc-soft-clay-differential-settlement-zones.webp', 1100, 680)
    gen_mobile_cards(
        'dc-soft-clay-differential-settlement-zones-mobile.webp',
        'Soft-Clay Differential Settlement Zones',
        'How mixed foundation stiffness & fill surcharge drive distortion',
        [
            ('1. SERVER HALL & UPS BLOCKS', '#1d4ed8', [
                'Heavy mat and pile-cap loads founded in dense sand; strict rack/busway angular distortion limits.'
            ]),
            ('2. UTILITY CORRIDOR & APRON', '#b45309', [
                'Chilled-water headers and HV duct banks crossing from pile-supported frames to settling yard slabs suffer shear.'
            ]),
            ('3. INTERMEDIATE SAND LENS TRAP', '#dc2626', [
                'Stopping shorter yard piles on thin intermediate lenses or failing to model fill-induced downdrag amplifies settlement.'
            ]),
            ('4. TARGET DESIGN MITIGATION', '#0f766e', [
                'Map bearing strata continuously with CPTu + SPT and verify neutral-plane depth before production piling.'
            ])
        ]
    )

    # 3. Inline 2: SPT vs CPTu Stratigraphic Resolution (desktop + mobile)
    gen_two_col_vs_schematic(
        'dc-spt-vs-cptu-stratigraphic-resolution.webp', 1100, 680,
        'Borehole SPT vs. Continuous CPTu in Soft-Clay Ground Models',
        'Why pairing discrete soil sampling with continuous piezocone profiling closes blind spots',
        (
            'BOREHOLE SPT & LAB CONSOLIDATION', '#0f766e',
            'ASTM D1586/D1586M-18e01 · ASTM D2435/D2435M-25',
            [
                ('Physical Soil Recovery', 'Split-barrel and undisturbed fine-grained samples confirm lithology, plasticity, and grain-size grading.'),
                ('1D Consolidation (ASTM D2435-25)', 'Provides preconsolidation pressure, Cc, and cv needed to estimate surcharge-driven clay settlement.'),
                ('Discrete Spacing & Energy Limit', 'Typical 1.5 m test intervals can miss thin sand lenses; uncalibrated hammer energy skews N-values (note D4633-16 withdrawn 2025).')
            ]
        ),
        (
            'CONTINUOUS CPTu PIEZOCONE PROFILING', '#1d4ed8',
            'ASTM D5778-20 · ISO 22476-1:2022',
            [
                ('Close-Interval Logging & Resolution', 'Logs qt, fs, and u2 pore pressure closely (e.g. ~10-20 mm setup); thin sand seams still smear (~0.1-0.2 m) and need interpretation.'),
                ('Pore-Pressure Dissipation', 'Pause dissipation tests quantify consolidation drainage behavior and non-hydrostatic aquifer gradients.'),
                ('No Direct Sample Recovery', 'Requires calibration against adjacent boreholes and lab consolidation tests for final classification.')
            ]
        ),
        'Engineering Rule: Neither SPT nor CPTu alone suffices for critical data center pads—co-locate SPT/lab holes with CPTu soundings to lock layer geometry and energy calibration.'
    )
    gen_mobile_cards(
        'dc-spt-vs-cptu-stratigraphic-resolution-mobile.webp',
        'Pairing SPT + Lab with CPTu Profiling',
        'Closing stratigraphic blind spots on soft-clay sites',
        [
            ('SPT & LAB CONSOLIDATION', '#0f766e', [
                'ASTM D1586-18e01 recovers physical samples; ASTM D2435-25 measures Cc, cv, and preconsolidation pressure.',
                'Limitation: 1.5 m discrete spacing misses thin seams; verify hammer energy (note D4633-16 withdrawn 2025; use ISO 22476-3 calibration).'
            ]),
            ('CONTINUOUS CPTu (ASTM D5778-20)', '#1d4ed8', [
                'Closely spaced qt, fs, and u2 logs (~10-20 mm setup) help spot sand seams; thin layers (~0.1-0.2 m) smear and need interpretation.',
                'Limitation: no physical soil sample recovered; correlate with adjacent boreholes.'
            ]),
            ('COMBINED GROUND MODEL GATE', '#b45309', [
                'Co-locate CPTu next to key SPT boreholes before finalizing pile cut-off schedules.'
            ])
        ]
    )

    # 4. Inline 3: Pre-Piling to Proof-Load Sequencing (desktop + mobile)
    seq_rows = [
        ('GATE 1 — GROUND MODEL FREEZE (SPT + CPTu + LAB CONSOLIDATION)', '#0f766e',
         'Reconcile borehole SPT (ASTM D1586-18e01), continuous CPTu (ASTM D5778-20), piezometer heads, and ASTM D2435-25 consolidation logs across all data hall and yard blocks.'),
        ('GATE 2 — PRE-PRODUCTION TRIAL PILE & SHAFT/TOE VERIFICATION', '#1d4ed8',
         'Test sacrificial trial piles via instrumented SLT (D1143-26) or specialist O-cell (D8169-26: measures upward shaft above jack and combined shaft+toe below; needs cell placement + strain gauges to split lower shaft/toe).'),
        ('GATE 3 — PERMIT CLEARANCE, PRODUCTION PILING & SIGNAL/INTEGRITY QA', '#b45309',
         'Obtain BMA/IEAT pre-construction permit clearance before production rig mobilization and piling; then acquire D4945-26 data for separately specified CAPWAP/signal-matching analysis plus contract CSL/PIT (D6760-16/D5882-16 withdrawn 2025).'),
        ('GATE 4 — POST-PILING WORKING PROOF SLT & AS-BUILT HANDOVER', '#475569',
         'Execute post-piling working-pile proof SLT (D1143-26) with paired load cells and shielded beams, compiling certified test records into as-built handover dossiers.')
    ]
    gen_stacked_rows(
        'dc-prepiling-to-proof-load-sequence.webp', 1100, 680,
        'Pre-Piling Ground Model to Proof-Load Sequencing Gate',
        'Four sequential hold points from ground model and pre-piling trial verification to post-piling handover',
        seq_rows
    )
    gen_mobile_cards(
        'dc-prepiling-to-proof-load-sequence-mobile.webp',
        'Pre-Piling to Proof-Load Sequencing',
        '4 gates from ground model to post-piling handover',
        [
            ('GATE 1: GROUND MODEL FREEZE', '#0f766e', [
                'Co-locate SPT (D1586-18e01), CPTu (D5778-20), piezometers, and lab consolidation (D2435-25).'
            ]),
            ('GATE 2: TRIAL PILE VERIFICATION', '#1d4ed8', [
                'Run instrumented SLT (D1143-26) or specialist O-cell (D8169-26: upward shaft above jack, combined shaft+toe below; needs cell placement + strain gauges to split lower shaft/toe).'
            ]),
            ('GATE 3: PERMIT CLEARANCE & PILING QA', '#b45309', [
                'Obtain BMA/IEAT pre-construction permit clearance before production rig mobilization & piling; acquire D4945-26 data for separately specified CAPWAP/signal-matching analysis plus contract CSL/PIT (D6760-16/D5882-16 withdrawn 2025).'
            ]),
            ('GATE 4: WORKING PROOF SLT & HANDOVER', '#475569', [
                'Run post-piling working proof SLT (D1143-26) with paired load cells and compile as-built dossiers for final handover.'
            ])
        ]
    )

    # 5. Inline 4: Buyer & Engineer Handover Matrix (desktop + mobile)
    gen_grid_4_cards(
        'dc-ground-model-permit-handover-checklist.webp', 1100, 680,
        'Pre-Piling Buyer & Engineer Submittal Matrix',
        'Required ground-model, proof-load, and permit documents to lock before foundation mobilization',
        [
            ('1. SUBSURFACE & LAB PACKAGE', '#0f766e', [
                'Borehole SPT logs with hammer-energy calibration notes (ISO 22476-3).',
                'Continuous CPTu traces (qt, fs, u2) + ASTM D2435-25 consolidation curves.'
            ]),
            ('2. TRIAL & PROOF TEST MATRIX', '#1d4ed8', [
                'Trial pile test plan separating shaft friction from dense-sand end bearing.',
                'Working proof SLT criteria + separately specified CAPWAP rules (D4945-26 data).'
            ]),
            ('3. DOWNDRAG & UTILITY INTERFACE', '#b45309', [
                'Grading fill thickness, neutral-plane check, and negative skin friction allowance.',
                'Flexible couplings or transition slabs at hall-to-chiller-yard MEP entries.'
            ]),
            ('4. THAILAND PERMIT & SCOPE CLARITY', '#475569', [
                'Overseas AISC/ACI, Eurocode 7, or GB basis mapped for BMA/IEAT permits (COE 3201/68).',
                'Clear separation of editorial research vs. AN-THAI verified commercial scope.'
            ])
        ]
    )
    gen_mobile_cards(
        'dc-ground-model-permit-handover-checklist-mobile.webp',
        'Pre-Piling Buyer & Engineer Checklist',
        'Documents to freeze before mass foundation mobilization',
        [
            ('1. SUBSURFACE & LAB PACKAGE', '#0f766e', [
                'SPT logs with energy notes + continuous CPTu traces + D2435-25 consolidation curves.'
            ]),
            ('2. TRIAL & PROOF TEST MATRIX', '#1d4ed8', [
                'Pre-production trial SLT/O-cell plan + site-calibrated CAPWAP (D4945-26 field data) + proof SLT.'
            ]),
            ('3. DOWNDRAG & UTILITY INTERFACE', '#b45309', [
                'Fill-surcharge neutral-plane allowance + flexible couplings / transition slabs at utility entries.'
            ]),
            ('4. THAILAND PERMIT & SCOPE', '#475569', [
                'Map AISC/ACI, Eurocode 7, or GB basis for BMA/IEAT permits (COE 3201/68); confirm licensed EOR sign-off.'
            ])
        ]
    )
