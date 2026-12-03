"""Build the slide deck of the beginner course on the VIVES 'red smile' template.

    uv run --with python-pptx python beginner/slides/build_deck.py

Writes beginner/slides/AI_on_the_Edge_beginner.pptx. Numbers come from
beginner/lab/lab_data.js (made by tools/export_beginner_lab.py) and from a run of
beginner/hands_on.ipynb; the pictures in img/ are screenshots of the lab page.
lib.py and the template come from the VIVES deck skill (linkedin-course-to-vives-deck).
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lib import *  # noqa: F401,F403  (Deck, text, box, arrow, cards, points, picture, table, colours, X0..Y1)
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION

IMG = str(HERE / "img") + "/"
raw = (HERE.parent / "lab" / "lab_data.js").read_text(encoding="utf-8")
D = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
G = D["gestures"]
TEACH = RGBColor(0x00, 0x97, 0x9D)      # board colour for the Arduino drawing only

# Numbers from a run of beginner/hands_on.ipynb (600 test gestures)
QUANT = [("32", 96.2, 84.0), ("8", 96.0, 21.0), ("4", 95.5, 10.5), ("3", 95.7, 7.9), ("2", 76.2, 5.3)]


# ---------- small helpers on top of lib.py ----------
def chart(s, kind, cats, series, x, y, w, h, colors=(DARK, RED), legend=True, labels=True, fmt='0.0', vmin=None, vmax=None,
          title=None):
    cd = CategoryChartData(); cd.categories = cats
    for name, vals in series: cd.add_series(name, vals)
    gf = s.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    c = gf.chart
    c.font.name = BODY; c.font.size = Pt(12); c.font.color.rgb = DARK
    c.has_legend = legend and len(series) > 1
    if c.has_legend:
        c.legend.position = XL_LEGEND_POSITION.TOP; c.legend.include_in_layout = False; c.legend.font.size = Pt(12)
    if title:
        c.has_title = True; c.chart_title.text_frame.text = title
        r = c.chart_title.text_frame.paragraphs[0].runs[0]; r.font.size = Pt(13); r.font.name = BOLD; r.font.bold = True
    else:
        c.has_title = False
    va = c.value_axis; va.has_major_gridlines = True; va.major_gridlines.format.line.color.rgb = LIGHT
    va.format.line.fill.background(); va.tick_labels.font.size = Pt(11); va.tick_labels.font.color.rgb = MUTED
    if vmin is not None: va.minimum_scale = vmin
    if vmax is not None: va.maximum_scale = vmax
    ca = c.category_axis; ca.tick_labels.font.size = Pt(12); ca.format.line.color.rgb = GRAY
    for i, ser in enumerate(c.plots[0].series):
        col = colors[i % len(colors)]
        if kind in (XL_CHART_TYPE.LINE_MARKERS,):
            ser.format.line.color.rgb = col; ser.format.line.width = Pt(2.5); ser.smooth = False
            ser.marker.format.fill.solid(); ser.marker.format.fill.fore_color.rgb = col; ser.marker.format.line.color.rgb = col
        else:
            ser.format.fill.solid(); ser.format.fill.fore_color.rgb = col
    if labels:
        pl = c.plots[0]; pl.has_data_labels = True; dl = pl.data_labels
        dl.number_format = fmt; dl.number_format_is_linked = False; dl.font.size = Pt(11)
        if kind == XL_CHART_TYPE.LINE_MARKERS: dl.position = XL_LABEL_POSITION.ABOVE
        else: dl.position = XL_LABEL_POSITION.OUTSIDE_END
    if kind != XL_CHART_TYPE.LINE_MARKERS:
        c.plots[0].gap_width = 60
        if len(series) > 1: c.plots[0].overlap = -10
    return c


def xy(s, xs, ys, x, y, w, h, color, title, vmin=None, vmax=None):
    """Line chart with a true numeric x axis (epochs), so uneven samples are spaced correctly."""
    from pptx.chart.data import XyChartData
    from pptx.enum.chart import XL_MARKER_STYLE
    cd = XyChartData(); ser = cd.add_series(title)
    for a, b in zip(xs, ys): ser.add_data_point(a, b)
    c = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
    c.font.name = BODY; c.font.size = Pt(11); c.font.color.rgb = DARK; c.has_legend = False
    c.has_title = True; c.chart_title.text_frame.text = title
    r = c.chart_title.text_frame.paragraphs[0].runs[0]; r.font.size = Pt(13); r.font.name = BOLD; r.font.bold = True
    va, ca = c.value_axis, c.category_axis
    va.has_major_gridlines = True; va.major_gridlines.format.line.color.rgb = LIGHT; va.tick_labels.font.color.rgb = MUTED
    if vmin is not None: va.minimum_scale = vmin
    if vmax is not None: va.maximum_scale = vmax
    ca.minimum_scale = 0; ca.maximum_scale = 50; ca.major_unit = 10; ca.tick_labels.font.color.rgb = MUTED
    sr = c.plots[0].series[0]; sr.smooth = False
    sr.format.line.color.rgb = color; sr.format.line.width = Pt(2.5)
    sr.marker.style = XL_MARKER_STYLE.CIRCLE; sr.marker.size = 6
    sr.marker.format.fill.solid(); sr.marker.format.fill.fore_color.rgb = color; sr.marker.format.line.color.rgb = color
    return c


def stat(s, x, y, w, big, small, color=RED, size=40):
    text(s, x, y, w, 0.8, big, size=size, bold=True, color=color, font="Poppins ExtraBold")
    text(s, x, y + 0.85, w, 0.7, small, size=13, color=MUTED)


def activity(s, station, minutes, steps, question, pic=None):
    box(s, X0, Y0, 2.3, 0.45, fill=RED, label=f"Lab station {station} · {minutes} min", size=12, color=WHITE, bold=True)
    if pic:
        picture(s, IMG + pic, X0, Y0 + 0.7, w=5.2)
        x, y = X0 + 5.6, Y0
    else:
        x, y = X0, Y0 + 0.7
    points(s, x, y, X1 - x, steps, size=13)
    box(s, x, Y1 - 0.95, X1 - x, 0.9, fill=PINK, label=[[("Think about it: ", {"bold": True}), (question, {})]],
        size=13, align=PP_ALIGN.LEFT, margin=0.18)


def softmax(z, T=1.0):
    m = max(z); e = [math.exp((v - m) / T) for v in z]; t = sum(e); return [v / t for v in e]


d = Deck(str(HERE / "vives-red-smile-template.pptx"))

# ============================================================ title + agenda
d.title_slide("AI on the Edge", "Shrinking a neural network until it fits on an Arduino",
              notes="Welcome. Today: 4 hours. We alternate short explanations with hands-on work "
                    "in the Edge AI Lab (beginner/lab/index.html, opens in any browser) and an optional notebook for "
                    "people who like to see code (beginner/hands_on.ipynb). Make sure the lab page is open on every laptop "
                    "and the Arduino demo board is plugged in before you start.")
d.agenda(["Edge AI: what and why", "How a machine learns", "Why shrink a model?", "Quantization", "Pruning",
          "Knowledge distillation", "Putting it together"],
         "What you will do", ["- Read gestures the way a motion sensor sees them",
                              "- Shrink a real neural network with three techniques",
                              "- Try every technique yourself in the Edge AI Lab",
                              "- See the result run on an Arduino"],
         notes="The three techniques in the middle are the core of the day. Each one follows the same rhythm: an everyday "
               "analogy, how it works on our network, the results, then 10 to 15 minutes in the lab. Follow the group: "
               "if it is fast, spend the extra time on the challenge at the end.")

# ============================================================ 01 edge AI
d.chapter("01", "Edge AI", "What it is and why it matters")

s = d.content("What does “AI on the edge” mean?",
              notes="Two ways to use AI. In the cloud: the device sends its data over the internet to a big computer, which "
                    "sends back the answer. On the edge: the device itself runs the AI, right where the data is measured. "
                    "Ask the group: what could go wrong with the cloud version for a smartwatch? (No network, delay, privacy, "
                    "battery drained by the radio.)")
text(s, X0, Y0, 5, 0.4, "In the cloud", size=16, bold=True)
for i, (lab, col) in enumerate([("Sensor", LIGHT), ("Internet", LIGHT), ("Big server runs the AI", PINK), ("Answer comes back", LIGHT)]):
    box(s, X0 + i * 2.7, Y0 + 0.55, 2.2, 0.85, fill=col, label=lab, size=13)
    if i: arrow(s, X0 + i * 2.7 - 0.48, Y0 + 0.97, X0 + i * 2.7 - 0.04, Y0 + 0.97)
text(s, X0, Y0 + 1.75, 5, 0.4, "On the edge", size=16, bold=True, color=RED)
for i, (lab, col) in enumerate([("Sensor", LIGHT), ("Small chip on the device runs the AI", RED), ("Answer, right away", LIGHT)]):
    box(s, X0 + i * 3.6, Y0 + 2.3, 3.0 if i == 1 else 2.2, 0.85, fill=col, label=lab, size=13, color=WHITE if i == 1 else DARK)
    if i: arrow(s, X0 + i * 3.6 - (1.38 if i == 1 else 0.58), Y0 + 2.72, X0 + i * 3.6 - 0.04, Y0 + 2.72)
for i, (h, b) in enumerate([("Fast", "no round trip"), ("Private", "data stays on the device"), ("Works offline", "no network needed"),
                            ("Low energy", "no radio sending data")]):
    box(s, X0 + i * 2.7, Y0 + 3.6, 2.45, 1.0, fill=LIGHT, label=[[(h, {"bold": True, "color": RED})], b], size=13)

s = d.content("Edge AI is already all around you",
              notes="Generic examples, no brands needed. Each of these runs a small neural network on a small chip, often "
                    "on a battery. Ask: which of these would you NOT want to depend on an internet connection? (Fall "
                    "detection, machines in a factory.)")
cards(s, [("Wake words", "A speaker listens for its name on a tiny chip, and only then starts using the internet."),
          ("Fall detection", "A smartwatch notices a fall from its motion sensor and calls for help."),
          ("Person detection", "A doorbell camera tells a person from a passing car or a cat."),
          ("Machine health", "A sensor on a motor hears from its vibration that a bearing is wearing out."),
          ("Gesture control", "Earbuds or a remote react to a tap, a nod or a wave of the hand."),
          ("Smart farming", "A sensor in a field recognises insects or plant disease, far from any network.")], cols=3, size=13)

s = d.content("Our board: Arduino Nano 33 BLE Sense",
              notes="Hold up the real board. It is about the size of a thumb (45 × 18 mm). The processor runs at 64 MHz, "
                    "has 1 MB of storage for the program (flash) and 256 KB of working memory (RAM). Compare: a laptop has "
                    "about 16 GB of RAM, some 60,000 times more. The board also has a motion sensor (IMU) on board, which "
                    "is what we use today.")
box(s, X0 + 0.2, Y0 + 0.9, 4.6, 1.9, fill=TEACH, radius=0.15)
box(s, X0 - 0.05, Y0 + 1.55, 0.5, 0.6, fill=GRAY, radius=0.05)
box(s, X0 + 1.9, Y0 + 1.3, 1.1, 1.1, fill=DARK, label="nRF52840", size=10, color=WHITE, radius=0.05)
box(s, X0 + 3.4, Y0 + 1.55, 0.55, 0.55, fill=DARK, label="IMU", size=9, color=WHITE, radius=0.05)
for k in range(15):
    box(s, X0 + 0.45 + k * 0.28, Y0 + 0.97, 0.12, 0.12, fill=WHITE, shape=MSO_SHAPE.OVAL)
    box(s, X0 + 0.45 + k * 0.28, Y0 + 2.61, 0.12, 0.12, fill=WHITE, shape=MSO_SHAPE.OVAL)
text(s, X0, Y0 + 3.1, 5.0, 0.4, "USB on the left · processor in the middle · motion sensor (IMU) on the right", size=12, color=MUTED)
stat(s, 7.6, Y0 + 0.1, 2.5, "64 MHz", "processor speed")
stat(s, 10.2, Y0 + 0.1, 2.5, "256 KB", "working memory (RAM)")
stat(s, 7.6, Y0 + 1.9, 2.5, "1 MB", "storage for the program (flash)")
stat(s, 10.2, Y0 + 1.9, 2.5, "6 values", "motion sensor: 3 acceleration, 3 rotation")
box(s, 7.6, Y0 + 3.75, 5.1, 0.8, fill=PINK, label="A laptop has about 60,000 times more working memory.", size=13)

s = d.content("Today's project: recognise 5 gestures",
              notes="Hold the board in your hand like a remote and show each gesture. One gesture takes about one second. "
                    "The board should tell which of the five you made. The network that does this exists already; our job "
                    "today is to make it small enough for the board without making it worse.")
shapes = [("punch", MSO_SHAPE.RIGHT_ARROW, "forward and back"), ("lift", MSO_SHAPE.UP_ARROW, "up and down"),
          ("wave", MSO_SHAPE.LEFT_RIGHT_ARROW, "side to side"), ("circle", MSO_SHAPE.CIRCULAR_ARROW, "a vertical circle"),
          ("twist", MSO_SHAPE.CURVED_UP_ARROW, "turn the wrist")]
for i, (name, shp, desc) in enumerate(shapes):
    x = X0 + i * 2.15
    box(s, x, Y0 + 0.2, 1.95, 2.6, fill=LIGHT)
    bw, bh = (1.5, 0.75) if name == "wave" else (1.05, 1.05)
    box(s, x + (1.95 - bw) / 2, Y0 + 0.5 + (1.05 - bh) / 2, bw, bh, fill=RED, shape=shp)
    text(s, x, Y0 + 1.75, 1.95, 0.4, name, size=17, bold=True, align=PP_ALIGN.CENTER)
    text(s, x + 0.1, Y0 + 2.2, 1.75, 0.5, desc, size=12, color=MUTED, align=PP_ALIGN.CENTER)
box(s, X0, Y0 + 3.3, X1 - X0, 1.1, fill=PINK, label=[[("The goal of today: ", {"bold": True}),
    ("make the network that recognises these gestures about 10 times smaller, so it runs comfortably on the board, "
     "without making it less accurate.", {})]], size=14, align=PP_ALIGN.LEFT, margin=0.25)

s = d.content("Live demo: the gesture AI on the board",
              notes="Demo set-up (do this before the session): flash arduino/gesture_classifier to the board (Arduino IDE 2, "
                    "board package 'Arduino Mbed OS Nano Boards', IMU library for your board revision), open the Serial "
                    "Monitor. Make each gesture: the board prints the gesture and how sure it is. Let two or three people "
                    "try it. LED colours: punch red, lift green, wave blue, circle yellow, twist purple, off = not sure. "
                    "The last number on each line is the time one prediction took, in microseconds (about 0.45 ms). Tell them: this model is already the small, compressed version we will build up to today. If "
                    "the board misreads gestures, hold it flat, USB towards your wrist: that is how the training data was made.")
points(s, X0, Y0, 5.6, [("Board in hand", "Flat in your palm, USB cable towards your wrist."),
                        ("Make a gesture", "The motion sensor records one second: 50 readings of 6 values."),
                        ("The board decides", "A small neural network on the chip picks one of the five gestures."),
                        ("Answer", "The Serial Monitor shows the gesture, how sure it is and the time it took. The LED lights up in the gesture's colour.")], size=14)
box(s, 8.2, Y0 + 0.1, 4.5, 3.9, fill=DARK, radius=0.1)
text(s, 8.45, Y0 + 0.3, 4.0, 3.5, ["Serial Monitor", "", "wave  (98% wave)", "  ... 450 us", "",
                                   "punch  (95% punch)", "  ... 452 us", "", "not sure  (41% lift)"], size=13, color=CODEFG, font=MONO)
text(s, 8.2, Y0 + 4.15, 4.5, 0.4, "Shortened example; the RGB LED also lights up per gesture.", size=11, italic=True, color=MUTED)

# ============================================================ 02 how a machine learns
d.chapter("02", "How a machine learns", "From examples instead of rules")

s = d.content("Rules or examples?",
              notes="Classic programming: a person writes the rules. For gestures that is very hard: everyone punches a "
                    "bit differently, faster, slower, tilted. Machine learning turns it around: we give the computer many "
                    "examples with the right answer, and it finds the rules itself. The result of that learning is called a "
                    "model. Today's model is a neural network.")
for col, (head, a, b, out, hl) in enumerate([("Classic programming", "Rules, written by a person", "Data", "Answers", False),
                                             ("Machine learning", "Examples (data)", "The right answers", "Rules: a model", True)]):
    x = X0 + col * 5.5
    text(s, x, Y0, 5, 0.45, head, size=18, bold=True, color=RED if hl else DARK)
    box(s, x, Y0 + 0.7, 2.3, 0.85, fill=LIGHT, label=a, size=13)
    box(s, x, Y0 + 1.75, 2.3, 0.85, fill=LIGHT, label=b, size=13)
    box(s, x + 2.9, Y0 + 1.2, 1.8, 0.9, fill=RED if hl else GRAY, label="Computer", size=13, color=WHITE if hl else DARK, bold=True)
    arrow(s, x + 2.35, Y0 + 1.12, x + 2.85, Y0 + 1.5); arrow(s, x + 2.35, Y0 + 2.18, x + 2.85, Y0 + 1.8)
    arrow(s, x + 3.8, Y0 + 2.15, x + 3.8, Y0 + 2.75)
    box(s, x + 2.6, Y0 + 2.8, 2.4, 0.8, fill=PINK if hl else LIGHT, label=out, size=13, bold=True)
text(s, X0, Y0 + 4.0, X1 - X0, 0.6, "For gestures, nobody can write the rules by hand. But we can easily collect examples.", size=15, bold=True)

s = d.content("A gesture is 300 numbers",
              notes="Show the picture: one punch. Top: acceleration in three directions. Bottom: rotation speed around three "
                    "axes. 50 readings per second, one second per gesture: 50 × 6 = 300 numbers. That's all the network "
                    "ever sees: a list of 300 numbers. Point at the big forward-and-back swing of the red line (x, forward).")
picture(s, IMG + "gesture_signals.png", X0, Y0, h=4.55)
points(s, 8.7, Y0 + 0.1, X1 - 8.7, [("50 times per second", "the sensor measures acceleration and rotation"),
                                    ("6 values each time", "3 directions of acceleration, 3 of rotation"),
                                    ("1 second per gesture", "50 × 6 = 300 numbers"),
                                    ("2,800 examples", "to learn from, each with the right answer")], size=13)

s = d.content("Activity: can you read a gesture?",
              notes="5 minutes. Everyone opens the lab page, station 1. Look at the curves, guess the gesture, then see what "
                    "the AI says. Keep score: you against the AI. Most people get around half right; the network gets "
                    "nearly all of them. Ask: what did you look at? That's what the network learns too, but from 2,800 "
                    "examples.")
activity(s, 1, 5, [("Open the Edge AI Lab", "index.html in the lab folder, in any browser."),
                   ("Guess", "Look at the curves and click a gesture."),
                   ("Compare", "See what the AI answers, and how sure it is."),
                   ("Keep score", "Ten gestures: you against the AI.")],
         "Which clues in the curves did you use?", pic="guess_game.png")

s = d.content("A neuron: multiply, add, decide",
              notes="The building block. A neuron gets numbers in. Each input has its own weight: how important that input "
                    "is. Multiply each input by its weight, add them all up, add a bias (a fixed extra amount). If the "
                    "result is positive, pass it on; if negative, pass on 0. Work through the example on the slide with the "
                    "group. The weights are what the network learns. The 'negative becomes 0' step is called the activation "
                    "function (this one is named ReLU): without it, stacking layers would add nothing.")
for i, (v, w) in enumerate([("0.5", "× 2"), ("1.0", "× –1"), ("2.0", "× 0.5")]):
    y = Y0 + 0.2 + i * 1.25
    box(s, X0, y, 0.9, 0.9, fill=LIGHT, label=v, size=15, bold=True, shape=MSO_SHAPE.OVAL)
    arrow(s, X0 + 0.95, y + 0.45, X0 + 3.55, Y0 + 1.65)
    text(s, X0 + 1.4, y + 0.08 + (0.25 if i == 2 else 0), 1.2, 0.35, w, size=14, bold=True, color=RED)
text(s, X0 - 0.05, Y0 + 3.95, 1.5, 0.35, "inputs", size=12, color=MUTED, align=PP_ALIGN.CENTER)
text(s, X0 + 1.2, Y0 + 3.95, 1.6, 0.35, "weights", size=12, color=RED, align=PP_ALIGN.CENTER)
box(s, X0 + 3.6, Y0 + 0.9, 1.5, 1.5, fill=RED, label="add\n+ bias", size=14, color=WHITE, bold=True, shape=MSO_SHAPE.OVAL)
arrow(s, X0 + 5.15, Y0 + 1.65, X0 + 5.75, Y0 + 1.65)
box(s, X0 + 5.8, Y0 + 1.15, 1.6, 1.0, fill=LIGHT, label="negative?\nthen 0", size=13)
arrow(s, X0 + 7.45, Y0 + 1.65, X0 + 8.0, Y0 + 1.65)
box(s, X0 + 8.05, Y0 + 1.2, 1.2, 0.9, fill=PINK, label="1.2", size=18, bold=True, shape=MSO_SHAPE.OVAL)
box(s, X0 + 3.6, Y0 + 2.9, 7.0, 1.2, fill=LIGHT, align=PP_ALIGN.LEFT, margin=0.2, size=14, label=[
    [("0.5×2 + 1.0×(–1) + 2.0×0.5 + 0.2 = 1.2", {"font": MONO, "bold": True})],
    [("1.2 is positive, so the neuron passes 1.2 on.", {})]])

s = d.content("A network: neurons in layers",
              notes="Our network has four layers. 300 numbers in. 64 neurons each look at all 300 inputs. 32 neurons look at "
                    "those 64. Then 5 outputs, one score per gesture: the highest score wins. The picture shows how strongly "
                    "each neuron reacts to one wave gesture (darker = stronger). Nobody designed what each neuron does: "
                    "training figured it out. The 5 scores are turned into percentages that add up to 100% by a step called "
                    "softmax; that's what the lab shows as 'The AI says'.")
picture(s, IMG + "network.png", X0, Y0, h=4.55)
points(s, 8.8, Y0 + 0.1, X1 - 8.8, [("300 numbers in", "one gesture"), ("64 neurons", "each sees all 300 inputs"),
                                    ("32 neurons", "each sees all 64"), ("5 scores out", "highest score wins")], size=13)

s = d.content("Training: learning from mistakes",
              notes="At the start all weights are random, so the answers are random. Then: show an example, let the network "
                    "guess, compare with the right answer, and nudge every weight a tiny bit in the direction that makes the "
                    "answer better. Repeat for all 2,800 examples, dozens of times over. That takes under a minute on a laptop. The next "
                    "slides open up this loop: the loss, gradient descent, backpropagation, batches and epochs. "
                    "Training happens on the laptop, never on the board: the board only uses the finished network.")
steps = ["Show an example", "The network guesses", "Compare with the right answer", "Nudge all weights a little"]
pos = [(X0 + 3.4, Y0), (X0 + 6.6, Y0 + 1.5), (X0 + 3.4, Y0 + 3.0), (X0 + 0.2, Y0 + 1.5)]
for i, (lab, (x, y)) in enumerate(zip(steps, pos)):
    box(s, x, y, 3.0, 0.95, fill=RED if i == 3 else LIGHT, label=lab, size=14, bold=True, color=WHITE if i == 3 else DARK)
arrow(s, X0 + 6.45, Y0 + 0.5, X0 + 7.6, Y0 + 1.45); arrow(s, X0 + 7.6, Y0 + 2.5, X0 + 6.45, Y0 + 3.4)
arrow(s, X0 + 3.35, Y0 + 3.4, X0 + 1.7, Y0 + 2.5); arrow(s, X0 + 1.7, Y0 + 1.45, X0 + 3.35, Y0 + 0.5)
text(s, X0 + 3.4, Y0 + 1.55, 3.0, 0.9, ["Repeat thousands", "of times"], size=14, color=RED, bold=True, align=PP_ALIGN.CENTER)

s = d.content("How wrong? The loss",
              notes="To learn from mistakes, the network needs to know how wrong it is, as one number: the loss. We look at "
                    "the percentage the network gives to the RIGHT answer. Sure and right: loss close to 0. Unsure: loss "
                    "around 1. Sure and wrong: a big loss, so confident mistakes are punished hardest. (For the curious: "
                    "this loss is called cross-entropy, it is minus the logarithm of that percentage.) Training means: make "
                    "the average loss over all training examples as small as possible.")
text(s, X0, Y0, 6.4, 0.4, "The right answer is wave. The network says:", size=15, bold=True)
for i, (p, loss, lab) in enumerate([(0.90, 0.11, "sure and right"), (0.30, 1.20, "unsure"), (0.01, 4.61, "sure and wrong")]):
    y = Y0 + 0.65 + i * 1.05
    text(s, X0, y + 0.1, 1.6, 0.4, f"wave {round(p * 100)}%", size=15, bold=True, color=RED)
    text(s, X0 + 1.65, y + 0.12, 1.9, 0.4, lab, size=13, color=MUTED)
    box(s, X0 + 3.6, y + 0.1, 0.25 + 2.6 * loss / 4.61, 0.45, fill=RED if i == 2 else (GRAY if i == 1 else LIGHT),
        shape=MSO_SHAPE.RECTANGLE)
    text(s, X0 + 3.95 + 2.6 * loss / 4.61, y + 0.12, 1.4, 0.4, f"loss {loss:.2f}", size=14, bold=True)
text(s, X0 + 3.6, Y0 + 3.85, 4, 0.35, "the loss: how wrong", size=12, color=MUTED)
box(s, 9.95, Y0 + 0.6, X1 - 9.95, 3.1, fill=PINK, align=PP_ALIGN.LEFT, margin=0.25, size=14, label=[
    [("Loss", {"bold": True, "color": RED})], "One number that says how wrong the network is.", "",
    [("Training", {"bold": True, "color": RED})], "Make the average loss over all examples as small as possible."])

s = d.content("Gradient descent: walking downhill in the fog",
              notes="How do we make the loss smaller? Imagine standing on a mountain in thick fog, wanting to reach the "
                    "valley. You can't see it, but you can feel which way the ground slopes under your feet. So you take a "
                    "step downhill, feel again, take another step. That's gradient descent. The gradient is the slope: for "
                    "every weight, it says in which direction and how strongly the loss changes. The step size is called the "
                    "learning rate: too small and you need forever, too big and you jump over the valley. The picture shows "
                    "one weight; our network does this for 21,509 weights at once. We use a smarter variant called Adam, "
                    "but the idea is the same.")
from pptx.chart.data import XyChartData
cd = XyChartData()
curve = cd.add_series("loss")
for k in range(41):
    w = k * 0.1; curve.add_data_point(w, 0.8 * (w - 1.5) ** 2 + 0.3)
steps = cd.add_series("steps")
w = 3.8
for _ in range(6):
    steps.add_data_point(w, 0.8 * (w - 1.5) ** 2 + 0.3); w -= 0.35 * 1.6 * (w - 1.5)
c = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES_NO_MARKERS, Inches(X0), Inches(Y0), Inches(6.4), Inches(4.5), cd).chart
c.font.name = BODY; c.font.size = Pt(12); c.has_legend = False
c.has_title = True; c.chart_title.text_frame.text = "Loss for different values of one weight"
r = c.chart_title.text_frame.paragraphs[0].runs[0]; r.font.size = Pt(13); r.font.name = BOLD; r.font.bold = True
c.value_axis.has_major_gridlines = False; c.value_axis.tick_labels.font.size = Pt(11); c.value_axis.minimum_scale = 0
c.category_axis.tick_labels.font.size = Pt(11); c.category_axis.minimum_scale = 0; c.category_axis.maximum_scale = 4
c.value_axis.has_title = True; c.value_axis.axis_title.text_frame.text = "loss"
c.category_axis.has_title = True; c.category_axis.axis_title.text_frame.text = "value of the weight"
for ax in (c.value_axis, c.category_axis):
    rr = ax.axis_title.text_frame.paragraphs[0].runs[0]; rr.font.size = Pt(12); rr.font.name = BODY; rr.font.bold = False
s0, s1 = c.plots[0].series
s0.format.line.color.rgb = DARK; s0.format.line.width = Pt(2.5); s0.smooth = True
s1.format.line.color.rgb = RED; s1.format.line.width = Pt(1.5)
from pptx.enum.chart import XL_MARKER_STYLE
s1.marker.style = XL_MARKER_STYLE.CIRCLE; s1.marker.size = 10
s1.marker.format.fill.solid(); s1.marker.format.fill.fore_color.rgb = RED; s1.marker.format.line.color.rgb = RED
points(s, 9.0, Y0 + 0.1, X1 - 9.0, [("Feel the slope", "the gradient: which way is downhill for each weight?"),
                                    ("Take a step", "move every weight a little bit downhill"),
                                    ("Step size", "the learning rate: too big and you jump over the valley"),
                                    ("Repeat", "until the loss stops going down")], size=13)

s = d.content("Backpropagation: passing the blame backwards",
              notes="Gradient descent needs the slope for every single weight: which weights caused the mistake, and how "
                    "much? Backpropagation finds out. First the gesture goes forward through the network and gives an answer. "
                    "Then the error at the answer is passed backwards, layer by layer: the 5 outputs blame the 32 neurons "
                    "that fed them, those blame the 64 before them, and so on. Each weight gets its share of the blame, "
                    "which is exactly its slope. One backward sweep gives all 21,509 slopes at once. (The math behind it "
                    "is the chain rule from calculus; you don't need it today.)")
layers = [("300", "inputs"), ("64", "neurons"), ("32", "neurons"), ("5", "answers")]
for i, (n, lab) in enumerate(layers):
    x = X0 + 0.2 + i * 2.1
    box(s, x, Y0 + 1.2, 1.6, 1.5, fill=LIGHT, label=[[(n, {"bold": True, "size": 20})], lab], size=13)
box(s, X0 + 0.2 + 4 * 2.1, Y0 + 1.2, 1.6, 1.5, fill=RED, label=[[("loss", {"bold": True, "size": 18})], "how wrong?"],
    size=13, color=WHITE)
arrow(s, X0 + 0.4, Y0 + 0.75, X0 + 9.9, Y0 + 0.75, color=DARK, width=3)
text(s, X0 + 0.4, Y0 + 0.2, 9, 0.45, "1. Forward: the gesture goes in, an answer comes out", size=14, bold=True)
arrow(s, X0 + 9.9, Y0 + 3.15, X0 + 0.4, Y0 + 3.15, color=RED, width=3)
text(s, X0 + 0.4, Y0 + 3.3, 9.5, 0.45, "2. Backward: the blame for the mistake is passed back, layer by layer",
     size=14, bold=True, color=RED)
text(s, X0 + 0.4, Y0 + 3.85, 10, 0.7, "3. Every weight now knows its share of the blame (its slope), and takes a small step "
     "downhill. That's one training step.", size=14)

s = d.content("Training in rounds: batches and epochs",
              notes="The network doesn't take a step after every single example, nor only after all of them. It looks at a "
                    "small batch of 64 gestures, averages their loss, and then takes one step. 2,800 examples / 64 = 44 steps. "
                    "One pass through all the training examples is called an epoch. The chart is the real training of our "
                    "network: the loss drops fast in the first few epochs, then slowly. After every epoch we check the "
                    "validation set (next slide); when it hadn't improved for 25 epochs, training stopped (early stopping) and "
                    "kept the best version, from epoch 20. That took about 2,000 steps and some 20 seconds on a laptop.")
ep = [1, 2, 3, 5, 7, 10, 15, 20, 30, 40, 45]          # real training run of the baseline (seed 0)
loss_h = [0.868, 0.274, 0.204, 0.139, 0.122, 0.111, 0.086, 0.070, 0.070, 0.053, 0.057]
val_h = [89.5, 93.0, 95.2, 96.0, 95.7, 96.3, 97.0, 97.7, 97.0, 97.0, 97.7]
xy(s, ep, loss_h, X0, Y0, 5.2, 4.5, RED, "Loss per epoch (training)", vmin=0)
xy(s, ep, val_h, X0 + 5.3, Y0, 5.2, 2.6, DARK, "Validation accuracy (%) per epoch", vmin=85, vmax=100)
for i, (big, small) in enumerate([("64", "gestures per batch: one step"), ("44", "steps per epoch"),
                                  ("45", "epochs, then it stopped")]):
    text(s, X0 + 5.5 + i * 1.75, Y0 + 2.85, 1.7, 0.6, big, size=28, bold=True, color=RED, font="Poppins ExtraBold")
    text(s, X0 + 5.5 + i * 1.75, Y0 + 3.5, 1.65, 0.9, small, size=12, color=MUTED)

s = d.content("Did it learn, or just memorise?",
              notes="A student who memorises the exam questions isn't necessarily good at the subject. Same for networks. So we "
                    "keep 600 gestures apart that the network never sees during training: the test set. Only those count "
                    "for the score. Accuracy = the share of test gestures it gets right. Our network: 96.2%. That's the number "
                    "to beat (or keep) for the rest of the day.")
for i, (n, lab, use, col) in enumerate([(2800, "Training set", "to learn from", LIGHT), (600, "Validation set", "to check progress while learning", LIGHT),
                                        (600, "Test set", "the final exam: never seen before", PINK)]):
    w = (X1 - X0 - 0.4) * n / 4000
    x = X0 + sum((X1 - X0 - 0.4) * m / 4000 for m in [2800, 600, 600][:i]) + 0.2 * i
    box(s, x, Y0 + 0.3, w, 1.3, fill=col, label=[[(lab, {"bold": True})], f"{n:,} gestures", use], size=12)
stat(s, X0, Y0 + 2.2, 3.5, "96.2%", "of the 600 test gestures right")
box(s, X0 + 4.2, Y0 + 2.3, X1 - X0 - 4.2, 1.3, fill=LIGHT, align=PP_ALIGN.LEFT, margin=0.25, size=14,
    label="Accuracy = the share of test gestures the network gets right. Every smaller version we make today must stay close to 96.2%.")

s = d.content("21,509 numbers = 84 KB",
              notes="Weights and biases together: 21,509 numbers. Each is stored as a 32-bit decimal number (a float), which "
                    "takes 4 bytes. 21,509 × 4 ≈ 84 KB. Almost all of it sits in the first layer: 300 inputs × 64 neurons. "
                    "For every gesture the board does about 21,400 multiplications.")
sizes = D["baseline"]["sizes"]
cats = [f"{a} → {b}" for a, b in zip(sizes[:-1], sizes[1:])]
vals = [a * b + b for a, b in zip(sizes[:-1], sizes[1:])]
chart(s, XL_CHART_TYPE.BAR_CLUSTERED, cats, [("numbers", vals)], X0, Y0, 6.2, 4.4, colors=(RED,), fmt='#,##0',
      title="Weights and biases per layer")
stat(s, 8.9, Y0 + 0.2, 3.8, "21,509", "numbers inside the network")
stat(s, 8.9, Y0 + 1.7, 3.8, "× 4 bytes", "each one a 32-bit decimal (float)", color=DARK)
stat(s, 8.9, Y0 + 3.2, 3.8, "= 84 KB", "the size of the model")

# ============================================================ 03 why shrink
d.chapter("03", "Why shrink?", "And the challenge of the day")

s = d.content("Why a small model matters on the edge",
              notes="84 KB fits in 256 KB, so why bother? Because the board needs that memory for other things too (sensor "
                    "data, the program, Bluetooth), and because a smaller network is also faster and uses less energy. On a "
                    "battery, every multiplication counts. And bigger tasks (sound, images) have models of megabytes, which "
                    "don't fit at all without these techniques.")
cards(s, [("Memory", "256 KB is shared by everything on the board: the sensor data, the program and the network."),
          ("Speed", "Fewer and simpler calculations give a faster answer. A gesture must be recognised right away."),
          ("Energy", "Every calculation costs battery. A smaller model lets the device run for months instead of days.")],
      h=2.6, cols=3, size=14)

s = d.content("The challenge",
              notes="The challenge of the day. Smaller than 10 KB, while losing at most 1 "
                    "percentage point of accuracy. We have three tools for it, one per chapter. At the end we combine them.")
stat(s, X0, Y0, 3.0, "84 KB", "today", color=DARK, size=44)
arrow(s, X0 + 2.6, Y0 + 0.45, X0 + 3.6, Y0 + 0.45, color=RED, width=3)
stat(s, X0 + 3.8, Y0, 3.0, "≤ 10 KB", "goal", size=44)
stat(s, X0 + 7.0, Y0, 3.7, "≤ 1 point", "less accurate, at most", color=DARK, size=44)
cards(s, [("Quantization", "Store every number with fewer bits."), ("Pruning", "Remove the numbers that hardly matter."),
          ("Distillation", "Train a smaller network with help from a big one.")], y=Y0 + 2.0, h=2.6, cols=3, size=14)

# ============================================================ 04 quantization
d.chapter("04", "Quantization", "Fewer bits per number")

s = d.content("Rounding: you do it every day",
              notes="Everyday analogy. A ruler with millimetre marks or one with only centimetre marks: with the coarse one "
                    "you round to the nearest centimetre. That's fine for measuring a table, not for a screw. Quantization is "
                    "the same: we replace the fine ruler (32 bits) by a coarser one (8 bits, 4 bits...). The question is how "
                    "coarse we can go before the network notices.")
for row, (lab, n, col) in enumerate([("Fine ruler: 32 bits", 60, DARK), ("Coarse ruler: 3 bits", 7, RED)]):
    y = Y0 + 0.4 + row * 1.7
    text(s, X0, y - 0.95, 6, 0.4, lab, size=15, bold=True, color=col)
    box(s, X0, y, 10.4, 0.06, fill=col, shape=MSO_SHAPE.RECTANGLE)
    for k in range(n + 1):
        x = X0 + 10.4 * k / n
        box(s, x - 0.01, y - (0.4 if n < 10 or k % 10 == 0 else 0.22), 0.03 if n > 10 else 0.05, 0.4 if n < 10 or k % 10 == 0 else 0.22,
            fill=col, shape=MSO_SHAPE.RECTANGLE)
y = Y0 + 2.1
box(s, X0 + 10.4 * 0.437 - 0.12, y - 0.85, 0.24, 0.24, fill=MUTED, shape=MSO_SHAPE.OVAL)
arrow(s, X0 + 10.4 * 0.437, y - 0.6, X0 + 10.4 * 3 / 7, y - 0.12, color=RED, width=2.5)
text(s, X0, Y0 + 3.0, X1 - X0, 1.4, [[("Quantization", {"bold": True, "color": RED}),
     (" rounds every weight to the nearest mark on a coarser ruler. Fewer marks means fewer bits per number, so a smaller model.", {})],
     "The question is: how coarse can the ruler get before the network makes mistakes?"], size=15, spacing=8)

s = d.table_slide("How many bits?", "More bits = more marks on the ruler = a bigger model",
                  notes="Each extra bit doubles the number of marks. 32 bits: about 4 billion. 8 bits: 255 (we use -127 to "
                        "+127). 2 bits: only 3 marks: negative, zero, positive. The size column is our network with all "
                        "weights at that many bits. 8 bits is 4 times smaller than 32.")
table(s, [["Bits per weight", "Marks on the ruler", "Example", "Size of our network"],
          ["32 (float)", "about 4 billion", "0.08371926", "84 KB"], ["16", "65,535", "0.08372", "42 KB"],
          ["8", "255", "0.084", "21 KB"], ["4", "15", "0.08", "10.5 KB"], ["2", "3", "–, 0 or +", "5.3 KB"]],
      y=2.45, col_w=[2.4, 2.9, 2.6, 2.78], row_h=0.58, size=14)

s = d.content("Quantization step by step",
              notes="How one neuron is quantized to 8 bits. Look for its largest weight (ignore the sign): 0.29. The ruler has "
                    "127 marks on each side, so the step between marks is 0.29 / 127 = 0.00228. Every weight becomes a whole "
                    "number of steps: 0.29 → 127, -0.12 → -53, 0.031 → 14. Only the whole numbers (1 byte each) and one step "
                    "per neuron are stored. On the board: whole number × step gives the weight back, almost exactly.")
points(s, X0, Y0, 5.4, [("Find the largest weight", "of the neuron, ignoring the sign."),
                        ("Choose the step", "largest weight ÷ 127 (for 8 bits)."),
                        ("Count steps", "store each weight as a whole number from –127 to +127: 1 byte."),
                        ("Use it", "on the board: whole number × step ≈ the original weight.")], size=14)
code(s, 7.9, Y0, X1 - 7.9, 3.1, "weights:  0.29  -0.12  0.031\n\nlargest:  0.29\nstep:     0.29 / 127 = 0.00228\n\n"
                                "stored:   127   -53    14\nback:     0.290 -0.121 0.032", size=12, title="One neuron, 8 bits")
box(s, 7.9, Y0 + 3.4, X1 - 7.9, 1.1, fill=PINK, size=13, align=PP_ALIGN.LEFT, margin=0.18,
    label="Each neuron gets its own step, so the ruler fits its weights well.")

s = d.content("What rounding does to the weights",
              notes="These are the 64 weights of one neuron. Grey: the original values. Red: after rounding. With 8 bits you "
                    "can hardly see a difference. With 3 bits all weights land on only 7 levels. Still, the network keeps "
                    "working surprisingly well, as the next slide shows.")
picture(s, IMG + "quant_8bit.png", X0, Y0 + 0.1, w=5.1, caption="8 bits: 255 levels, the dots barely move")
picture(s, IMG + "quant_3bit.png", X0 + 5.5, Y0 + 0.1, w=5.1, caption="3 bits: 7 levels, every weight snaps to one of them")

s = d.content("Results: how far can we round?",
              notes="Accuracy on the 600 test gestures, rounding after training, from the hands-on notebook. 8 bits: no "
                    "visible loss at a quarter of the size. Even 4 and 3 bits hold up for this network. 2 bits falls off a "
                    "cliff: 3 levels is too few. Note: 3 and 4 bits are lucky here; bigger networks usually need 8.")
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, [f"{b} bits" for b, _, _ in QUANT], [("accuracy (%)", [a for _, a, _ in QUANT])],
      X0, Y0, 6.3, 4.5, colors=(RED,), vmin=0, vmax=100, title="Accuracy on 600 test gestures (%)")
table(s, [["Bits", "Size", "Accuracy"]] + [[b, f"{kb} KB", f"{a}%"] for b, a, kb in QUANT], x=8.9, y=Y0 + 0.2,
      w=X1 - 8.9, row_h=0.55, size=13)

s = d.content("Why 8 bits is the sweet spot on a board",
              notes="On a microcontroller, 8 bits is not only smaller. The processor computes with whole numbers much faster "
                    "and with less energy than with decimals, and 8-bit is what tools for microcontrollers support well. "
                    "Below 8 bits there's a trick: retrain the network while the rounding is switched on, so it learns to "
                    "live with the coarse ruler (quantization-aware training). For our network that brings 2-bit "
                    "weights back to about 96%.")
cards(s, [("4× smaller", "21 KB instead of 84 KB, with almost no loss in accuracy."),
          ("Faster", "Whole-number arithmetic is faster than decimal arithmetic on a small processor."),
          ("Less energy", "Simpler arithmetic and less memory traffic use less battery."),
          ("Even fewer bits?", "Then retrain with the rounding switched on, so the network adapts to the coarse ruler.")],
      cols=2, size=14)

s = d.content("Activity: quantization in the lab",
              notes="10 minutes, station 3 of the lab. Let people find the lowest number of bits with at most 1 point loss. "
                    "Discuss: why does it break down at 2 bits? (Only 3 levels: every weight becomes -step, 0 or +step.) "
                    "Coders can do part 2 of the hands-on notebook instead.")
activity(s, 3, 10, [("Station 3", "Move the bits slider from 32 down to 2."),
                    ("Watch", "the red dots snap to the levels, and the accuracy."),
                    ("Find the limit", "the fewest bits with at most 1 point loss."),
                    ("Coders", "hands-on notebook, part 2: the same in Python.")],
         "Why does the network break down at 2 bits?", pic="quant_3bit.png")

# ============================================================ 05 pruning
d.chapter("05", "Pruning", "Remove what hardly matters")

s = d.content("Most weights are close to zero",
              notes="A histogram of all 21,408 weights of our network by size (sign ignored). Most are very close to zero. "
                    "A weight close to zero multiplies its input by almost nothing, so it barely changes the result. "
                    "That's the idea of pruning: set the smallest weights to exactly zero, and skip them.")
allw = sorted(abs(v) for l in D["baseline"]["layers"] for r in l["W"] for v in r)
edges = [k * 0.025 for k in range(9)] + [10]
labels = [f"{a:.3f}".lstrip("0") + "–" + f"{b:.3f}".lstrip("0") for a, b in zip(edges[:-2], edges[1:-1])] + [">.200"]
counts = [sum(1 for v in allw if a <= v < b) for a, b in zip(edges[:-1], edges[1:])]
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, labels, [("weights", counts)], X0, Y0, 7.4, 4.5, colors=(RED,), fmt='#,##0',
      title="Number of weights by size (sign ignored)")
half = allw[len(allw) // 2]
stat(s, 9.9, Y0 + 0.3, 2.9, f"{half:.3f}", "half of all weights are smaller than this")
stat(s, 9.9, Y0 + 2.0, 2.9, f"{allw[-1]:.2f}", "the largest weight", color=DARK)

s = d.content("Cut the smallest weights",
              notes="The middle layer of our network: 64 × 32 = 2,048 weights, one square each. Red is positive, black "
                    "negative, darker is larger. Right: after removing 90% of the weights of the whole network. The empty "
                    "squares are zeros. A zero needs no multiplication and doesn't need to be stored.")
picture(s, IMG + "prune_0.png", X0, Y0 + 0.1, w=5.1, caption="All 2,048 weights of the middle layer")
picture(s, IMG + "prune_90.png", X0 + 5.5, Y0 + 0.1, w=5.1, caption="90% of the weights removed: the empty squares are zeros")

s = d.content("Cut, then let the network recover",
              notes="Grey: accuracy right after cutting. Up to about 70% nothing happens. At 90% it drops to about 77%. But "
                    "then we retrain briefly: the remaining weights take over the work of the removed ones, and accuracy comes "
                    "back to the original level, even at 95% removed. At 98% there are too few weights left. Like a team "
                    "after a reorganisation: it needs some time to adapt. Measured on the lab's 200 test gestures.")
pr = D["pruning"]
cats = ["0%"] + [f"{round(100 * v)}%" for v in pr["sparsity"]]
pa = D["baseline"]["page_acc"] * 100
chart(s, XL_CHART_TYPE.LINE_MARKERS, cats, [("just cut", [pa] + [100 * v for v in pr["no_retrain"]]),
                                            ("cut, then retrained", [pa] + [100 * v for v in pr["retrained"]])],
      X0, Y0, 7.2, 4.5, colors=(GRAY, RED), vmin=20, vmax=100, labels=False, title="Accuracy (%) by share of weights removed")
points(s, 9.6, Y0 + 0.2, X1 - 9.6, [("Up to 70%", "no loss at all, even without retraining"),
                                    ("90 to 95%", "only works after retraining"),
                                    ("98%", "too few weights left")], size=13)

s = d.content("Zeros are free… almost",
              notes="To skip the zeros, the board must know where the remaining weights are. So for each weight we store its "
                    "position as well as its value: 2 extra bytes. That's why removing 90% of the weights doesn't make the "
                    "model 10 times smaller: 84 KB becomes about 13 KB at 32 bits. Combined with 8-bit numbers: about 7 KB. "
                    "Pruning and quantization work well together.")
vals = ["0.21", "0", "0", "–0.08", "0", "0", "0", "0.15", "0", "0"]
text(s, X0, Y0, 6, 0.4, "Stored as-is: every value, zeros too", size=14, bold=True)
for i, v in enumerate(vals):
    box(s, X0 + i * 0.85, Y0 + 0.5, 0.78, 0.7, fill=LIGHT if v == "0" else PINK, label=v, size=12, font=MONO, radius=0.03)
text(s, X0, Y0 + 1.6, 7, 0.4, "Stored smartly: only the non-zero values, with their position", size=14, bold=True, color=RED)
for i, (p, v) in enumerate([("0", "0.21"), ("3", "–0.08"), ("7", "0.15")]):
    box(s, X0 + i * 2.2, Y0 + 2.1, 0.7, 0.7, fill=LIGHT, label=p, size=12, font=MONO, radius=0.03)
    box(s, X0 + i * 2.2 + 0.75, Y0 + 2.1, 1.15, 0.7, fill=PINK, label=v, size=12, font=MONO, radius=0.03)
text(s, X0, Y0 + 2.9, 7, 0.4, "position (2 bytes) + value", size=12, color=MUTED)
stat(s, X0, Y0 + 3.4, 2.8, "84 KB", "nothing removed", color=DARK, size=32)
stat(s, X0 + 3.0, Y0 + 3.4, 3.2, "≈ 13 KB", "90% removed, 32-bit values", size=32)
stat(s, X0 + 6.5, Y0 + 3.4, 3.8, "≈ 7 KB", "90% removed + 8-bit values", size=32)

s = d.content("Remove weights, or whole neurons?",
              notes="What we did so far is weight pruning: single connections disappear. The network keeps its shape, with "
                    "holes in it. Neuron pruning removes whole neurons with all their connections: the network really "
                    "becomes smaller, and a simple processor gets faster right away, without any special storage tricks. "
                    "It's coarser, so you can remove less.")
for col, (head, body, hl) in enumerate([("Weight pruning", "Removes single connections. Many can go, but you need the "
                                         "position trick to gain anything.", False),
                                        ("Neuron pruning", "Removes whole neurons with all their connections. The network "
                                         "simply gets smaller and faster.", True)]):
    x = X0 + col * 5.5
    text(s, x, Y0, 5, 0.45, head, size=17, bold=True, color=RED if hl else DARK)
    L = [(x + 0.4, Y0 + 0.75 + i * 0.75) for i in range(4)]; R = [(x + 3.4, Y0 + 0.95 + i * 0.75) for i in range(3)]
    gone = {(0, 1), (2, 0), (1, 2), (3, 1), (0, 2)} if not hl else set()
    for i, (ax, ay) in enumerate(L):
        for j, (bx, by) in enumerate(R):
            if hl and (i == 2 or j == 1): continue
            if (i, j) in gone: continue
            arrow(s, ax + 0.25, ay + 0.25, bx, by + 0.25, color=GRAY, width=1.25, head=False)
    for i, (ax, ay) in enumerate(L):
        box(s, ax, ay, 0.5, 0.5, fill=LIGHT if (hl and i == 2) else RED, line=GRAY if (hl and i == 2) else None, shape=MSO_SHAPE.OVAL)
    for j, (bx, by) in enumerate(R):
        box(s, bx, by, 0.5, 0.5, fill=LIGHT if (hl and j == 1) else RED, line=GRAY if (hl and j == 1) else None, shape=MSO_SHAPE.OVAL)
    text(s, x, Y0 + 3.9, 5, 0.8, body, size=13)

s = d.content("Activity: pruning in the lab",
              notes="10 minutes, station 4. Move the slider step by step and compare 'just cut' with 'cut, then retrained'. "
                    "Ask: how far can you go? Why does retraining help? Coders: part 3 of the hands-on notebook, where they "
                    "run the retraining themselves (about half a minute).")
activity(s, 4, 10, [("Station 4", "Move the slider: 50%, 70%, 90%, 95%, 98%."),
                    ("Compare", "just cut and cut-then-retrained."),
                    ("Watch the map", "which weights survive?"),
                    ("Coders", "hands-on notebook, part 3: prune and retrain.")],
         "Why can the network recover after retraining, and why not at 98%?", pic="prune_90.png")

# ============================================================ 06 distillation
d.chapter("06", "Distillation", "A small student learns from a big teacher")

s = d.content("A teacher and a student",
              notes="A different idea: instead of shrinking our network, we train a new, much smaller one. The trick is in how "
                    "we train it. First we train a big, accurate network, the teacher. It's too big and slow for the board, "
                    "but that doesn't matter: it only runs on the laptop, during training. Then the small student learns "
                    "from the teacher's answers.")
t, st = D["teacher"], D["distillation"]
box(s, X0, Y0 + 0.4, 3.6, 3.0, fill=DARK, label=[[("Teacher", {"bold": True, "size": 20, "color": WHITE})], "",
    f"{t['params']:,} numbers", f"{t['test_acc'] * 100:.1f}% accurate", "about 26× the work per gesture", "runs on the laptop only"],
    size=13, color=WHITE)
arrow(s, X0 + 3.75, Y0 + 1.9, X0 + 6.4, Y0 + 1.9, color=RED, width=3)
text(s, X0 + 3.75, Y0 + 1.25, 2.65, 0.6, "its full opinion", size=14, bold=True, color=RED, align=PP_ALIGN.CENTER)
text(s, X0 + 3.75, Y0 + 2.05, 2.65, 0.6, "“mostly a wave, a bit like a circle”", size=12, italic=True, color=MUTED, align=PP_ALIGN.CENTER)
box(s, X0 + 6.55, Y0 + 0.9, 2.3, 2.0, fill=RED, label=[[("Student", {"bold": True, "size": 18})], "",
    f"{st['student_params']:,} numbers", "fits on the board"], size=13, color=WHITE)
text(s, X0, Y0 + 3.85, X1 - X0, 0.6, "Like a master teaching an apprentice: not only the answer, but also how sure it is and what it looks like.",
     size=14)

s = d.content("The right answer, or the teacher's opinion?",
              notes="A normal label only says: this is a punch. 100% punch, 0% everything else. The teacher's answer says more: "
                    "50% punch, 41% lift, a little of the rest. That tells the student that this particular punch looks a "
                    "bit like a lift, and that punch and lift are related gestures. Hinton called this dark knowledge: the "
                    "information hidden in the small percentages.")
text(s, X0, Y0, 4, 0.4, "Label from the data", size=15, bold=True)
for i, g in enumerate(G):
    y = Y0 + 0.6 + i * 0.55
    text(s, X0, y, 1.0, 0.4, g, size=12)
    box(s, X0 + 1.05, y + 0.05, 2.6 if i == 0 else 0.03, 0.3, fill=RED if i == 0 else GRAY, shape=MSO_SHAPE.RECTANGLE)
    text(s, X0 + 3.7, y, 0.7, 0.4, "100%" if i == 0 else "0%", size=12)
text(s, X0, Y0 + 3.5, 4.3, 0.9, "Only says what the right answer is.", size=13, color=MUTED)
picture(s, IMG + "teacher_T4.png", X0 + 4.9, Y0, w=5.7, caption="The teacher's opinion on the same punch (lab station 5)")

s = d.content("Temperature: turn up the hints",
              notes="Usually the teacher is very sure: 99.9% for one gesture, the hints are invisible. Temperature is a knob "
                    "that softens the answers so the small percentages become visible. Same teacher, same gesture: at "
                    "temperature 1 almost everything goes to one answer; at temperature 4 you see the second and third "
                    "choices. During training we use temperature 4.")
n_ex = [i for i in range(len(D["test"]["y"])) if i % 4 == 0][:40]
# a gesture the teacher is sure about at T=1 whose runner-up shows clearly at T=4
sure = [i for i in n_ex if max(softmax(D["test"]["teacher_logits"][i])) >= 0.9]
ex = max(sure, key=lambda i: sorted(softmax(D["test"]["teacher_logits"][i], 4))[-2])
z = D["test"]["teacher_logits"][ex]
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, G, [("temperature 1", [100 * v for v in softmax(z, 1)]),
                                             ("temperature 4", [100 * v for v in softmax(z, 4)])],
      X0, Y0, 7.0, 4.5, colors=(DARK, RED), vmin=0, vmax=100, fmt='0', title=f"The teacher on one {G[D['test']['y'][ex]]} gesture (%)")
points(s, 9.5, Y0 + 0.2, X1 - 9.5, [("Temperature 1", "the teacher looks certain"), ("Temperature 4", "the hints become visible"),
                                    ("In training", "the student copies the softened answers")], size=13)

s = d.content("The student learns from both",
              notes="During training, the student gets two kinds of feedback for every example: how far it is from the right "
                    "answer, and how far it is from the teacher's softened opinion. We weigh them half and half. The teacher "
                    "itself doesn't learn anything anymore; it only gives its opinion.")
box(s, X0, Y0 + 0.2, 2.6, 1.0, fill=LIGHT, label="A gesture", size=14, bold=True)
box(s, X0 + 3.4, Y0 - 0.1, 2.6, 0.9, fill=DARK, label="Teacher", size=14, bold=True, color=WHITE)
box(s, X0 + 3.4, Y0 + 1.1, 2.6, 0.9, fill=RED, label="Student", size=14, bold=True, color=WHITE)
arrow(s, X0 + 2.65, Y0 + 0.5, X0 + 3.35, Y0 + 0.35); arrow(s, X0 + 2.65, Y0 + 0.9, X0 + 3.35, Y0 + 1.5)
box(s, X0 + 6.8, Y0 - 0.1, 3.8, 0.9, fill=PINK, label="½ × “match the teacher's opinion”", size=13)
box(s, X0 + 6.8, Y0 + 1.1, 3.8, 0.9, fill=PINK, label="½ × “match the right answer”", size=13)
arrow(s, X0 + 6.05, Y0 + 0.35, X0 + 6.75, Y0 + 0.35); arrow(s, X0 + 6.05, Y0 + 1.55, X0 + 6.75, Y0 + 1.55)
box(s, X0 + 6.8, Y0 + 2.5, 3.8, 0.9, fill=RED, label="nudge the student's weights", size=13, bold=True, color=WHITE)
arrow(s, X0 + 8.7, Y0 + 2.05, X0 + 8.7, Y0 + 2.45)
text(s, X0, Y0 + 3.0, 6.3, 1.4, ["The teacher doesn't change.", "Only the student's weights are nudged, using both kinds of feedback."],
     size=14, spacing=6)

s = d.content("When does the teacher help?",
              notes=f"Experiment: the same small student ({st['student_params']:,} numbers), trained alone or with the teacher, "
                    "with 20, 40, 80 or all 560 examples per gesture. Average of 3 runs, 600 test gestures. With few "
                    "examples the teacher helps 1 to 2 points. With plenty of examples the student does just as well alone. "
                    "That's the realistic case: when you record your own gestures, you won't record 560 of each.")
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, [f"{n} per gesture" for n in st["per_class"]],
      [("alone", [100 * v for v in st["no_teacher"]]), ("with the teacher", [100 * v for v in st["with_teacher"]])],
      X0, Y0, 7.4, 4.5, colors=(GRAY, RED), vmin=70, vmax=100, title="Small student: accuracy (%) on 600 test gestures")
points(s, 9.8, Y0 + 0.2, X1 - 9.8, [("Few examples", "the teacher's hints help"), ("Many examples", "no real difference"),
                                    ("Recording your own", "you usually have few")], size=13)

s = d.content("Activity: distillation in the lab",
              notes="10 minutes, station 5. Browse examples, turn the temperature up, find examples where the teacher "
                    "hesitates. Which gestures does it confuse? (Often punch and lift, or circle and wave.) Coders: part 4 of "
                    "the notebook trains a student alone and with the teacher (about 20 seconds).")
activity(s, 5, 10, [("Station 5", "Browse examples with ‹ and ›."), ("Turn up", "the temperature and watch the bars."),
                    ("Find", "gestures the teacher confuses."), ("Coders", "hands-on notebook, part 4.")],
         "Which gestures look alike to the teacher? Why would that be?", pic="teacher_T4.png")

# ============================================================ 07 together
d.chapter("07", "All together", "From 84 KB to the board")

s = d.content("The full recipe",
              notes="For the model on the demo board, the three techniques were combined in this order. First distill into a smaller "
                    "student. Then prune it and let it recover. Then store it in 8 bits. Finally the network is written out "
                    "as C code (model_data.h), which the Arduino program includes. The result: about 7.7 KB, 96% accurate.")
steps = [("Big teacher", "trained on the laptop", DARK), ("Distill", "into a small student", RED), ("Prune", "and retrain", RED),
         ("Quantize", "to 8 bits", RED), ("Export", "as C code", LIGHT), ("Arduino", "runs it", TEACH)]
for i, (h, b, col) in enumerate(steps):
    x = X0 + i * 1.8
    box(s, x, Y0 + 0.6, 1.5, 1.5, fill=col, label=[[(h, {"bold": True})], b], size=12,
        color=DARK if col == LIGHT else WHITE)
    if i: arrow(s, x - 0.28, Y0 + 1.35, x - 0.03, Y0 + 1.35)
stat(s, X0, Y0 + 2.7, 3.0, "84 KB", "the network we started with", color=DARK)
arrow(s, X0 + 2.7, Y0 + 3.15, X0 + 3.7, Y0 + 3.15, color=RED, width=3)
stat(s, X0 + 4.0, Y0 + 2.7, 3.0, "7.7 KB", "after the full recipe")
stat(s, X0 + 7.3, Y0 + 2.7, 3.3, "96%", "accurate, as good as before", color=DARK)

s = d.content("Result: 11× smaller, just as accurate",
              notes="The numbers of the model on the demo board. 11 times smaller, accuracy within the noise of "
                    "the original. On the board one prediction takes under a millisecond (about 450 microseconds), and the "
                    "weights take less than 1% of the 1 MB program storage. The challenge is met.")
stat(s, X0, Y0, 3.3, "11×", "smaller than the original", size=54)
stat(s, X0 + 3.6, Y0, 3.3, "< 1%", "of the board's program storage", color=DARK, size=54)
stat(s, X0 + 7.2, Y0, 3.5, "< 1 ms", "per gesture on the board", color=DARK, size=54)
table(s, [["", "Size", "Accuracy"], ["Original network", "84 KB", "96.2%"], ["After the full recipe", "7.7 KB", "about 96%"],
          ["Goal", "≤ 10 KB", "≥ 95.2%"]], y=Y0 + 2.2, row_h=0.55, size=14, col_w=[4.68, 3.0, 3.0])

s = d.content("The challenge: your turn",
              notes="15 minutes. Station 6 combines bits and pruning, live, without retraining. Level 1: get under 10 KB "
                    "with at most 1 point loss (3 bits will do it). Level 2: do it with 8 bits, the format the board's code "
                    "uses: that's not possible without retraining, which is exactly why the full recipe retrains after "
                    "pruning. Coders: part 5 of the notebook does it with retraining. Then switch to the live demo.")
activity(s, 6, 15, [("Level 1", "Under 10 KB with at most 1 point loss."), ("Level 2", "The same, with 8 bits."),
                    ("Notebook, part 5", "Prune, retrain and quantize in code."),
                    ("Compare", "What does retraining change?")],
         "Why is level 2 impossible without retraining?")

s = d.content("Live demo: the compressed model on the board",
              notes="Back to the board from the start of the day. The model on it is the 7.7 KB version from the full "
                    "recipe: a student with 24 and 12 hidden neurons, pruned and stored as int8. Show again that it recognises "
                    "the gestures, and point at the timing in the Serial Monitor. Optional: open model_data.h in the "
                    "Arduino IDE: the whole network is a list of whole numbers (int8), plus a few scale factors per layer, "
                    "like the steps on the quantization slide.")
points(s, X0, Y0, 5.6, [("The same board", "now running the 7.7 KB network."), ("Make gestures", "and watch the answers and the timing."),
                        ("Look inside", "model_data.h: the network as a list of whole numbers."),
                        ("Everything local", "no internet, no laptop needed after flashing.")], size=14)
code(s, 8.0, Y0, X1 - 8.0, 3.2, "// layer 1: 300 x 24 weights\nconst int8_t kW0_q[7200] = {\n  -28, -3, 15, -51,\n  -34, 42, -49, 23,\n  ...\n};",
     size=12, title="model_data.h (start)")
text(s, 8.0, Y0 + 3.35, X1 - 8.0, 0.6, "The student has 24 and 12 hidden neurons; every weight is one byte.", size=11,
     italic=True, color=MUTED)

s = d.table_slide("Cheat sheet", "Three ways to make a neural network smaller",
                  notes="Summary to hand out or leave on screen during the recap.")
table(s, [["Technique", "What it does", "Gain on our network", "Watch out for"],
          ["Quantization", "Fewer bits per weight (rounding)", "4× smaller at 8 bits, no loss", "Below 8 bits: retrain with rounding"],
          ["Pruning", "Removes the smallest weights", "90% of weights gone, no loss", "Needs retraining; positions cost bytes"],
          ["Distillation", "Small student copies a big teacher", "+1 to 2 points with little data", "Needs a good teacher first"],
          ["Together", "Distill → prune → quantize", "84 KB → 7.7 KB, 96%", "Retrain after each step"]],
      y=2.45, col_w=[2.1, 3.0, 2.85, 2.73], row_h=0.75, size=13)

s = d.content("Check yourself",
              notes="Answers: 1) on the device itself, where the data is measured; fast, private, offline, low energy. "
                    "2) 21,509 numbers × 4 bytes. 3) it rounds every weight to fewer levels, so each needs fewer bits; 8 "
                    "bits = 4× smaller. 4) the remaining weights get time to take over the work of the removed ones. 5) its "
                    "opinion contains extra information (which gestures look alike); most useful with few examples. "
                    "Let pairs discuss for 3 minutes, then go through them together.")
for i, q in enumerate(["What does “AI on the edge” mean, and why would you want it?",
                       "Why is our network 84 KB?",
                       "What does quantization do, and what does 8 bits gain us?",
                       "Why does a pruned network need retraining?",
                       "Why does a student learn more from a teacher than from labels alone?"]):
    box(s, X0, Y0 + i * 0.92, 0.6, 0.6, fill=RED, label=str(i + 1), size=15, color=WHITE, bold=True, shape=MSO_SHAPE.OVAL, margin=0)
    text(s, X0 + 0.85, Y0 + i * 0.92 + 0.08, X1 - X0 - 0.85, 0.5, q, size=16)

s = d.content("Where to go next",
              notes="Going deeper: retrain while rounding (quantization-aware training), remove whole neurons, and turn "
                    "the network into C code for the board. Toolkits such as LiteRT for Microcontrollers (formerly "
                    "TensorFlow Lite Micro) do quantization and export for you. And with your own board you can record "
                    "your own gestures and train on those.")
cards(s, [("Go deeper", "Retrain while rounding, remove whole neurons, and turn the network into C code for the board."),
          ("Real tools", "Toolkits for microcontrollers, such as LiteRT for Microcontrollers, quantize and export models for you."),
          ("Your own gestures", "Record your own gestures with the board and train a network that knows how you move.")],
      h=2.8, cols=3, size=14)

d.save(str(HERE / "AI_on_the_Edge_beginner.pptx"))
print("slides:", len(d.prs.slides))
