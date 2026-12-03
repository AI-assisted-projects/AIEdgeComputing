"""Build helpers for course decks on the VIVES 'red smile' template (assets/vives-red-smile-template.pptx).
Same look as Overview.pptx / Topic 1 - Backend development.pptx."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

# Template colours: VIVES red D9222A, black banner, light grey.
RED = RGBColor(0xD9, 0x22, 0x2A); DARK = RGBColor(0x1E, 0x1E, 0x1E); GRAY = RGBColor(0xBF, 0xBF, 0xBF)
LIGHT = RGBColor(0xF2, 0xF2, 0xF2); PINK = RGBColor(0xF8, 0xD9, 0xDA); BLUE = RGBColor(0x00, 0x9C, 0xC4)
GREEN = RGBColor(0x5E, 0x9A, 0x1B); ORANGE = RGBColor(0xEB, 0x71, 0x07); NAVY = RGBColor(0x00, 0x4D, 0x9A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF); MUTED = RGBColor(0x66, 0x66, 0x66)
CODEBG = RGBColor(0x1E, 0x1E, 0x1E); CODEFG = RGBColor(0xEC, 0xEC, 0xE6); MONO = "Courier New"
# The theme fonts are Calibri, but the template's layouts use Poppins: always name the font on free text.
BODY, BOLD = "Poppins Light", "Poppins"

# Layouts of the red-smile template
L_TITLE = 0         # intro_sfeer foto: title (idx 0, caps), subtitle (idx 12), picture (idx 10), date (idx 11)
L_BANNER = 1        # Basis rode smile - 1 tekstvak: banner title (idx 32), content (idx 35)
L_BANNER_SUB = 3    # ... 1 tekstvak subtitel: banner (idx 32), red subtitle (idx 0), content (idx 35)
L_CHAPTER = 13      # Hoofdstuk: red full-bleed, title (idx 0, caps), number (idx 26)
L_2COL = 15         # Basis rode smile 2 kolommen: banner (idx 32), title (idx 0), columns (idx 33, 34)
# Free content area on banner slides (clear of the red arc and the page-number tab)
X0, X1, Y0, Y1 = 2.09, 12.77, 1.70, 6.40


class Deck:
    def __init__(self, template):
        self.prs = Presentation(template)
        lst = self.prs.slides._sldIdLst
        for sid in list(lst):
            self.prs.part.drop_rel(sid.rId); lst.remove(sid)

    def _add(self, layout, notes=None):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[layout])
        if notes: s.notes_slide.notes_text_frame.text = notes
        return s

    def title_slide(self, title, subtitle, notes=None):
        """Never an image on the title slide (user's rule): the picture placeholder is removed."""
        s = self._add(L_TITLE, notes)
        ph(s, 0).text_frame.text = title
        ph(s, 0).text_frame.paragraphs[0].runs[0].font.size = Pt(20 if len(title) > 24 else 28)  # one line
        ph(s, 12).text_frame.text = subtitle
        drop(s, 10, 11)
        return s

    def agenda(self, items, side_head=None, side_lines=(), notes=None):
        """Like Topic 1's 'Table of contents': bullets left, optional 'What you will build' right."""
        s = self._add(L_2COL, notes)
        ph(s, 32).text_frame.text = "Table of contents"; drop(s, 0)
        tf = ph(s, 33).text_frame; tf.text = "\n".join(items)
        for p in tf.paragraphs: bullet(p)
        if side_head:
            tf = ph(s, 34).text_frame; tf.text = side_head
            r = tf.paragraphs[0].runs[0]; r.font.bold = True; r.font.name = BOLD; r.font.color.rgb = RED
            no_bullet(tf.paragraphs[0])
            for line in side_lines:          # "- text" = bullet, other text = plain line
                p = tf.add_paragraph(); p.add_run().text = line.lstrip("- ")
                bullet(p) if line.startswith("- ") else no_bullet(p)
        else:
            drop(s, 34)
        return s

    def chapter(self, num, title, sub=None, notes=None):
        s = self._add(L_CHAPTER, notes)
        ph(s, 0).text_frame.text = title; ph(s, 26).text_frame.text = num
        r = ph(s, 26).text_frame.paragraphs[0].runs[0]   # layout uses Lora (serif): match the title instead
        r.font.name = "Poppins ExtraBold"
        etree.SubElement(r._r.get_or_add_rPr(), qn("a:cs")).set("typeface", "Poppins ExtraBold")
        if len(title) > 16:   # 60 pt caps fit ~16 characters; keep it on one line above the subtitle
            ph(s, 0).text_frame.paragraphs[0].runs[0].font.size = Pt(int(60 * 16 / len(title)))
        if sub:
            text(s, 2.58, 3.72, 8.5, 0.6, sub, size=22, color=WHITE, name="Chapter subtitle")
        return s

    def content(self, title, notes=None):
        """Black banner title + free area X0..X1, Y0..Y1 for shapes."""
        s = self._add(L_BANNER, notes)
        ph(s, 32).text_frame.text = title; drop(s, 35)
        return s

    def table_slide(self, title, sub, notes=None):
        s = self._add(L_BANNER_SUB, notes)
        ph(s, 32).text_frame.text = title; ph(s, 0).text_frame.text = sub; drop(s, 35)
        return s

    def save(self, path):
        self.prs.save(path)


def ph(s, idx):
    for p in s.placeholders:
        if p.placeholder_format.idx == idx: return p
    raise KeyError(idx)


def drop(s, *idxs):
    for p in list(s.placeholders):
        if p.placeholder_format.idx in idxs: p._element.getparent().remove(p._element)


def bullet(p):  # same markup as Topic 1
    pPr = p._p.get_or_add_pPr(); pPr.set("marL", "298450"); pPr.set("indent", "-285750")
    etree.SubElement(pPr, qn("a:buFont")).set("typeface", "Arial")
    etree.SubElement(pPr, qn("a:buChar")).set("char", "•")


def no_bullet(p):
    pPr = p._p.get_or_add_pPr(); pPr.set("marL", "0"); pPr.set("indent", "0")
    etree.SubElement(pPr, qn("a:buNone"))


def _fmt(r, size=None, bold=None, color=None, font=None, italic=None):
    f = r.font
    if size: f.size = Pt(size)
    if bold is not None: f.bold = bold
    if italic is not None: f.italic = italic
    if color is not None: f.color.rgb = color
    f.name = font or (BOLD if bold else BODY)


def _fill_tf(tf, content, size, color, bold, align, font, italic, spacing=None):
    paras = content if isinstance(content, list) else [content]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = align
        if spacing: p.space_after = Pt(spacing)
        for t, o in (para if isinstance(para, list) else [(para, {})]):
            r = p.add_run(); r.text = t
            _fmt(r, o.get("size", size), o.get("bold", bold), o.get("color", color), o.get("font", font), o.get("italic", italic))


def text(s, x, y, w, h, content, size=13, color=DARK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         font=None, italic=False, margin=0.0, spacing=None, name=None):
    """content: str or list of paragraphs; a paragraph is str or list of (text, opts) runs."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name: tb.name = name
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"): setattr(tf, "margin_" + side, Inches(margin))
    _fill_tf(tf, content, size, color, bold, align, font, italic, spacing); return tb


def box(s, x, y, w, h, fill=LIGHT, line=None, label=None, size=13, color=DARK, bold=False, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, font=None, radius=0.08, margin=0.08, name=None):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name: sh.name = name
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: sh.adjustments[0] = min(0.5, radius / min(w, h))
    if fill is None: sh.fill.background()
    else: sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb = line
    sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"): setattr(tf, "margin_" + side, Inches(margin))
    if label is not None: _fill_tf(tf, label, size, color, bold, align, font, False)
    return sh


def arrow(s, x1, y1, x2, y2, color=MUTED, width=1.75, head=True, dash=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color; c.line.width = Pt(width); ln = c.line._get_or_add_ln()
    if dash: etree.SubElement(ln, qn("a:prstDash")).set("val", "dash")
    if head:
        t = etree.SubElement(ln, qn("a:tailEnd")); t.set("type", "triangle"); t.set("w", "med"); t.set("len", "med")
    return c


def code(s, x, y, w, h, src, size=12, title=None):
    box(s, x, y, w, h, fill=CODEBG, name="Code block"); top = y + 0.2
    if title:
        text(s, x + 0.3, y + 0.18, w - 0.6, 0.3, title, size=10, bold=True, color=RGBColor(0xFF, 0x8A, 0x99)); top = y + 0.55
    text(s, x + 0.3, top, w - 0.6, h - (top - y) - 0.15, src.split("\n"), size=size, color=CODEFG, font=MONO)


def picture(s, path, x, y, w=None, h=None, caption=None):
    kw = {}
    if w: kw["width"] = Inches(w)
    if h: kw["height"] = Inches(h)
    pic = s.shapes.add_picture(path, Inches(x), Inches(y), **kw)
    pic.line.color.rgb = GRAY; pic.line.width = Pt(0.75)
    if caption:
        text(s, x, y + pic.height / 914400 + 0.08, pic.width / 914400, 0.3, caption, size=10, italic=True, color=MUTED)
    return pic


def points(s, x, y, w, items, size=13, gap=0.18):
    """Numbered points: items = [(head, body)]."""
    cy = y
    for i, (hd, body) in enumerate(items):
        lines = 1 + max(1, int(len(body) * size * 0.0095 / max(w - 0.6, 1)) + 1)
        hh = 0.32 + 0.27 * (lines - 1) * size / 15
        box(s, x, cy + 0.02, 0.38, 0.38, fill=RED, label=str(i + 1), size=11, color=WHITE, bold=True, shape=MSO_SHAPE.OVAL, margin=0)
        text(s, x + 0.55, cy, w - 0.55, hh, [[(hd, {"bold": True})], body], size=size, spacing=2)
        cy += hh + gap
    return cy


def cards(s, items, x=X0, y=Y0, w=X1 - X0, h=Y1 - Y0, cols=None, gap=0.3, size=12):
    n = len(items); cols = cols or (2 if n == 4 else min(n, 3)); rows = -(-n // cols)
    cw = (w - gap * (cols - 1)) / cols; ch = (h - gap * (rows - 1)) / rows
    for i, (hd, body) in enumerate(items):
        cx = x + (i % cols) * (cw + gap); cy = y + (i // cols) * (ch + gap)
        box(s, cx, cy, cw, ch, fill=LIGHT)
        box(s, cx + 0.25, cy + 0.25, 0.42, 0.42, fill=RED, label=str(i + 1), size=12, color=WHITE, bold=True, shape=MSO_SHAPE.OVAL, margin=0)
        text(s, cx + 0.85, cy + 0.25, cw - 1.1, 0.45, hd, size=size + 3, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        text(s, cx + 0.85, cy + 0.8, cw - 1.1, ch - 1.0, body, size=size)


def table(s, rows, x=X0, y=Y0, w=X1 - X0, col_w=None, row_h=0.5, size=12, mono_cols=()):
    nr, nc = len(rows), len(rows[0])
    tbl = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr)).table
    if col_w:
        for i, cw in enumerate(col_w): tbl.columns[i].width = Inches(cw)
    for r in range(nr):
        tbl.rows[r].height = Inches(row_h)
        for c in range(nc):
            cell = tbl.cell(r, c); cell.margin_left = cell.margin_right = Inches(0.12)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE; cell.fill.solid()
            cell.fill.fore_color.rgb = RED if r == 0 else (LIGHT if r % 2 else WHITE)
            tf = cell.text_frame; tf.word_wrap = True; tf.text = ""
            run = tf.paragraphs[0].add_run(); run.text = rows[r][c]
            _fmt(run, size, r == 0 or c == 0, WHITE if r == 0 else DARK, MONO if (r > 0 and c in mono_cols) else None)
