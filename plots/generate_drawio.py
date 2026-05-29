#!/usr/bin/env python3
"""
Generate draw.io XML for FairGIN paper figures.
  fairgin_overall.drawio  – double-column overall framework
  fairgin_esit.drawio     – single-column ESIT detail
"""
import os, math, html as _html

def _esc(s): return _html.escape(str(s), quote=True)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
os.makedirs(OUT, exist_ok=True)

# ── Color palette (Nature-level) ──────────────────────────────────────────────
BL  = "#1565C0"; BL_L = "#DDEEFF"; BL_S = "#0D3B7A"   # existing / L_obs
OR  = "#D84315"; OR_L = "#FDECD8"; OR_S = "#8D2B0A"   # new / L_sim
AM  = "#E65C00"; AM_L = "#FFF3E0"; AM_S = "#BF4900"   # ESIT
TL  = "#00695C"; TL_L = "#D4EDE9"; TL_S = "#00332E"   # GCN
GR  = "#2E7D32"; GR_L = "#DFF0DF"; GR_S = "#1A4D1D"   # KT / gate
PU  = "#5E1A8A"; PU_L = "#F0E4FA"; PU_S = "#3A0D5A"   # L_fair / composite
GY  = "#607D8B"; GY_L = "#ECEFF1"; GY_S = "#37474F"   # sections / text
DK  = "#1A237E"                                         # titles


# ── Core builder ──────────────────────────────────────────────────────────────
class DIO:
    def __init__(self):
        self._c = []; self._n = 1

    def _id(self): self._n += 1; return str(self._n)

    def box(self, x, y, w, h, label="", fill="#fff", stroke=GY, fc=DK,
            fs=11, bold=False, rounded=2, sw=1.5, dashed=0, opacity=100):
        i = self._id()
        st = (f"rounded={rounded};whiteSpace=wrap;html=1;"
              f"fillColor={fill};strokeColor={stroke};strokeWidth={sw};"
              f"fontColor={fc};fontSize={fs};fontStyle={'1' if bold else '0'};"
              f"dashed={dashed};opacity={opacity};")
        self._c.append(dict(id=i, val=label, st=st, x=x, y=y, w=w, h=h))
        return i

    def node(self, cx, cy, r, label="", fill=BL, stroke=BL_S, fc="#fff", fs=9, sw=1.5):
        i = self._id()
        st = (f"ellipse;whiteSpace=wrap;html=1;fillColor={fill};"
              f"strokeColor={stroke};fontColor={fc};fontSize={fs};strokeWidth={sw};")
        self._c.append(dict(id=i, val=label, st=st,
                            x=cx-r, y=cy-r, w=2*r, h=2*r))
        return i

    def txt(self, x, y, w, h, label, fs=11, fc=GY, bold=False, align="center"):
        i = self._id()
        st = (f"text;html=1;strokeColor=none;fillColor=none;"
              f"align={align};verticalAlign=middle;whiteSpace=wrap;"
              f"fontColor={fc};fontSize={fs};fontStyle={'1' if bold else '0'};")
        self._c.append(dict(id=i, val=label, st=st, x=x, y=y, w=w, h=h))
        return i

    def arr(self, src, tgt, label="", color=GY, fc=GY, fs=9,
            ex=1, ey=0.5, nx=0, ny=0.5, dashed=0, sw=1.5):
        i = self._id()
        st = (f"edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;"
              f"strokeColor={color};fontColor={fc};fontSize={fs};"
              f"strokeWidth={sw};dashed={dashed};endArrow=block;endFill=1;"
              f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
              f"entryX={nx};entryY={ny};entryDx=0;entryDy=0;")
        self._c.append(dict(id=i, val=label, st=st,
                            src=src, tgt=tgt, edge=True))
        return i

    def ln(self, x1, y1, x2, y2, color=GY_L, sw=1, dashed=0):
        i = self._id()
        st = (f"endArrow=none;html=1;strokeColor={color};"
              f"strokeWidth={sw};dashed={dashed};")
        self._c.append(dict(id=i, st=st, edge=True, line=True,
                            x1=x1, y1=y1, x2=x2, y2=y2))
        return i

    def xml(self, pw=1800, ph=900):
        rows = [
            '<mxfile host="app.diagrams.net" version="21.0.0">',
            '  <diagram name="Page-1" id="fairgin-diagram">',
            f'    <mxGraphModel dx="1422" dy="762" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" pageWidth="{pw}" pageHeight="{ph}" math="0" shadow="0">',
            '      <root>',
            '        <mxCell id="0"/>',
            '        <mxCell id="1" parent="0"/>',
        ]
        for c in self._c:
            if c.get('edge'):
                if c.get('line'):
                    rows.append(
                        f'        <mxCell id="{c["id"]}" value="" style="{c["st"]}"'
                        f' edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                        f'<mxPoint x="{c["x1"]}" y="{c["y1"]}" as="sourcePoint"/>'
                        f'<mxPoint x="{c["x2"]}" y="{c["y2"]}" as="targetPoint"/>'
                        f'</mxGeometry></mxCell>')
                else:
                    rows.append(
                        f'        <mxCell id="{c["id"]}" value="{_esc(c.get("val",""))}"'
                        f' style="{c["st"]}" edge="1" source="{c["src"]}"'
                        f' target="{c["tgt"]}" parent="1">'
                        f'<mxGeometry relative="1" as="geometry"/></mxCell>')
            else:
                rows.append(
                    f'        <mxCell id="{c["id"]}" value="{_esc(c["val"])}"'
                    f' style="{c["st"]}" vertex="1" parent="1">'
                    f'<mxGeometry x="{c["x"]}" y="{c["y"]}" width="{c["w"]}"'
                    f' height="{c["h"]}" as="geometry"/></mxCell>')
        rows += ['      </root>', '    </mxGraphModel>', '  </diagram>', '</mxfile>']
        return '\n'.join(rows)

    def save(self, path, pw=1800, ph=900):
        with open(path, 'w', encoding='utf-8') as f:
            f.write(self.xml(pw, ph))
        print(f'Saved {path}')


# ══════════════════════════════════════════════════════════════════════════════
# Figure 1 – Overall Framework (double-column: 1440 × 660)
# ══════════════════════════════════════════════════════════════════════════════
def fig1():
    d = DIO()
    PAD = 18  # outer padding

    # ── A. Input graph section (x 18-290) ────────────────────────────────────
    sx = PAD; sy = PAD; sw_a = 272; sh = 624
    d.box(sx, sy, sw_a, sh, fill=GY_L, stroke=GY, rounded=3, sw=1)
    d.txt(sx, sy+4, sw_a, 26, "Expanding Bike-Sharing Graph", fs=12, fc=DK, bold=True)

    # Station graph topology – existing (blue) + new (orange)
    R = 14
    ex = [(95,100),(160,75),(220,115),(80,185),(158,170),(228,195),(110,265),(195,260)]
    nw = [(75,360),(170,380),(240,345)]

    # draw edges among existing nodes
    edges_ex = [(0,1),(1,2),(0,3),(1,4),(2,5),(3,4),(4,5),(4,6),(5,7),(6,7)]
    for a, b in edges_ex:
        d.ln(ex[a][0]+sx, ex[a][1]+sy+30,
             ex[b][0]+sx, ex[b][1]+sy+30, color="#B0BEC5", sw=1.2)

    # edges existing → new
    edges_en = [(3,0),(6,0),(4,1),(7,1),(5,2),(7,2)]
    for a, b in edges_en:
        d.ln(ex[a][0]+sx, ex[a][1]+sy+30,
             nw[b][0]+sx, nw[b][1]+sy+30, color="#FFCCBC", sw=1.2)

    # draw existing nodes
    ex_ids = []
    for cx, cy in ex:
        nid = d.node(cx+sx, cy+sy+30, R, fill=BL, stroke=BL_S)
        ex_ids.append(nid)

    # draw new nodes
    nw_ids = []
    for cx, cy in nw:
        nid = d.node(cx+sx, cy+sy+30, R, fill=OR, stroke=OR_S)
        nw_ids.append(nid)

    # Feature labels
    d.box(sx+5, sy+420, sw_a-10, 110,
          "<b>Node Features</b><br/>"
          "<font style='font-size:10px'>"
          "· POI category distribution<br/>"
          "· Road network &amp; weather<br/>"
          "· Taxi flow (demand proxy)<br/>"
          "· Census income (ACS)<br/>"
          "<font color='#1565C0'>+ Temporal history <i>x</i><sup>tp</sup> (V<sub>A</sub> only)</font>"
          "</font>",
          fill="#fff", stroke=BL_L, fc=GY_S, fs=11, rounded=2, sw=1)

    # Legend
    d.node(sx+14, sy+sh-40, 8, fill=BL, stroke=BL_S)
    d.txt(sx+26, sy+sh-48, 80, 18, "Existing (V<sub>A</sub>)", fs=9, fc=GY_S)
    d.node(sx+14, sy+sh-22, 8, fill=OR, stroke=OR_S)
    d.txt(sx+26, sy+sh-30, 80, 18, "New (V<sub>B</sub>)", fs=9, fc=GY_S)

    # ── B. Feature Encoding (x 308-480) ──────────────────────────────────────
    bx = 308
    d.box(bx, sy, 170, sh, fill="#FAFAFA", stroke=GY_L, rounded=3, sw=1)
    d.txt(bx, sy+4, 170, 26, "Feature Encoding", fs=12, fc=DK, bold=True)

    # MLP-ctx block
    mlp = d.box(bx+10, sy+50, 150, 70,
                "<b>MLP</b><br/><font style='font-size:9px'>Location features<br/>"
                "<i>h</i><sup>ctx</sup> ∈ ℝ<sup>d</sup></font>",
                fill=BL_L, stroke=BL, fc=BL_S, fs=11, rounded=2)

    # GRU block (existing only)
    gru = d.box(bx+10, sy+138, 150, 70,
                "<b>GRU</b><br/><font style='font-size:9px'>Temporal sequence<br/>"
                "<i>x</i><sup>tp</sup> (V<sub>A</sub> only)</font>",
                fill=BL_L, stroke=BL, fc=BL_S, fs=11, rounded=2)

    # Concat → embedding
    emb = d.box(bx+10, sy+236, 150, 55,
                "<b>Concat</b><br/><font style='font-size:9px'>"
                "<i>h</i><sup>A</sup> = [<i>h</i><sup>ctx</sup>; GRU(<i>x</i><sup>tp</sup>)]<br/>"
                "<i>h</i><sup>B</sup> = <i>h</i><sup>ctx</sup></font>",
                fill=BL_L, stroke=BL, fc=BL_S, fs=10, rounded=2)

    d.arr(mlp, emb, ex=0.5, ey=1, nx=0.35, ny=0, color=BL)
    d.arr(gru, emb, ex=0.5, ey=1, nx=0.65, ny=0, color=BL)

    # GCN block
    gcn_box = d.box(bx+10, sy+315, 150, 80,
                    "<b>GCN (L layers)</b><br/>"
                    "<font style='font-size:9px'>"
                    "H<sup>(l+1)</sup>=σ(ÂH<sup>(l)</sup>W<sup>(l)</sup>)<br/>"
                    "Message passing on G'</font>",
                    fill=TL_L, stroke=TL, fc=TL_S, fs=10, rounded=2)
    d.arr(emb, gcn_box, color=TL)

    # Section arrow out
    sec_b_out = gcn_box

    # ── C. ESIT module (x 488-690) ───────────────────────────────────────────
    cx0 = 488
    esit_bg = d.box(cx0, sy, 200, sh, fill=AM_L, stroke=AM, rounded=3, sw=2)
    d.txt(cx0, sy+4, 200, 26, "ESIT  (training only)", fs=12, fc=AM, bold=True)

    # Step 1: sample
    s1 = d.box(cx0+10, sy+50, 180, 62,
               "① <b>Sample</b><br/>"
               "<font style='font-size:9px'>ρ=15% of V<sub>A</sub> → V<sub>B</sub>'<br/>"
               "Uniform random per epoch</font>",
               fill="#FFFDE7", stroke=AM, fc=AM_S, fs=11, rounded=2)

    # Step 2: mask
    s2 = d.box(cx0+10, sy+128, 180, 62,
               "② <b>Zero Temporal</b><br/>"
               "<font style='font-size:9px'><i>x</i><sub>i</sub><sup>tp</sup> ← <b>0</b>"
               " ∀ i ∈ V<sub>B</sub>'<br/>"
               "Location features intact</font>",
               fill="#FFFDE7", stroke=AM, fc=AM_S, fs=11, rounded=2)

    # Step 3: ground truth
    s3 = d.box(cx0+10, sy+206, 180, 62,
               "③ <b>Ground Truth Retained</b><br/>"
               "<font style='font-size:9px'><i>y</i><sub>i</sub> known → L<sub>sim</sub><br/>"
               "Census join → G<sup>+</sup>/G<sup>-</sup> → L<sub>fair</sub></font>",
               fill="#FFFDE7", stroke=AM, fc=AM_S, fs=11, rounded=2)

    d.arr(s1, s2, ex=0.5, ey=1, nx=0.5, ny=0, color=AM)
    d.arr(s2, s3, ex=0.5, ey=1, nx=0.5, ny=0, color=AM)

    # Mini graph inside ESIT showing V_A' and V_B'
    gx, gy = cx0+15, sy+300
    d.txt(gx, gy, 180, 20, "Training graph G' = (V<sub>A</sub>' ∪ V<sub>B</sub>', E')",
          fs=9, fc=AM_S)
    # V_A' nodes (filled)
    va_pos = [(35,335),(80,315),(125,340),(60,375),(105,380)]
    va_nids = []
    for ex2, ey2 in va_pos:
        nid = d.node(cx0+ex2, sy+ey2, 11, fill=BL, stroke=BL_S)
        va_nids.append(nid)
    # V_B' nodes (hollow orange dashed)
    vb_pos = [(155,330),(165,380)]
    vb_nids = []
    for ex2, ey2 in vb_pos:
        nid = d.node(cx0+ex2, sy+ey2, 11, fill="#ffffff", stroke=AM, sw=2)
        vb_nids.append(nid)
    # edges
    mini_edges = [(0,1),(1,2),(0,3),(1,3),(2,4),(3,4)]
    for a, b in mini_edges:
        d.ln(cx0+va_pos[a][0], sy+va_pos[a][1],
             cx0+va_pos[b][0], sy+va_pos[b][1], color="#90A4AE", sw=1)
    # edges to pseudo-new
    d.ln(cx0+va_pos[2][0], sy+va_pos[2][1],
         cx0+vb_pos[0][0], sy+vb_pos[0][1], color="#FFAB91", sw=1)
    d.ln(cx0+va_pos[4][0], sy+va_pos[4][1],
         cx0+vb_pos[1][0], sy+vb_pos[1][1], color="#FFAB91", sw=1)

    d.txt(cx0+5, sy+415, 95, 14, "● V<sub>A</sub>' (observed)", fs=9, fc=BL)
    d.txt(cx0+100, sy+415, 95, 14, "○ V<sub>B</sub>' (pseudo-new)", fs=9, fc=AM)

    # ── D. Knowledge Transfer (x 698-900) ────────────────────────────────────
    dx = 698
    d.box(dx, sy, 200, sh, fill=GR_L, stroke=GR, rounded=3, sw=2)
    d.txt(dx, sy+4, 200, 26, "Knowledge Transfer", fs=12, fc=GR, bold=True)

    # Attention
    attn = d.box(dx+10, sy+50, 180, 95,
                 "<b>Soft Attention</b><br/>"
                 "<font style='font-size:9px'>"
                 "S<sub>ji</sub> = sim(<i>h</i><sub>j</sub><sup>B</sup>, <i>h</i><sub>i</sub><sup>A</sup>)<br/>"
                 "τ<sub>j</sub> = softplus(<i>w</i>·<i>h</i><sub>j</sub><sup>B</sup>)<br/>"
                 "α<sub>ji</sub> = softmax(S<sub>ji</sub>/τ<sub>j</sub>)</font>",
                 fill="#fff", stroke=GR, fc=GR_S, fs=11, rounded=2)

    # Transfer + orthogonal map
    trans = d.box(dx+10, sy+162, 180, 75,
                  "<b>Transfer + Align</b><br/>"
                  "<font style='font-size:9px'>"
                  "u<sub>j</sub> = Σ α<sub>ji</sub> · <i>h</i><sub>i</sub><sup>A</sup><br/>"
                  "ũ<sub>j</sub> = <b>X</b>u<sub>j</sub> (Cayley transform)</font>",
                  fill="#fff", stroke=GR, fc=GR_S, fs=11, rounded=2)

    # Gate
    gate = d.box(dx+10, sy+253, 180, 85,
                 "<b>Adaptive Gate</b><br/>"
                 "<font style='font-size:9px'>"
                 "g<sub>j</sub> = σ(W<sub>g</sub>[<i>h</i><sub>j</sub><sup>B</sup>; ũ<sub>j</sub>])<br/>"
                 "f<sub>j</sub> = g<sub>j</sub>⊙ũ<sub>j</sub> + (1-g<sub>j</sub>)⊙<i>h</i><sub>j</sub><sup>B</sup></font>",
                 fill="#fff", stroke=GR, fc=GR_S, fs=11, rounded=2)

    d.arr(attn, trans, ex=0.5, ey=1, nx=0.5, ny=0, color=GR)
    d.arr(trans, gate, ex=0.5, ey=1, nx=0.5, ny=0, color=GR)

    # MLP decoder
    mlp_dec = d.box(dx+10, sy+354, 180, 65,
                    "<b>Shared MLP Decoder</b><br/>"
                    "<font style='font-size:9px'>"
                    "ŷ<sub>i</sub>=MLP(<i>h</i><sub>i</sub><sup>A</sup>)  [V<sub>A</sub>']<br/>"
                    "ŷ<sub>j</sub>=MLP(<b>f</b><sub>j</sub>)  [V<sub>B</sub>']</font>",
                    fill=GR_L, stroke=GR, fc=GR_S, fs=11, rounded=2)
    d.arr(gate, mlp_dec, ex=0.5, ey=1, nx=0.5, ny=0, color=GR)

    # ── E. Loss & Output (x 908-1100) ────────────────────────────────────────
    ex0 = 908
    d.box(ex0, sy, 200, sh, fill="#FAFAFA", stroke=GY_L, rounded=3, sw=1)
    d.txt(ex0, sy+4, 200, 26, "Training Objective", fs=12, fc=DK, bold=True)

    lobs = d.box(ex0+10, sy+50, 180, 75,
                 "<b>L<sub>obs</sub></b><br/>"
                 "<font style='font-size:9px'>"
                 "MSE on V<sub>A</sub>' (existing)<br/>"
                 "Prediction fidelity</font>",
                 fill=BL_L, stroke=BL, fc=BL_S, fs=11, rounded=2)

    lsim = d.box(ex0+10, sy+143, 180, 75,
                 "<b>L<sub>sim</sub></b><br/>"
                 "<font style='font-size:9px'>"
                 "MSE on V<sub>B</sub>' via GT <i>y</i><sub>i</sub><br/>"
                 "Cold-start supervision</font>",
                 fill=OR_L, stroke=OR, fc=OR_S, fs=11, rounded=2)

    lfair = d.box(ex0+10, sy+236, 180, 85,
                  "<b>L<sub>fair</sub></b><br/>"
                  "<font style='font-size:9px'>"
                  "Per-capita gap G<sup>+</sup> vs G<sup>-</sup><br/>"
                  "Income-group parity</font>",
                  fill=PU_L, stroke=PU, fc=PU_S, fs=11, rounded=2)

    comp = d.box(ex0+10, sy+345, 180, 65,
                 "<b>Joint Loss</b><br/>"
                 "<font style='font-size:10px'>"
                 "L = L<sub>obs</sub> + λ<sub>sim</sub>L<sub>sim</sub>"
                 " + λ<sub>fair</sub>L<sub>fair</sub></font>",
                 fill=PU_L, stroke=PU, fc=PU_S, fs=11, rounded=2, sw=2)

    d.arr(lobs, comp, ex=0.5, ey=1, nx=0.3, ny=0, color=BL)
    d.arr(lsim, comp, ex=0.5, ey=1, nx=0.5, ny=0, color=OR)
    d.arr(lfair, comp, ex=0.5, ey=1, nx=0.7, ny=0, color=PU)

    # ── F. Deployment (x 1118-1420) ──────────────────────────────────────────
    fx = 1118
    d.box(fx, sy, 300, sh, fill=AM_L, stroke=AM, rounded=3, sw=1.5)
    d.txt(fx, sy+4, 300, 26, "Deployment (Inference)", fs=12, fc=AM, bold=True)

    # Scoring formula
    score = d.box(fx+15, sy+60, 270, 90,
                  "<b>Income-Weighted Scoring</b><br/>"
                  "<font style='font-size:10px'>"
                  "Score(u<sub>j</sub>) = ŷ<sub>j</sub> · (1 + β · I<sub>j</sub><sup>−</sup>)<br/><br/>"
                  "I<sub>j</sub><sup>−</sup>: low-income indicator<br/>"
                  "β: equity weight</font>",
                  fill="#fff", stroke=AM, fc=AM_S, fs=11, rounded=2)

    # Ranking
    rank = d.box(fx+15, sy+175, 270, 70,
                 "<b>Station Ranking</b><br/>"
                 "<font style='font-size:9px'>"
                 "Top-k selection by Score(u<sub>j</sub>)<br/>"
                 "Prioritizes high-demand low-income areas</font>",
                 fill="#fff", stroke=AM, fc=AM_S, fs=11, rounded=2)
    d.arr(score, rank, ex=0.5, ey=1, nx=0.5, ny=0, color=AM)

    # Outcome boxes
    eq_acc = d.box(fx+15, sy+278, 125, 65,
                   "↑ <b>G<sup>−</sup> Ratio</b><br/>"
                   "<font style='font-size:9px'>Equitable coverage<br/>in low-income areas</font>",
                   fill=PU_L, stroke=PU, fc=PU_S, fs=11, rounded=2)
    eq_dem = d.box(fx+160, sy+278, 125, 65,
                   "↑ <b>Demand Accuracy</b><br/>"
                   "<font style='font-size:9px'>High-potential sites<br/>not missed</font>",
                   fill=GR_L, stroke=GR, fc=GR_S, fs=11, rounded=2)
    d.arr(rank, eq_acc, ex=0.3, ey=1, nx=0.5, ny=0, color=PU)
    d.arr(rank, eq_dem, ex=0.7, ey=1, nx=0.5, ny=0, color=GR)

    # ── Inter-section arrows ──────────────────────────────────────────────────
    d.arr(gcn_box, attn, color=TL, sw=2)
    d.arr(mlp_dec, lobs, color=BL, sw=2)
    d.arr(mlp_dec, lsim, color=OR, sw=2)
    d.arr(mlp_dec, lfair, color=PU, sw=2)
    d.arr(comp, score, color=AM, sw=2)

    # ESIT feeds into GCN (feeds the training graph G')
    d.arr(s3, gcn_box, ex=0, ey=0.5, nx=1, ny=0.5, color=AM, sw=1.5, dashed=1)

    d.save(os.path.join(OUT, 'fairgin_overall.drawio'), pw=1550, ph=750)


# ══════════════════════════════════════════════════════════════════════════════
# Figure 2 – ESIT Detail (single-column: 780 × 560)
# ══════════════════════════════════════════════════════════════════════════════
def fig2():
    d = DIO()
    PAD = 18

    # Title
    d.txt(PAD, PAD, 744, 28,
          "<b>Expansion-Simulated Increment Training (ESIT)</b>",
          fs=15, fc=DK, bold=True)

    R = 13  # node radius

    # ── Panel 1: Original graph G (x 18-220) ─────────────────────────────────
    p1x = PAD; p1y = 55; p1w = 200; p1h = 460
    d.box(p1x, p1y, p1w, p1h, fill=BL_L, stroke=BL, rounded=3, sw=2)
    d.txt(p1x, p1y+4, p1w, 24, "Training Graph G = (V<sub>A</sub>, E)",
          fs=11, fc=BL, bold=True)

    all_pos = [(55,105),(120,80),(175,115),(45,188),(120,175),(185,200),(80,270),(165,265),(108,350)]
    # edges
    all_e = [(0,1),(1,2),(0,3),(1,4),(2,5),(3,4),(4,5),(4,6),(5,7),(6,7),(6,8),(7,8)]
    for a, b in all_e:
        d.ln(p1x+all_pos[a][0], p1y+all_pos[a][1],
             p1x+all_pos[b][0], p1y+all_pos[b][1], color="#90CAF9", sw=1.2)
    # all filled blue
    all_ids = []
    for cx, cy in all_pos:
        nid = d.node(p1x+cx, p1y+cy, R, fill=BL, stroke=BL_S)
        all_ids.append(nid)

    d.txt(p1x+5, p1y+390, p1w-10, 60,
          "<font style='font-size:10px'><b>All</b> nodes have<br/>"
          "temporal history <i>x</i><sup>tp</sup><br/>and location features</font>",
          fs=10, fc=BL_S)

    # ── Step arrow 1 (x 228-292) ─────────────────────────────────────────────
    ar1 = d.box(228, 230, 72, 55,
                "<font style='font-size:9px'>Sample<br/>ρ=15%<br/>Zero <i>x</i><sup>tp</sup></font>",
                fill=AM_L, stroke=AM, fc=AM_S, fs=10, rounded=2, sw=1.5)
    d.ln(218, 257, 228, 257, color=AM, sw=2)
    d.ln(300, 257, 310, 257, color=AM, sw=2)
    # arrowhead triangle (approx)
    d.txt(298, 248, 14, 18, "▶", fs=12, fc=AM)

    # ── Panel 2: ESIT Graph G' (x 310-510) ──────────────────────────────────
    p2x = 310; p2y = 55; p2w = 200; p2h = 460
    d.box(p2x, p2y, p2w, p2h, fill=AM_L, stroke=AM, rounded=3, sw=2)
    d.txt(p2x, p2y+4, p2w, 24,
          "ESIT Graph G' = (V<sub>A</sub>'∪V<sub>B</sub>', E')",
          fs=10, fc=AM, bold=True)

    # V_A' nodes (4 remaining, filled blue)
    va_pos = [(45,105),(110,80),(165,125),(50,200),(135,185),(80,270),(165,260)]
    va_e = [(0,1),(1,2),(0,3),(1,4),(3,5),(4,6),(5,6)]
    for a, b in va_e:
        d.ln(p2x+va_pos[a][0], p2y+va_pos[a][1],
             p2x+va_pos[b][0], p2y+va_pos[b][1], color="#90CAF9", sw=1.2)
    for cx, cy in va_pos:
        d.node(p2x+cx, p2y+cy, R, fill=BL, stroke=BL_S)

    # V_B' nodes (hollow dashed orange = pseudo-new)
    vb_pos = [(155,198),(100,350)]
    for cx, cy in vb_pos:
        d.node(p2x+cx, p2y+cy, R, fill="#FFFFFF", stroke=AM, sw=2.5)
        # cross mark
        d.txt(p2x+cx-7, p2y+cy-8, 14, 16, "✕", fs=11, fc=AM)

    # edges existing → pseudo-new
    d.ln(p2x+va_pos[2][0], p2y+va_pos[2][1],
         p2x+vb_pos[0][0], p2y+vb_pos[0][1], color="#FFCCBC", sw=1.2)
    d.ln(p2x+va_pos[6][0], p2y+va_pos[6][1],
         p2x+vb_pos[1][0], p2y+vb_pos[1][1], color="#FFCCBC", sw=1.2)

    # Annotation: x^tp = 0
    d.box(p2x+10, p2y+290, p2w-20, 35,
          "<font color='#E65C00' style='font-size:10px'>"
          "<i>x</i><sub>i</sub><sup>tp</sup> ← <b>0</b>  (temporal zeroed)</font>",
          fill="#FFFDE7", stroke=AM, fs=10, rounded=1, sw=1)

    # Legend
    d.txt(p2x+5, p2y+390, p2w-10, 65,
          "<font style='font-size:10px'>"
          "<font color='#1565C0'>●</font> V<sub>A</sub>' (observed)<br/>"
          "<font color='#E65C00'>○✕</font> V<sub>B</sub>' (pseudo-new)<br/>"
          "Ground truth <i>y</i><sub>i</sub> retained</font>",
          fs=10, fc=GY_S)

    # ── Step arrow 2 (x 518-580) ─────────────────────────────────────────────
    d.box(518, 195, 68, 60,
          "<font style='font-size:9px'>Compute<br/>supervision<br/>signals</font>",
          fill=GY_L, stroke=GY, fc=GY_S, fs=10, rounded=2, sw=1)
    d.ln(510, 257, 518, 257, color=GY, sw=2)
    d.ln(586, 257, 598, 257, color=GY, sw=2)
    d.txt(585, 248, 14, 18, "▶", fs=12, fc=GY)

    # ── Panel 3: Supervision signals (x 598-778) ─────────────────────────────
    p3x = 598; p3y = 55; p3w = 178; p3h = 460
    d.box(p3x, p3y, p3w, p3h, fill="#FAFAFA", stroke=GY, rounded=3, sw=1.5)
    d.txt(p3x, p3y+4, p3w, 24, "Supervision Signals", fs=12, fc=DK, bold=True)

    lobs = d.box(p3x+10, p3y+48, p3w-20, 85,
                 "<b>L<sub>obs</sub></b><br/>"
                 "<font style='font-size:9px'>"
                 "MSE on V<sub>A</sub>'<br/>"
                 "Accuracy on existing nodes</font>",
                 fill=BL_L, stroke=BL, fc=BL_S, fs=11, rounded=2)

    lsim = d.box(p3x+10, p3y+156, p3w-20, 85,
                 "<b>L<sub>sim</sub></b><br/>"
                 "<font style='font-size:9px'>"
                 "MSE on V<sub>B</sub>'<br/>"
                 "GT <i>y</i><sub>i</sub> → cold-start supervision</font>",
                 fill=OR_L, stroke=OR, fc=OR_S, fs=11, rounded=2)

    lfair = d.box(p3x+10, p3y+264, p3w-20, 95,
                  "<b>L<sub>fair</sub></b><br/>"
                  "<font style='font-size:9px'>"
                  "Census join → G<sup>+</sup>/G<sup>−</sup><br/>"
                  "Income-group parity gap<br/>"
                  "on V<sub>B</sub>'</font>",
                  fill=PU_L, stroke=PU, fc=PU_S, fs=11, rounded=2)

    # Joint loss
    d.box(p3x+10, p3y+382, p3w-20, 55,
          "<b>L = L<sub>obs</sub> + λ<sub>sim</sub>L<sub>sim</sub>"
          " + λ<sub>fair</sub>L<sub>fair</sub></b>",
          fill=PU_L, stroke=PU, fc=PU_S, fs=10, rounded=2, sw=2)

    d.save(os.path.join(OUT, 'fairgin_esit.drawio'), pw=850, ph=620)


if __name__ == '__main__':
    fig1()
    fig2()
    print('\nOpen the .drawio files at  https://app.diagrams.net')
