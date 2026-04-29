from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

# Slide size: 16:9 widescreen
prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)

# Color palette (desert/dark theme)
BG_DARK       = RGBColor(0x1a, 0x10, 0x08)   # very dark brown-black
BG_MID        = RGBColor(0x2b, 0x1a, 0x0a)   # dark brown
GOLD          = RGBColor(0xD4, 0xA0, 0x17)   # warm gold
GOLD_LIGHT    = RGBColor(0xF0, 0xC0, 0x40)   # bright gold
WHITE         = RGBColor(0xFF, 0xFF, 0xFF)
CREAM         = RGBColor(0xF5, 0xE8, 0xC8)
TEAL_BOX      = RGBColor(0x1A, 0x5C, 0x5C)   # dark teal for highlight boxes
ORANGE_BOX    = RGBColor(0xC0, 0x60, 0x10)   # orange accent

W = prs.slide_width
H = prs.slide_height

def add_slide(layout_index=6):
    layout = prs.slide_layouts[layout_index]  # blank
    return prs.slides.add_slide(layout)

def bg(slide, color=BG_DARK):
    """Fill slide background with solid color."""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color

def textbox(slide, text, l, t, w, h,
            size=24, bold=False, color=WHITE, align=PP_ALIGN.LEFT,
            italic=False, wrap=True):
    txBox = slide.shapes.add_textbox(l, t, w, h)
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return txBox

def multiline_textbox(slide, lines, l, t, w, h,
                      size=20, bold=False, color=WHITE, align=PP_ALIGN.LEFT,
                      spacing=1.15):
    """lines: list of (text, size, bold, color, align) or plain strings"""
    txBox = slide.shapes.add_textbox(l, t, w, h)
    tf = txBox.text_frame
    tf.word_wrap = True
    first = True
    for item in lines:
        if isinstance(item, str):
            txt, sz, bd, col, al = item, size, bold, color, align
        else:
            txt, sz, bd, col, al = item
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        p.alignment = al
        p.space_before = Pt(4)
        run = p.add_run()
        run.text = txt
        run.font.size = Pt(sz)
        run.font.bold = bd
        run.font.color.rgb = col
    return txBox

def rect(slide, l, t, w, h, fill_color, alpha=None):
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        l, t, w, h
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    return shape

def highlight_box(slide, text, l, t, w, h, bg_color, text_color=WHITE, size=20, bold=True, align=PP_ALIGN.CENTER):
    r = rect(slide, l, t, w, h, bg_color)
    txBox = slide.shapes.add_textbox(l, t, w, h)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = text_color

L = Inches  # shorthand

# ─────────────────────────────────────────────
# SLIDE 1: 광야의 유혹 (Title)
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_DARK)

# top decorative line
rect(sl, L(0), L(0.3), W, Pt(2), GOLD)

textbox(sl, "광야의 유혹", L(0.8), L(1.8), L(11), L(2.2),
        size=72, bold=True, color=WHITE, align=PP_ALIGN.LEFT)

textbox(sl, "마가복음 1:12-13", L(0.8), L(3.8), L(11), L(0.8),
        size=26, bold=False, color=GOLD, align=PP_ALIGN.LEFT)

rect(sl, L(0), L(6.6), W, Pt(2), GOLD)
textbox(sl, "수요예배  |  마가복음 강해", L(0.8), L(6.7), L(11), L(0.6),
        size=18, color=CREAM, align=PP_ALIGN.LEFT)

# ─────────────────────────────────────────────
# SLIDE 2: 마가복음 1:12-13 (Scripture)
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_DARK)

highlight_box(sl, "마가복음 1:12-13", L(3.5), L(0.3), L(6.3), L(0.7),
              TEAL_BOX, size=22, bold=True, align=PP_ALIGN.CENTER)

quote = (
    '"성령이 곧 예수를 광야로 몰아내신지라\n'
    '광야에서 사십 일을 계시면서\n'
    '사탄에게 시험을 받으시며\n'
    '들짐승과 함께 계시니\n'
    '천사들이 수종들더라"'
)
textbox(sl, quote, L(1.0), L(1.5), L(11.3), L(5.0),
        size=28, bold=False, color=CREAM, align=PP_ALIGN.CENTER)

# ─────────────────────────────────────────────
# SLIDE 3: 예수님이 가장 먼저 가신 곳
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_MID)

textbox(sl, "예수님이 가장 먼저 가신 곳", L(0.5), L(0.3), L(12), L(0.8),
        size=34, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

rect(sl, L(0.5), L(1.0), L(12.3), Pt(2), GOLD)

bullets = [
    "• 병자를 고치는 현장도 아니었습니다.",
    "• 군중이 환호하는 성전도 아니었습니다.",
    '• 예수님은 가장 먼저 "광야"로 가셨습니다.',
]
multiline_textbox(sl, [(b, 22, False, CREAM, PP_ALIGN.LEFT) for b in bullets],
                  L(1.5), L(1.3), L(10), L(3.0))

highlight_box(sl, "성령께서 예수님을 광야로 인도하셨습니다.",
              L(1.0), L(6.3), L(11.3), L(0.75),
              TEAL_BOX, size=21, bold=True)

# ─────────────────────────────────────────────
# SLIDE 4: 광야는 버려진 곳이 아닙니다
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_DARK)

textbox(sl, "광야는 버려진 곳이 아닙니다", L(0.5), L(0.4), L(12.3), L(0.85),
        size=34, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

rect(sl, L(0.5), L(1.2), L(12.3), Pt(2), GOLD)

bullets = [
    "• 하나님이 우리를 훈련하시는 곳",
    "• 진짜 하나님의 사람으로 빚으시는 곳",
    "• 믿음의 정체성이 드러나는 자리",
]
multiline_textbox(sl, [(b, 24, False, CREAM, PP_ALIGN.LEFT) for b in bullets],
                  L(1.5), L(1.5), L(10), L(3.0))

highlight_box(sl, "광야는 성령의 훈련장입니다.",
              L(1.0), L(6.3), L(11.3), L(0.75),
              GOLD, WHITE, size=22, bold=True)

# ─────────────────────────────────────────────
# SLIDE 5: 시험은 버림받았다는 증거가 아닙니다
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_MID)

textbox(sl, "시험은 버림받았다는\n증거가 아닙니다", L(0.5), L(0.3), L(12.3), L(1.6),
        size=34, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

rect(sl, L(0.5), L(1.9), L(12.3), Pt(2), GOLD)

bullets = [
    "• 시험은 하나님이 외면하셨다는 뜻이 아닙니다.",
    "• 오히려 하나님의 사람으로 세워지고 있다는\n   증거일 수 있습니다.",
]
multiline_textbox(sl, [(b, 22, False, CREAM, PP_ALIGN.LEFT) for b in bullets],
                  L(1.5), L(2.1), L(10.3), L(3.0))

highlight_box(sl, "시험 속에서 누구를 바라보고 있는가?",
              L(1.0), L(6.3), L(11.3), L(0.75),
              GOLD, WHITE, size=22, bold=True)

# ─────────────────────────────────────────────
# SLIDE 6: 사탄은 언제 공격하는가?
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_DARK)

textbox(sl, "사탄은 언제 공격하는가?", L(0.5), L(0.4), L(12.3), L(0.85),
        size=36, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

rect(sl, L(0.5), L(1.2), L(12.3), Pt(2), GOLD)

bullets = [
    "• 은혜 받은 직후",
    "• 결심한 직후",
    "• 기도한 직후",
    "• 성령 충만한 직후",
]
multiline_textbox(sl, [(b, 24, False, CREAM, PP_ALIGN.LEFT) for b in bullets],
                  L(2.0), L(1.5), L(9), L(3.5))

highlight_box(sl, "하나님께 가까이 가는 사람을\n사탄은 두려워합니다.",
              L(1.0), L(5.8), L(11.3), L(1.3),
              GOLD, WHITE, size=22, bold=True)

# ─────────────────────────────────────────────
# SLIDE 7: 1. 정체성 전쟁
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_DARK)

textbox(sl, "1.  정체성 전쟁", L(0.5), L(0.3), L(12.3), L(0.8),
        size=38, bold=True, color=WHITE, align=PP_ALIGN.LEFT)

textbox(sl, '"네가 하나님의 아들이어든..."', L(0.5), L(1.0), L(12.3), L(0.7),
        size=24, bold=False, color=GOLD, align=PP_ALIGN.LEFT)

rect(sl, L(0.5), L(1.7), L(12.3), Pt(2), GOLD)

bullets = [
    "• 사탄은 결핍을 이용합니다.",
    "• 형편을 통해 하나님의 사랑을 의심하게 만듭니다.",
    "• 정체성을 흔들어 놓으려 합니다.",
]
multiline_textbox(sl, [(b, 22, False, CREAM, PP_ALIGN.LEFT) for b in bullets],
                  L(1.5), L(2.0), L(10.3), L(3.0))

# ─────────────────────────────────────────────
# SLIDE 8: 누가복음 4:3 (Scripture)
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_DARK)

highlight_box(sl, "누가복음 4:3", L(4.0), L(0.35), L(5.3), L(0.65),
              TEAL_BOX, size=22, bold=True)

quote = (
    '"마귀가 이르되\n'
    '네가 만일 하나님의 아들이어든\n'
    '이 돌들에게 명하여\n'
    '떡이 되게 하라"'
)
textbox(sl, quote, L(0.8), L(1.4), L(11.7), L(5.5),
        size=32, bold=False, color=CREAM, align=PP_ALIGN.CENTER)

# ─────────────────────────────────────────────
# SLIDE 9: 우리의 싸움도 같습니다
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_MID)

textbox(sl, "우리의 싸움도 같습니다", L(0.5), L(0.3), L(12.3), L(0.8),
        size=34, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

rect(sl, L(0.5), L(1.1), L(12.3), Pt(2), GOLD)

# Left column
left_items = ["• 자녀 문제", "• 질병", "• 상처", "• 실패", "• 무너짐"]
multiline_textbox(sl, [(b, 20, False, CREAM, PP_ALIGN.LEFT) for b in left_items],
                  L(0.8), L(1.3), L(4.5), L(3.5))

# Right column
textbox(sl, "그러나...", L(5.5), L(1.3), L(7), L(0.6),
        size=22, bold=True, color=GOLD, align=PP_ALIGN.LEFT)
textbox(sl, "마귀는 우리의 상황이\n아니라 정체성을\n공격합니다.",
        L(5.5), L(1.9), L(7), L(2.2),
        size=20, color=CREAM, align=PP_ALIGN.LEFT)

highlight_box(sl, "나는 하나님의 사랑받는 자녀입니다.",
              L(1.0), L(6.3), L(11.3), L(0.75),
              GOLD, WHITE, size=22, bold=True)

# ─────────────────────────────────────────────
# SLIDE 10: 첫째 아담 vs 둘째 아담
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_DARK)

textbox(sl, "첫째 아담", L(0.5), L(0.5), L(5.5), L(0.7),
        size=28, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

textbox(sl, "둘째 아담\n예수님", L(7.3), L(0.5), L(5.5), L(1.0),
        size=28, bold=True, color=GOLD, align=PP_ALIGN.CENTER)

rect(sl, L(6.2), L(0.5), Pt(2), L(6.0), GOLD)

left = ["완벽한 환경", "시험에 실패", "불순종"]
right = ["가장 척박한 광야", "시험에 승리", "순종"]

multiline_textbox(sl, [(b, 22, False, CREAM, PP_ALIGN.CENTER) for b in left],
                  L(0.5), L(1.6), L(5.5), L(3.5))

multiline_textbox(sl, [(b, 22, False, CREAM, PP_ALIGN.CENTER) for b in right],
                  L(7.3), L(1.6), L(5.5), L(3.5))

highlight_box(sl, "예수님은 최악의 광야에서 승리하셨습니다.",
              L(1.0), L(6.3), L(11.3), L(0.75),
              TEAL_BOX, size=22, bold=True)

# ─────────────────────────────────────────────
# SLIDE 11: 2. 진리 전쟁
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_DARK)

textbox(sl, "2.  진리 전쟁", L(0.5), L(0.3), L(12.3), L(0.8),
        size=38, bold=True, color=WHITE, align=PP_ALIGN.LEFT)

textbox(sl, '"기록되었으되"', L(0.5), L(1.0), L(12.3), L(0.7),
        size=24, bold=False, color=GOLD, align=PP_ALIGN.LEFT)

rect(sl, L(0.5), L(1.7), L(12.3), Pt(2), GOLD)

bullets = [
    "• 예수님은 말씀으로 대응하셨습니다.",
    "• 마귀의 거짓에 진리로 맞서셨습니다.",
    "• 영적 전쟁의 핵심은 말씀입니다.",
]
multiline_textbox(sl, [(b, 22, False, CREAM, PP_ALIGN.LEFT) for b in bullets],
                  L(1.5), L(2.0), L(10.3), L(3.0))

# ─────────────────────────────────────────────
# SLIDE 12: 마태복음 4:4 (Scripture)
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_DARK)

highlight_box(sl, "마태복음 4:4", L(4.0), L(0.35), L(5.3), L(0.65),
              TEAL_BOX, size=22, bold=True)

quote = (
    '"사람이 떡으로만 살 것이 아니요\n'
    '하나님의 입으로부터 나오는\n'
    '모든 말씀으로\n'
    '살 것이라"'
)
textbox(sl, quote, L(0.8), L(1.4), L(11.7), L(5.5),
        size=32, bold=False, color=CREAM, align=PP_ALIGN.CENTER)

# ─────────────────────────────────────────────
# SLIDE 13: 가짜를 이기는 방법
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_DARK)

textbox(sl, "가짜를 이기는 방법", L(0.5), L(0.4), L(12.3), L(0.8),
        size=36, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

rect(sl, L(0.5), L(1.2), L(12.3), Pt(2), GOLD)

bullets = [
    "• 진짜를 알아야 합니다.",
    "• 말씀을 알아야 속지 않습니다.",
    "• 영적 분별력은 말씀에서 나옵니다.",
]
multiline_textbox(sl, [(b, 24, False, CREAM, PP_ALIGN.LEFT) for b in bullets],
                  L(2.0), L(1.5), L(9.5), L(3.5))

highlight_box(sl, "진리를 아는 사람만 거짓을 분별할 수 있습니다.",
              L(1.0), L(6.3), L(11.3), L(0.75),
              GOLD, WHITE, size=21, bold=True)

# ─────────────────────────────────────────────
# SLIDE 14: 하나님의 주파수를 회복하십시오
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_MID)

textbox(sl, "하나님의 주파수를 회복하십시오", L(0.5), L(0.4), L(12.3), L(0.8),
        size=34, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

rect(sl, L(0.5), L(1.2), L(12.3), Pt(2), GOLD)

bullets = [
    "• 세상의 소음을 끄십시오.",
    "• 말씀 앞에 머무르십시오.",
    "• 영혼의 필요를 채우십시오.",
]
multiline_textbox(sl, [(b, 24, False, CREAM, PP_ALIGN.LEFT) for b in bullets],
                  L(2.0), L(1.5), L(9.5), L(3.0))

# Three action boxes
for i, (icon, label) in enumerate([
    ("📵", "휴대폰\n내려놓기"),
    ("📖", "말씀 묵상"),
    ("🙏", "기도 시간\n회복"),
]):
    xl = L(1.5 + i * 3.7)
    highlight_box(sl, f"{icon}\n{label}", xl, L(5.2), L(3.2), L(1.9),
                  TEAL_BOX, size=18, bold=False)

# ─────────────────────────────────────────────
# SLIDE 15: 광야에서도 승리하십시오 (Closing)
# ─────────────────────────────────────────────
sl = add_slide()
bg(sl, BG_DARK)

textbox(sl, "광야에서도 승리하십시오", L(0.5), L(0.3), L(12.3), L(0.8),
        size=36, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

rect(sl, L(0.5), L(1.1), L(12.3), Pt(2), GOLD)

bullets = [
    "• 우리는 혼자가 아닙니다.",
    "• 광야에도 하나님이 함께하십니다.",
    "• 말씀 붙드는 자가 승리합니다.",
]
multiline_textbox(sl, [(b, 24, False, CREAM, PP_ALIGN.LEFT) for b in bullets],
                  L(1.5), L(1.4), L(10.3), L(2.8))

textbox(sl, "나는 하나님의 사랑받는 자녀입니다.", L(0.5), L(4.2), L(12.3), L(0.8),
        size=28, bold=True, color=GOLD, align=PP_ALIGN.CENTER)

highlight_box(sl,
              "광야는 끝이 아니라\n하나님의 사람으로 세워지는 시작입니다.",
              L(1.0), L(5.5), L(11.3), L(1.65),
              BG_MID, CREAM, size=22, bold=False)

# ─────────────────────────────────────────────
out = "/home/user/StockSage-Local/광야의유혹.pptx"
prs.save(out)
print(f"Saved: {out}")
