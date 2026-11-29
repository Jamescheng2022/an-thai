"""Generate crisp, lightweight WebP engineering diagrams for High-Strain Dynamic Pile Testing (PDA & CAPWAP)."""
import os
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = Path("assets/images/insights")
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

# Fonts
FONT_REG_PATH = "C:/Windows/Fonts/msyh.ttc"
FONT_BOLD_PATH = "C:/Windows/Fonts/msyhbd.ttc"
FONT_SEGOE_PATH = "C:/Windows/Fonts/segoeui.ttf"
FONT_SEGOE_BOLD_PATH = "C:/Windows/Fonts/segoeuib.ttf"

def get_font(size, bold=False):
    try:
        path = FONT_BOLD_PATH if bold else FONT_REG_PATH
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
        return ImageFont.truetype(FONT_SEGOE_BOLD_PATH if bold else FONT_SEGOE_PATH, size)
    except Exception:
        return ImageFont.load_default()

def draw_header(draw, width, title, subtitle, tag="AN-THAI HIGH-STRAIN DYNAMIC TESTING"):
    draw.rectangle([0, 0, width, 95], fill="#0f172a")
    draw.rectangle([0, 93, width, 96], fill="#0284c7")
    
    f_tag = get_font(12, bold=True)
    draw.rounded_rectangle([30, 16, 310, 38], radius=4, fill="#0369a1")
    draw.text((38, 19), tag, font=f_tag, fill="#ffffff")
    
    f_title = get_font(20, bold=True)
    f_sub = get_font(13, bold=False)
    draw.text((30, 44), title, font=f_title, fill="#f8fafc")
    draw.text((330, 20), subtitle, font=f_sub, fill="#94a3b8")

def draw_footer(draw, width, height, note="Standards: ASTM D4945-20 | ISO 22477-4:2018 | EN 1997-1 | ACI 543R | ISO/IEC 17025"):
    draw.rectangle([0, height - 38, width, height], fill="#0f172a")
    draw.rectangle([0, height - 39, width, height - 37], fill="#334155")
    f_foot = get_font(12, bold=False)
    f_brand = get_font(12, bold=True)
    draw.text((30, height - 26), "AN-THAI ENGINEERING (HIGH-STRAIN DYNAMIC TESTING & CAPWAP INTELLIGENCE)", font=f_brand, fill="#38bdf8")
    bbox = draw.textbbox((0, 0), note, font=f_foot)
    draw.text((width - bbox[2] - 30, height - 26), note, font=f_foot, fill="#94a3b8")

def make_card(draw, box, fill="#1e293b", outline="#334155", radius=8, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def draw_wrapped_text(draw, text, pos, max_width, font, fill, line_spacing=3):
    words = text.split(" ")
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    
    x, y = pos
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), line, font=font)
        y += (bbox[3] - bbox[0]) + line_spacing

# -------------------------------------------------------------
# 1. COVER: pda-capwap-soil-damping-separation-cover.webp (1200x720)
# -------------------------------------------------------------
def generate_cover():
    w, h = 1200, 720
    im = Image.new("RGB", (w, h), "#090d16")
    draw = ImageDraw.Draw(im)
    
    draw_header(draw, w, "HIGH-STRAIN DYNAMIC PILE TESTING (PDA & CAPWAP)",
                "Dynamic Soil Damping vs Static Capacity, Jc Tuning Pitfalls & Tensile Stress Mitigation",
                tag="ASTM D4945 / ISO 22477-4 COMPREHENSIVE GUIDE")
    
    # Left Column: Pile Instrumentation Diagram (x: 30 to 450)
    make_card(draw, [30, 110, 450, 665], fill="#131c2e", outline="#0284c7")
    draw.text((45, 125), "HIGH-STRAIN PDA INSTRUMENTATION", font=get_font(13, bold=True), fill="#38bdf8")
    draw.text((45, 147), "Drop Hammer Impact & 1D Wave Reflection Array", font=get_font(11), fill="#94a3b8")
    
    # Hammer Drop Weight
    draw.rectangle([190, 175, 290, 215], fill="#475569", outline="#94a3b8", width=2)
    draw.text((205, 188), "RAM WEIGHT (12t)", font=get_font(9, bold=True), fill="#f8fafc")
    draw.line([(240, 215), (240, 230)], fill="#f59e0b", width=3) # Drop arrow
    draw.polygon([(235, 227), (245, 227), (240, 237)], fill="#f59e0b")
    
    # Hammer Cushion & Helmet
    draw.rectangle([180, 238, 300, 252], fill="#b45309", outline="#d97706")
    draw.text((195, 240), "CUSHION (Plywood / Micarta)", font=get_font(8, bold=True), fill="#ffffff")
    draw.rectangle([175, 253, 305, 268], fill="#334155", outline="#64748b")
    draw.text((215, 255), "STEEL HELMET", font=get_font(8, bold=True), fill="#94a3b8")
    
    # Pile Shaft
    draw.rectangle([195, 275, 285, 615], fill="#1e293b", outline="#38bdf8", width=2)
    draw.text((210, 340), "PRECAST /\nBORED PILE\n(D=1000mm)", font=get_font(9, bold=True), fill="#94a3b8")
    
    # Sensor Level (>= 1.5D below pile top)
    draw.line([(150, 310), (330, 310)], fill="#ef4444", width=1)
    draw.text((60, 302), ">= 1.5D offset", font=get_font(9), fill="#ef4444")
    # Transducer A & B (Strain Transducers)
    draw.rectangle([185, 303, 195, 317], fill="#10b981", outline="#ffffff")
    draw.rectangle([285, 303, 295, 317], fill="#10b981", outline="#ffffff")
    draw.text((80, 320), "2x Strain Gauges (F)", font=get_font(9, bold=True), fill="#10b981")
    # Accelerometers A & B
    draw.rectangle([185, 322, 195, 332], fill="#38bdf8", outline="#ffffff")
    draw.rectangle([285, 322, 295, 332], fill="#38bdf8", outline="#ffffff")
    draw.text((80, 335), "2x Piezo Accels (v)", font=get_font(9, bold=True), fill="#38bdf8")
    
    # Wave propagation downward
    draw.line([(240, 390), (240, 460)], fill="#38bdf8", width=3)
    draw.polygon([(235, 455), (245, 455), (240, 468)], fill="#38bdf8")
    draw.text((250, 420), "Downward Wave\nF_down, c = 4000m/s", font=get_font(9), fill="#38bdf8")
    
    # Upward toe reflection
    draw.line([(230, 560), (230, 490)], fill="#f87171", width=3)
    draw.polygon([(225, 495), (235, 495), (230, 482)], fill="#f87171")
    draw.text((105, 520), "Toe Reflection\n2L/c = 14.5ms", font=get_font(9), fill="#f87171")
    
    # Soil Skin friction arrows
    for y_pos in [380, 440, 500, 560]:
        draw.line([(180, y_pos), (193, y_pos)], fill="#f59e0b", width=2)
        draw.polygon([(190, y_pos-3), (190, y_pos+3), (195, y_pos)], fill="#f59e0b")
        draw.line([(300, y_pos), (287, y_pos)], fill="#f59e0b", width=2)
        draw.polygon([(290, y_pos-3), (290, y_pos+3), (285, y_pos)], fill="#f59e0b")
    draw.text((305, 470), "Dynamic Skin\nResistance Rs", font=get_font(9), fill="#f59e0b")
    
    # Pile Toe
    draw.rectangle([180, 615, 300, 645], fill="#0f172a", outline="#64748b")
    draw.text((205, 625), "BEARING STRATUM", font=get_font(8, bold=True), fill="#cbd5e1")
    
    # Right Side: 3 Key Forensic Cards (x: 470 to 1170)
    
    # Card 1: Case Damping Jc Tuning Hazard (y: 110 to 280)
    make_card(draw, [470, 110, 1170, 285], fill="#1e293b", outline="#334155")
    draw.text((490, 125), "TRAP 1: THE CASE DAMPING (Jc) TUNING CONTROVERSY & CAPACITY DRIFT", font=get_font(12, bold=True), fill="#f87171")
    draw_wrapped_text(draw,
        "The real-time Case Method computes static capacity as R_static = R_total - Jc · [Z·v_toe + (F_toe - R_total)]. Because Jc represents a lumped empirical soil damping coefficient rather than a fundamental property, on-site testing operators frequently adjust Jc (e.g. from 0.30 to 0.65) to force the PDA readout to match uncalibrated expectations. A 0.2 shift in Jc alters computed static capacity by 25% to 45%, creating severe contractual and forensic liability. ISO 22477-4 and ASTM D4945 strictly mandate that Case capacities must be verified by rigorous CAPWAP signal matching or static load tests.",
        (490, 155), 650, get_font(11), "#cbd5e1", line_spacing=3)
    
    # Mini graphic inside Card 1
    draw.rectangle([490, 240, 1150, 275], fill="#0f172a", outline="#475569")
    draw.text((505, 248), "Jc = 0.20 -> R_static = 8,400 kN (Overestimated)", font=get_font(9, bold=True), fill="#ef4444")
    draw.text((750, 248), "Jc = 0.45 -> R_static = 6,100 kN (CAPWAP Calibrated)", font=get_font(9, bold=True), fill="#10b981")
    draw.text((1010, 248), "Error: +37.7%", font=get_font(9, bold=True), fill="#f59e0b")
    
    # Card 2: CAPWAP Non-Uniqueness (y: 295 to 470)
    make_card(draw, [470, 295, 1170, 470], fill="#1e293b", outline="#334155")
    draw.text((490, 310), "TRAP 2: CAPWAP SIGNAL-MATCHING NON-UNIQUENESS & OVER-PARAMETERIZATION", font=get_font(12, bold=True), fill="#38bdf8")
    draw_wrapped_text(draw,
        "CAPWAP deconvolution solves the inverse 1D wave problem by iteratively adjusting skin friction, toe resistance, Smith damping (J_s), and soil quakes (Q). However, because over 40 soil parameters are adjusted against a single measured signal, mathematically non-unique solutions exist that achieve an acceptable Match Quality (MQ < 2.5). Excessive toe radiation damping can artificially suppress mobilized end-bearing, while inaccurate quake values mask premature skin slip. High-caliber forensic analysis requires independent multi-signal consistency across consecutive hammer blows.",
        (490, 340), 650, get_font(11), "#cbd5e1", line_spacing=3)
    
    # Mini graphic inside Card 2
    draw.rectangle([490, 425, 1150, 460], fill="#0f172a", outline="#475569")
    draw.text((505, 433), "Match Quality (MQ) < 2.5 required", font=get_font(9, bold=True), fill="#38bdf8")
    draw.text((750, 433), "Blow 1: MQ=1.8 (R_s=4200, R_t=1900)  |  Blow 2: MQ=1.7 (R_s=4150, R_t=1950)", font=get_font(9), fill="#94a3b8")
    
    # Card 3: Tension Stress & Restrike Setup (y: 480 to 665)
    make_card(draw, [470, 480, 1170, 665], fill="#1e293b", outline="#334155")
    draw.text((490, 495), "TRAP 3: DYNAMIC TENSILE STRESS CRACKING & TIME-DEPENDENT SETUP / RELAXATION", font=get_font(12, bold=True), fill="#f59e0b")
    draw_wrapped_text(draw,
        "When driving through soft superficial soils with high hammer impact energy, the downward compressive wave reflects from soft skin resistance as a severe upward tensile wave (F_tens ~= 0.5·(F_down - Z·v)). If dynamic tensile stress exceeds concrete tensile strength plus prestress, transverse cracking occurs. Furthermore, End-of-Drive (EOD) capacity dramatically underestimates long-term capacity in marine clays due to excess pore pressure remolding (setup factor 1.8 to 3.2). Testing must incorporate Beginning-of-Restrike (BOR) after 7 to 28 days.",
        (490, 525), 650, get_font(11), "#cbd5e1", line_spacing=3)
    
    # Mini graphic inside Card 3
    draw.rectangle([490, 615, 1150, 650], fill="#0f172a", outline="#475569")
    draw.text((505, 625), "Max Tension: sigma_t <= sigma_pe + 0.25*sqrt(f'c)", font=get_font(9, bold=True), fill="#f59e0b")
    draw.text((800, 625), "Setup Ratio: R_static(BOR 14d) / R_static(EOD) = 2.45 (Rayong EEC)", font=get_font(9), fill="#10b981")
    
    draw_footer(draw, w, h)
    im.save(ASSETS_DIR / "pda-capwap-soil-damping-separation-cover.webp", "WEBP", quality=90)
    print("Cover generated successfully.")

# -------------------------------------------------------------
# 2. FIGURE 1: pda-wave-mechanics-case-method-formulation.webp (1100x680)
# -------------------------------------------------------------
def generate_figure_1():
    w, h = 1100, 680
    im = Image.new("RGB", (w, h), "#090d16")
    draw = ImageDraw.Draw(im)
    
    draw_header(draw, w, "WAVE MECHANICS & THE CASE METHOD RESISTANCE FORMULATION",
                "Mathematical Principles of 1D Wave Action, Force-Velocity Proportionality, and Jc Partitioning",
                tag="ASTM D4945 / CASE METHOD THEORY")
    
    # Formula bar across top (y: 105 to 165)
    make_card(draw, [30, 105, 1070, 165], fill="#131c2e", outline="#0284c7")
    draw.text((45, 115), "Total Dynamic Resistance: RTL = 1/2 · [F(t1) + F(t1+2L/c)] + Z/2 · [v(t1) - v(t1+2L/c)]   |   Impedance: Z = E·A/c = rho·c·A",
              font=get_font(11, bold=True), fill="#38bdf8")
    draw.text((45, 138), "Dynamic Damping Force: Rd = Jc · [Z·v_toe + (F_toe - RTL)]   |   Static Capacity: R_static = RTL - Rd   |   Proportionality: F(t) = Z·v(t)",
              font=get_font(11, bold=False), fill="#cbd5e1")
    
    # Left: Waveform Graph Area (x: 30 to 540)
    make_card(draw, [30, 175, 540, 620], fill="#1e293b", outline="#334155")
    draw.text((45, 190), "MEASURED WAVEFORMS: FORCE F(t) & IMPEDANCE VELOCITY Z·v(t)", font=get_font(11, bold=True), fill="#38bdf8")
    draw.text((45, 210), "Proportionality check, skin friction divergence, and toe response", font=get_font(10), fill="#94a3b8")
    
    # Graph Box
    draw.rectangle([45, 235, 525, 475], fill="#0a0f1d", outline="#475569")
    draw.line([(85, 250), (85, 450)], fill="#64748b", width=2) # Y axis
    draw.line([(85, 420), (510, 420)], fill="#64748b", width=2) # X axis
    draw.text((48, 245), "Force (kN)\nZ·v (kN)", font=get_font(9, bold=True), fill="#94a3b8")
    draw.text((420, 425), "Time t (ms)", font=get_font(9), fill="#94a3b8")
    
    # Time marks
    draw.text((80, 425), "t1 (Impact)", font=get_font(8), fill="#64748b")
    draw.line([(280, 245), (280, 420)], fill="#334155", width=1)
    draw.text((255, 425), "t1 + 2L/c (Toe)", font=get_font(8, bold=True), fill="#ef4444")
    
    # Wave curves: Force (Cyan) vs Z*v (Red/Magenta)
    # 1. Force curve F(t)
    pts_f = [(85, 420), (105, 300), (125, 260), (150, 280), (180, 310), (220, 330), (260, 320), (280, 290), (310, 350), (360, 410), (450, 420)]
    for i in range(len(pts_f)-1):
        draw.line([pts_f[i], pts_f[i+1]], fill="#38bdf8", width=3)
    draw.text((130, 245), "F(t) Force", font=get_font(10, bold=True), fill="#38bdf8")
    
    # 2. Z*v curve
    # Proportional during initial rise (105 to 125)
    pts_v = [(85, 420), (105, 300), (125, 265), (150, 320), (180, 370), (220, 385), (260, 380), (280, 340), (310, 380), (360, 415), (450, 420)]
    for i in range(len(pts_v)-1):
        draw.line([pts_v[i], pts_v[i+1]], fill="#f43f5e", width=2)
    draw.text((185, 385), "Z·v(t) Velocity", font=get_font(10, bold=True), fill="#f43f5e")
    
    # Skin friction indication: Area between F and Zv before 2L/c
    draw.text((180, 340), "Delta(F - Zv) =\n2 * Skin Resistance Rs", font=get_font(9, bold=True), fill="#f59e0b")
    
    # Toe return indication at 2L/c
    draw.line([(280, 290), (280, 340)], fill="#10b981", width=2)
    draw.text((290, 305), "Toe Resistance\nReturn (2L/c)", font=get_font(9, bold=True), fill="#10b981")
    
    # Explanatory lower panel on left
    make_card(draw, [45, 485, 525, 605], fill="#0f172a", outline="#334155")
    draw.text((55, 495), "Wave Diagnostics Rules (ASTM D4945 §6):", font=get_font(10, bold=True), fill="#f8fafc")
    draw_wrapped_text(draw,
        "1. Proportionality: F(t) must strictly match Z·v(t) on initial rise. Discrepancy indicates sensor calibration error or bending.\n2. Non-Uniformity: If strain readings on opposite sides diverge >15%, hammer impact is eccentric, requiring helmet realignment.\n3. Zero-Shift: Accelerometer drift from high shock (>2000g) corrupts displacement integration; must apply high-pass baseline correction.",
        (55, 515), 460, get_font(9), "#cbd5e1", line_spacing=2)
    
    # Right: Case Damping Jc Sensitivity Analysis (x: 560 to 1070)
    make_card(draw, [560, 175, 1070, 620], fill="#1e293b", outline="#334155")
    draw.text((575, 190), "CASE DAMPING FACTOR (Jc) SENSITIVITY & STATIC DRIFT", font=get_font(11, bold=True), fill="#ef4444")
    draw.text((575, 210), "Why arbitrary Jc tuning invalidates compliance verification", font=get_font(10), fill="#94a3b8")
    
    # Sensitivity Chart Box
    draw.rectangle([575, 235, 1055, 435], fill="#0a0f1d", outline="#475569")
    draw.line([(620, 250), (620, 410)], fill="#64748b", width=2) # Y
    draw.line([(620, 410), (1030, 410)], fill="#64748b", width=2) # X
    draw.text((580, 245), "Static\nCapacity\n(kN)", font=get_font(9, bold=True), fill="#94a3b8")
    draw.text((920, 415), "Case Damping Jc", font=get_font(9), fill="#94a3b8")
    
    # X ticks (Jc = 0.1 to 0.8)
    draw.text((615, 415), "0.1", font=get_font(8), fill="#64748b")
    draw.text((715, 415), "0.3", font=get_font(8), fill="#64748b")
    draw.text((815, 415), "0.5", font=get_font(8), fill="#64748b")
    draw.text((915, 415), "0.7", font=get_font(8), fill="#64748b")
    
    # Downward sloping capacity curve: R_static = R_total - Jc * dynamic_component
    pts_jc = []
    for jc_val in range(10, 80, 5):
        jc_f = jc_val / 100.0
        x_pix = 620 + int((jc_f - 0.1) / 0.7 * 380)
        # Capacity drops linearly or slightly nonlinearly
        cap_val = 9000 - jc_f * 6500
        y_pix = 410 - int((cap_val - 3000) / 6000 * 150)
        pts_jc.append((x_pix, y_pix))
    for i in range(len(pts_jc)-1):
        draw.line([pts_jc[i], pts_jc[i+1]], fill="#f59e0b", width=3)
    
    # Highlight safe zone vs danger zone
    draw.rectangle([680, 255, 780, 395], fill="#0284c7", outline="#38bdf8", width=1) # Calibrated zone
    draw.text((690, 260), "Calibrated Jc\n(0.35 - 0.45)\nCAPWAP / SLT", font=get_font(8, bold=True), fill="#ffffff")
    
    draw.text((630, 275), "Jc=0.15: 8,020 kN\n(Unsafe Overprediction)", font=get_font(8, bold=True), fill="#ef4444")
    draw.text((910, 350), "Jc=0.70: 4,450 kN\n(Excessive Underprediction)", font=get_font(8, bold=True), fill="#94a3b8")
    
    # Soil Type Reference Table
    make_card(draw, [575, 445, 1055, 605], fill="#0f172a", outline="#334155")
    draw.text((585, 455), "Recommended Jc Range by Geotechnical Formation (ASTM D4945 / Rausche):", font=get_font(9, bold=True), fill="#38bdf8")
    
    # Table Rows
    draw.text((585, 475), "• Clean Sand / Gravel:           Jc = 0.05 - 0.15  (Low soil dynamic resistance)", font=get_font(9), fill="#cbd5e1")
    draw.text((585, 495), "• Silty Sand / Non-Plastic Silt: Jc = 0.15 - 0.25  (Moderate inertial damping)", font=get_font(9), fill="#cbd5e1")
    draw.text((585, 515), "• Stiff Silty Clay / Glacial:    Jc = 0.25 - 0.40  (Significant viscous skin damping)", font=get_font(9), fill="#cbd5e1")
    draw.text((585, 535), "• Soft Marine Clay / Deltaic:    Jc = 0.40 - 0.70  (Extreme radiation & shear damping)", font=get_font(9), fill="#f59e0b")
    draw.text((585, 560), "FORENSIC MANDATE: Case Method RMX/RSP output is a field-screening indicator only.\nNever accept contractual pile capacity without full CAPWAP numerical deconvolution.", font=get_font(9, bold=True), fill="#f87171")
    
    draw_footer(draw, w, h)
    im.save(ASSETS_DIR / "pda-wave-mechanics-case-method-formulation.webp", "WEBP", quality=90)
    print("Figure 1 generated successfully.")

# -------------------------------------------------------------
# 3. FIGURE 2: pda-capwap-signal-matching-soil-model.webp (1100x680)
# -------------------------------------------------------------
def generate_figure_2():
    w, h = 1100, 680
    im = Image.new("RGB", (w, h), "#090d16")
    draw = ImageDraw.Draw(im)
    
    draw_header(draw, w, "CAPWAP SIGNAL MATCHING & NUMERICAL SOIL MODELING",
                "Iterative Wave Equation Inversion: Measured vs Computed Forces, Smith Damping, and Quake Deconvolution",
                tag="ASTM D4945 / ISO 22477-4 NUMERICAL INVERSION")
    
    # Left: Discretized Pile & Soil Model (x: 30 to 450)
    make_card(draw, [30, 105, 450, 620], fill="#1e293b", outline="#334155")
    draw.text((45, 120), "1D DISCRETIZED PILE-SOIL WAVE MODEL", font=get_font(12, bold=True), fill="#38bdf8")
    draw.text((45, 142), "Lumped Masses, Elasto-Plastic Springs & Smith Dashpots", font=get_font(10), fill="#94a3b8")
    
    # Pile segment diagram
    for i, y_seg in enumerate([180, 250, 320, 390, 460]):
        # Mass element
        draw.rectangle([130, y_seg, 230, y_seg + 40], fill="#0f172a", outline="#38bdf8", width=2)
        draw.text((155, y_seg + 12), f"Mass m_{i+1}", font=get_font(10, bold=True), fill="#ffffff")
        
        # Spring between segments (if not last)
        if i < 4:
            draw.line([(180, y_seg + 40), (180, y_seg + 70)], fill="#64748b", width=2)
            draw.text((185, y_seg + 48), f"k_{i+1}", font=get_font(8), fill="#94a3b8")
            
        # Soil element attached to side
        # Spring (Static resistance R_u)
        draw.line([(230, y_seg + 15), (280, y_seg + 15)], fill="#f59e0b", width=2)
        draw.text((245, y_seg + 2), f"R_s{i+1}, Q", font=get_font(8), fill="#f59e0b")
        # Dashpot (Smith viscous damping J_s)
        draw.line([(230, y_seg + 30), (280, y_seg + 30)], fill="#ef4444", width=2)
        draw.text((245, y_seg + 32), f"J_s{i+1}", font=get_font(8), fill="#ef4444")
        # Soil fixed ground symbol
        draw.line([(280, y_seg + 5), (280, y_seg + 40)], fill="#64748b", width=2)
        for g_offset in range(5, 40, 7):
            draw.line([(280, y_seg + g_offset), (290, y_seg + g_offset - 4)], fill="#64748b", width=1)
            
    # Toe Model at bottom
    draw.rectangle([110, 520, 250, 550], fill="#0284c7", outline="#ffffff")
    draw.text((125, 528), "TOE RESISTANCE R_toe", font=get_font(9, bold=True), fill="#ffffff")
    draw.line([(180, 550), (180, 580)], fill="#f59e0b", width=3) # Toe spring
    draw.text((190, 558), "Toe Quake Q_toe\nSmith Damping J_toe", font=get_font(8), fill="#f59e0b")
    draw.rectangle([110, 580, 250, 595], fill="#0a0f1d", outline="#475569")
    draw.text((135, 582), "RIGID BASEMENT", font=get_font(8, bold=True), fill="#94a3b8")
    
    # Right: Signal Matching Convergence & Resistance Distribution (x: 470 to 1070)
    make_card(draw, [470, 105, 1070, 620], fill="#1e293b", outline="#334155")
    draw.text((485, 120), "CAPWAP MATCH CONVERGENCE & RESISTANCE DECONVOLUTION", font=get_font(12, bold=True), fill="#10b981")
    draw.text((485, 142), "Iterative matching of measured force F_m(t) against computed response F_c(t)", font=get_font(10), fill="#94a3b8")
    
    # Graph 1: Match Quality Curve (y: 175 to 375)
    draw.rectangle([485, 175, 1055, 375], fill="#0a0f1d", outline="#475569")
    draw.line([(525, 190), (525, 355)], fill="#64748b", width=2) # Y
    draw.line([(525, 355), (1030, 355)], fill="#64748b", width=2) # X
    draw.text((490, 185), "Force\n(kN)", font=get_font(9, bold=True), fill="#94a3b8")
    draw.text((950, 360), "Time t (ms)", font=get_font(9), fill="#94a3b8")
    
    # Measured Force curve (White dashed)
    pts_meas = [(525, 355), (550, 220), (580, 200), (620, 230), (680, 260), (740, 270), (800, 250), (840, 230), (890, 300), (950, 345), (1020, 355)]
    for i in range(len(pts_meas)-1):
        draw.line([pts_meas[i], pts_meas[i+1]], fill="#f8fafc", width=2)
    draw.text((590, 190), "-- Measured Force Fm(t)", font=get_font(9, bold=True), fill="#ffffff")
    
    # Computed Force curve (Cyan solid) - Very close match (MQ = 1.62)
    pts_comp = [(525, 355), (550, 222), (580, 204), (620, 233), (680, 258), (740, 267), (800, 252), (840, 234), (890, 298), (950, 346), (1020, 355)]
    for i in range(len(pts_comp)-1):
        draw.line([pts_comp[i], pts_comp[i+1]], fill="#0284c7", width=2)
    draw.text((750, 190), "— Computed Force Fc(t) (Match Quality MQ = 1.62)", font=get_font(9, bold=True), fill="#38bdf8")
    
    # Lower Section: Deconvoluted Resistance Breakdown (y: 390 to 605)
    make_card(draw, [485, 390, 1055, 605], fill="#0f172a", outline="#334155")
    draw.text((500, 402), "DECONVOLUTED ULTIMATE BEARING CAPACITY PROFILE (EEC RAYONG CASE):", font=get_font(10, bold=True), fill="#f59e0b")
    
    # Summary Table
    draw.text((500, 427), "• Total Mobilized Capacity (R_tot):   6,840 kN (Design Required: 6,000 kN -> PASS)", font=get_font(9, bold=True), fill="#10b981")
    draw.text((500, 447), "• Shaft Skin Friction (R_skin):         4,920 kN (71.9% of total resistance)", font=get_font(9), fill="#cbd5e1")
    draw.text((500, 467), "• Toe End Bearing (R_toe):              1,920 kN (28.1% mobilized in dense sand)", font=get_font(9), fill="#cbd5e1")
    draw.text((500, 487), "• Smith Soil Damping:                   Shaft J_s = 0.22 s/m  |  Toe J_t = 0.15 s/m", font=get_font(9), fill="#cbd5e1")
    draw.text((500, 507), "• Soil Quakes:                          Shaft Q_s = 2.5 mm    |  Toe Q_t = 8.2 mm", font=get_font(9), fill="#cbd5e1")
    
    # Audit Checklist
    draw.rectangle([500, 532, 1040, 595], fill="#131c2e", outline="#0284c7")
    draw.text((510, 540), "ISO 22477-4 & ASTM D4945 QUALITY ACCEPTANCE AUDIT CHECKLIST:", font=get_font(9, bold=True), fill="#38bdf8")
    draw.text((510, 558), "1. Match Quality (MQ) MUST be <= 2.5. Reports with MQ > 3.0 must be rejected.", font=get_font(8), fill="#cbd5e1")
    draw.text((510, 572), "2. Toe set per blow must exceed 2.0mm to confirm full mobilization of end bearing.", font=get_font(8), fill="#cbd5e1")
    draw.text((510, 584), "3. Multi-blow consistency: R_tot variation across 3 consecutive blows must be < 10%.", font=get_font(8), fill="#10b981")
    
    draw_footer(draw, w, h)
    im.save(ASSETS_DIR / "pda-capwap-signal-matching-soil-model.webp", "WEBP", quality=90)
    print("Figure 2 generated successfully.")

# -------------------------------------------------------------
# 4. FIGURE 3: pda-eod-vs-bor-setup-relaxation-mechanisms.webp (1100x680)
# -------------------------------------------------------------
def generate_figure_3():
    w, h = 1100, 680
    im = Image.new("RGB", (w, h), "#090d16")
    draw = ImageDraw.Draw(im)
    
    draw_header(draw, w, "TIME-DEPENDENT BEARING PHENOMENA: SETUP VS RELAXATION",
                "Excess Pore Water Pressure Dissipation vs Dilatant Soil Relaxation across Restrike Timelines",
                tag="ASTM D4945 / RESTRIKE TIMING PROTOCOL")
    
    # Left: Geotechnical Physics Model (x: 30 to 520)
    make_card(draw, [30, 105, 520, 620], fill="#1e293b", outline="#334155")
    draw.text((45, 120), "SOIL SETUP MECHANICS IN MARINE CLAYS & SILTS", font=get_font(12, bold=True), fill="#38bdf8")
    draw.text((45, 142), "Pore pressure generation at EOD, dissipation, and thixotropic gain", font=get_font(10), fill="#94a3b8")
    
    # Pore pressure graph
    draw.rectangle([45, 175, 505, 385], fill="#0a0f1d", outline="#475569")
    draw.line([(85, 190), (85, 360)], fill="#64748b", width=2)
    draw.line([(85, 360), (480, 360)], fill="#64748b", width=2)
    draw.text((48, 185), "Pore\nPressure\n(kPa)", font=get_font(9, bold=True), fill="#94a3b8")
    draw.text((380, 365), "Time (Days, Log Scale)", font=get_font(9), fill="#94a3b8")
    
    # EOD spike
    draw.line([(85, 360), (105, 210)], fill="#ef4444", width=3)
    draw.text((95, 195), "EOD Shock: +Delta u", font=get_font(8, bold=True), fill="#ef4444")
    # Dissipation curve
    pts_u = []
    for x_day in range(105, 470, 15):
        frac = (x_day - 105) / 365.0
        y_u = 210 + int(140 * (1 - math.exp(-2.8 * frac)))
        pts_u.append((x_day, y_u))
    for i in range(len(pts_u)-1):
        draw.line([pts_u[i], pts_u[i+1]], fill="#ef4444", width=2)
    draw.text((250, 260), "Hydrostatic Equilibrium Return", font=get_font(8), fill="#94a3b8")
    
    # Effective stress gain
    pts_sigma = []
    for x_day in range(105, 470, 15):
        frac = (x_day - 105) / 365.0
        y_sig = 350 - int(130 * (1 - math.exp(-2.8 * frac)))
        pts_sigma.append((x_day, y_sig))
    for i in range(len(pts_sigma)-1):
        draw.line([pts_sigma[i], pts_sigma[i+1]], fill="#10b981", width=3)
    draw.text((260, 230), "Effective Stress sigma' = sigma - u (Capacity Gain)", font=get_font(9, bold=True), fill="#10b981")
    
    # Text summary left
    make_card(draw, [45, 400, 505, 605], fill="#0f172a", outline="#334155")
    draw.text((55, 412), "The Setup Factor (F_setup = R_BOR / R_EOD):", font=get_font(10, bold=True), fill="#f59e0b")
    draw_wrapped_text(draw,
        "During pile driving in saturated low-permeability soils, shear remolding and rapid volume displacement generate massive excess pore water pressure (+Delta u), reducing effective stress sigma' to near zero and wiping out skin friction. Over 7 to 28 days, Delta u dissipates, effective stress restores, and thixotropic soil regain occurs. Testing only at End-of-Drive (EOD) causes severe pile over-design or unjustified pile lengthening.",
        (55, 435), 440, get_font(9), "#cbd5e1", line_spacing=2)
    
    # Right: Setup vs Relaxation Matrix (x: 540 to 1070)
    make_card(draw, [540, 105, 1070, 620], fill="#1e293b", outline="#334155")
    draw.text((555, 120), "RELAXATION DANGER & RESTRIKE TIMING PROTOCOL", font=get_font(12, bold=True), fill="#f87171")
    draw.text((555, 142), "Contrasting behavior in dense sands, shales, and fine dilatant silts", font=get_font(10), fill="#94a3b8")
    
    # Two Comparative Panels
    # Panel 1: Setup in Cohesive Soils
    make_card(draw, [555, 175, 1055, 325], fill="#0f172a", outline="#10b981")
    draw.text((570, 187), "POSITIVE SETUP: SOFT CLAY & SILTY DELTAS (e.g. Bangkok / Gulf)", font=get_font(10, bold=True), fill="#10b981")
    draw.text((570, 207), "• Typical Setup Factor:    F_setup = 1.8 to 3.2 across 14-28 days", font=get_font(9), fill="#cbd5e1")
    draw.text((570, 227), "• EOD Measured Capacity:  3,200 kN (Apparent Failure)", font=get_font(9), fill="#ef4444")
    draw.text((570, 247), "• BOR 14d Restrike:        7,850 kN (Full Mobilization -> PASS)", font=get_font(9, bold=True), fill="#10b981")
    draw.text((570, 267), "• Action: Mandatory Restrike (BOR) before authorizing foundation redesign.", font=get_font(9), fill="#38bdf8")
    draw.text((570, 290), "Restrike Standard: ASTM D4945 §6.3 requires warmup blows (<10 blows) to capture cold set.", font=get_font(8), fill="#94a3b8")
    
    # Panel 2: Relaxation in Dilatant Soils
    make_card(draw, [555, 340, 1055, 490], fill="#0f172a", outline="#f87171")
    draw.text((570, 352), "RELAXATION HAZARD: DENSE SATURATED SILTS & WEATHERED SHALE", font=get_font(10, bold=True), fill="#f87171")
    draw.text((570, 372), "• Mechanism: Dilation during driving creates negative pore pressure (-Delta u)", font=get_font(9), fill="#cbd5e1")
    draw.text((570, 392), "• EOD False High Resistance: 8,500 kN (Blow Count: 120 blows/ft - False Security)", font=get_font(9), fill="#ef4444")
    draw.text((570, 412), "• BOR 7d Restrike Capacity:  5,200 kN (-38.8% Severe Relaxation Loss!)", font=get_font(9, bold=True), fill="#f87171")
    draw.text((570, 432), "• Catastrophic Danger: Unchecked EOD acceptance leads to progressive foundation settlement.", font=get_font(9), fill="#f59e0b")
    draw.text((570, 455), "Mandatory Protocol: Restrike after >= 7 days is non-negotiable in dilatant formations.", font=get_font(8, bold=True), fill="#ffffff")
    
    # Bottom Standard Timeline Box
    make_card(draw, [555, 505, 1055, 605], fill="#131c2e", outline="#0284c7")
    draw.text((570, 515), "MANDATORY RESTRIKE TIMING SCHEDULE (ISO 22477-4 / ASTM D4945):", font=get_font(9, bold=True), fill="#38bdf8")
    draw.text((570, 535), "1. Clean Coarse Sand / Gravel:   24 hours minimum wait time", font=get_font(8), fill="#cbd5e1")
    draw.text((570, 550), "2. Non-Plastic Silts / Fine Sand: 3 to 7 days minimum wait time (Check for Relaxation)", font=get_font(8), fill="#f59e0b")
    draw.text((570, 565), "3. Highly Plastic Clays (Bangkok):14 to 28 days minimum wait time (Capture Full Setup)", font=get_font(8), fill="#10b981")
    draw.text((570, 580), "Restrike Energy: Ram drop height must mobilize pile displacement of 2mm - 5mm per blow.", font=get_font(8), fill="#94a3b8")
    
    draw_footer(draw, w, h)
    im.save(ASSETS_DIR / "pda-eod-vs-bor-setup-relaxation-mechanisms.webp", "WEBP", quality=90)
    print("Figure 3 generated successfully.")

# -------------------------------------------------------------
# 5. FIGURE 4: pda-tensile-stress-cracking-cushion-mitigation.webp (1100x680)
# -------------------------------------------------------------
def generate_figure_4():
    w, h = 1100, 680
    im = Image.new("RGB", (w, h), "#090d16")
    draw = ImageDraw.Draw(im)
    
    draw_header(draw, w, "DYNAMIC TENSILE STRESS CRACKING & CUSHION MITIGATION",
                "Stress Wave Reflection in Soft Soils, Allowable Tension Limits, and Cushion Design Optimization",
                tag="ASTM D4945 / ACI 543R STRESS LIMITS")
    
    # Left: Wave Reflection Tensile Mechanics (x: 30 to 520)
    make_card(draw, [30, 105, 520, 620], fill="#1e293b", outline="#334155")
    draw.text((45, 120), "WAVE MECHANICS OF SHAFT TENSION CRACKING", font=get_font(12, bold=True), fill="#ef4444")
    draw.text((45, 142), "How downward compression reflects as destructive tension in soft layers", font=get_font(10), fill="#94a3b8")
    
    # Stress Profile along pile shaft
    draw.rectangle([45, 175, 505, 450], fill="#0a0f1d", outline="#475569")
    draw.line([(180, 190), (180, 435)], fill="#64748b", width=2) # Pile Centerline
    draw.line([(75, 190), (475, 190)], fill="#64748b", width=1) # Surface (x=0)
    draw.line([(75, 435), (475, 435)], fill="#64748b", width=1) # Toe (x=L)
    
    draw.text((80, 195), "Depth 0 (Top)", font=get_font(8), fill="#94a3b8")
    draw.text((80, 310), "Depth 0.4L - 0.6L\n(Peak Tension)", font=get_font(8, bold=True), fill="#ef4444")
    draw.text((80, 420), "Depth L (Toe)", font=get_font(8), fill="#94a3b8")
    
    # Tension Stress Envelope (Bowing to the right)
    pts_tens = [(180, 190), (220, 240), (320, 310), (330, 325), (270, 380), (180, 435)]
    for i in range(len(pts_tens)-1):
        draw.line([pts_tens[i], pts_tens[i+1]], fill="#ef4444", width=3)
    draw.text((340, 315), "Dynamic Tensile Stress\nsigma_tens = 12.8 MPa\n(EXCEEDS LIMIT!)", font=get_font(9, bold=True), fill="#ef4444")
    
    # Allowable limit line
    draw.line([(260, 200), (260, 430)], fill="#f59e0b", width=2)
    draw.text((265, 210), "Allowable Limit: sigma_allow = 8.5 MPa", font=get_font(8, bold=True), fill="#f59e0b")
    
    # Horizontal crack illustration
    draw.line([(160, 315), (200, 315)], fill="#ffffff", width=2)
    draw.line([(165, 325), (195, 325)], fill="#ffffff", width=2)
    draw.text((110, 328), "Transverse\nCracking", font=get_font(8, bold=True), fill="#ffffff")
    
    # Lower Explanatory Box
    make_card(draw, [45, 465, 505, 605], fill="#0f172a", outline="#334155")
    draw.text((55, 475), "Mathematical Tension Formulation (ASTM D4945 §7):", font=get_font(9, bold=True), fill="#38bdf8")
    draw_wrapped_text(draw,
        "Net tension force at depth x: F_tens(x) = 1/2 · [F_up(x) - Z·v_up(x)]. When driving with large impact energy through soft cohesive soils, low shaft resistance fails to dissipate the wave. The free or soft reflection converts compression into upward tensile stress that peaks at mid-depth, snapping prestressed spun piles or tearing precast segment splices.",
        (55, 498), 440, get_font(9), "#cbd5e1", line_spacing=2)
    
    # Right: Mitigation Protocol & Cushion Design (x: 540 to 1070)
    make_card(draw, [540, 105, 1070, 620], fill="#1e293b", outline="#334155")
    draw.text((555, 120), "ENGINEERING MITIGATION & HAMMER CUSHION CONTROL", font=get_font(12, bold=True), fill="#10b981")
    draw.text((555, 142), "Plywood cushion management, drop height throttling, and prestress verification", font=get_font(10), fill="#94a3b8")
    
    # 3 Strategic Action Cards
    # Action 1: Hammer Cushion Optimization
    make_card(draw, [555, 175, 1055, 305], fill="#0f172a", outline="#0284c7")
    draw.text((570, 187), "1. OPTIMIZE HAMMER CUSHION THICKNESS & MATERIAL", font=get_font(10, bold=True), fill="#38bdf8")
    draw_wrapped_text(draw,
        "A freshly installed 100mm to 150mm plywood cushion extends the impact contact time (rise time t_r > 2L/c). This broadens the compressive pulse, allowing upward and downward components to overlap constructively and cancel out tensile reflections. Replace burned, charred or compressed cushions when thickness reduces by >25% (stiff cushion generates fatal sharp spikes).",
        (570, 208), 470, get_font(9), "#cbd5e1", line_spacing=2)
    
    # Action 2: Drop Height Throttling
    make_card(draw, [555, 320, 1055, 450], fill="#0f172a", outline="#f59e0b")
    draw.text((570, 332), "2. THROTTLE RAM DROP HEIGHT IN SOFT SUPERFICIAL LAYERS", font=get_font(10, bold=True), fill="#f59e0b")
    draw_wrapped_text(draw,
        "During early driving in soft Bangkok clay or deltaic silt (N_spt < 4), throttle drop hammer height to 300mm - 500mm (or lower hydraulic hammer stroke). Do not increase to full operating stroke (1.2m - 1.8m) until pile reaches dense bearing strata where toe resistance suppresses upward tensile reflections.",
        (570, 353), 470, get_font(9), "#cbd5e1", line_spacing=2)
    
    # Action 3: Prestress & Permissible Stress Compliance
    make_card(draw, [555, 465, 1055, 605], fill="#0f172a", outline="#10b981")
    draw.text((570, 477), "3. CODE STRESS LIMITS (ASTM D4945 §7.2 / ACI 543R / AASHTO):", font=get_font(10, bold=True), fill="#10b981")
    draw.text((570, 498), "• Concrete Compression Limit: sigma_comp <= 0.85 · f'c - sigma_pe", font=get_font(9, bold=True), fill="#38bdf8")
    draw.text((570, 518), "• Prestressed Tension Limit:   sigma_tens <= sigma_pe + 0.25 · sqrt(f'c)", font=get_font(9, bold=True), fill="#10b981")
    draw.text((570, 538), "• Reinforced Concrete Tension: sigma_tens <= 0.70 · f_y (steel yielding limit)", font=get_font(9), fill="#cbd5e1")
    draw.text((570, 558), "• Real-Time Alarm: Configure PDA console audio-visual alarms at 90% of permissible stress to trigger immediate operator intervention.", font=get_font(8, bold=True), fill="#f87171")
    
    draw_footer(draw, w, h)
    im.save(ASSETS_DIR / "pda-tensile-stress-cracking-cushion-mitigation.webp", "WEBP", quality=90)
    print("Figure 4 generated successfully.")

if __name__ == "__main__":
    generate_cover()
    generate_figure_1()
    generate_figure_2()
    generate_figure_3()
    generate_figure_4()
    print("All 5 PDA/CAPWAP WebP engineering diagrams generated successfully.")
