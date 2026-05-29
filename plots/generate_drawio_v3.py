#!/usr/bin/env python3
"""
Faithful draw.io reproduction of FairGIN.png overall framework.
Output: figures/fairgin_overview.drawio  (1440 × 560)
"""
import os, html as _html

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
os.makedirs(OUT, exist_ok=True)

def _esc(s): return _html.escape(str(s), quote=True)

BL="#1565C0"; BL_L="#DDEEFF"; BL_S="#0D3B7A"
OR="#D84315"; OR_L="#FDECD8"; OR_S="#8D2B0A"
AM="#E65C00"; AM_L="#FFF8F0"; AM_S="#BF4900"
TL="#006064"; TL_L="#E0F7FA"; TL_S="#004D40"
GR="#2E7D32"; GR_L="#E8F5E9"; GR_S="#1B5E20"
PU="#4A148C"; PU_L="#F3E5F5"; PU_S="#6A1B9A"
GY="#607D8B"; GY_L="#ECEFF1"; GY_S="#37474F"
DK="#1A237E"; WH="#FFFFFF"; RD="#B71C1C"

class DIO:
    def __init__(self): self._c=[]; self._n=1
    def _id(self): self._n+=1; return str(self._n)

    def box(self, x,y,w,h, label="", fill=WH, stroke=GY, fc=DK,
            fs=11, bold=False, rounded=2, sw=1.5, dashed=0, valign="top"):
        i=self._id()
        st=(f"rounded={rounded};whiteSpace=wrap;html=1;fillColor={fill};"
            f"strokeColor={stroke};strokeWidth={sw};fontColor={fc};"
            f"fontSize={fs};fontStyle={'1' if bold else '0'};"
            f"dashed={dashed};verticalAlign={valign};")
        self._c.append(dict(id=i,val=label,st=st,x=x,y=y,w=w,h=h))
        return i

    def hdr(self, x,y,w,h, label, fill=DK, fc=WH, fs=11, rounded=2):
        """Solid colored header bar."""
        i=self._id()
        st=(f"rounded={rounded};whiteSpace=wrap;html=1;fillColor={fill};"
            f"strokeColor={fill};strokeWidth=0;fontColor={fc};"
            f"fontSize={fs};fontStyle=1;verticalAlign=middle;")
        self._c.append(dict(id=i,val=label,st=st,x=x,y=y,w=w,h=h))
        return i

    def node(self, cx,cy,r, fill=BL, stroke=BL_S, sw=1.5):
        i=self._id()
        st=(f"ellipse;whiteSpace=wrap;html=1;fillColor={fill};"
            f"strokeColor={stroke};strokeWidth={sw};")
        self._c.append(dict(id=i,val="",st=st,x=cx-r,y=cy-r,w=2*r,h=2*r))
        return i

    def txt(self, x,y,w,h, label, fs=10, fc=GY_S, bold=False, align="center"):
        i=self._id()
        st=(f"text;html=1;strokeColor=none;fillColor=none;align={align};"
            f"verticalAlign=middle;whiteSpace=wrap;fontColor={fc};"
            f"fontSize={fs};fontStyle={'1' if bold else '0'};")
        self._c.append(dict(id=i,val=label,st=st,x=x,y=y,w=w,h=h))
        return i

    def arr(self, src,tgt, color=GY, sw=2, dashed=0,
            ex=1,ey=0.5,nx=0,ny=0.5, label=""):
        i=self._id()
        st=(f"edgeStyle=none;html=1;strokeColor={color};strokeWidth={sw};"
            f"dashed={dashed};endArrow=block;endFill=1;fontColor={color};fontSize=9;"
            f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
            f"entryX={nx};entryY={ny};entryDx=0;entryDy=0;")
        self._c.append(dict(id=i,val=label,st=st,src=src,tgt=tgt,edge=True))
        return i

    def arr_orth(self, src,tgt, color=GY, sw=1.5, dashed=0,
                 ex=1,ey=0.5,nx=0,ny=0.5):
        i=self._id()
        st=(f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;"
            f"strokeColor={color};strokeWidth={sw};dashed={dashed};"
            f"endArrow=block;endFill=1;"
            f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
            f"entryX={nx};entryY={ny};entryDx=0;entryDy=0;")
        self._c.append(dict(id=i,val="",st=st,src=src,tgt=tgt,edge=True))
        return i

    def ln(self, x1,y1,x2,y2, color=GY, sw=1.2, arrow=False, dashed=0):
        i=self._id()
        ea="block" if arrow else "none"
        st=(f"endArrow={ea};endFill=1;html=1;strokeColor={color};"
            f"strokeWidth={sw};dashed={dashed};")
        self._c.append(dict(id=i,val="",st=st,edge=True,line=True,
                            x1=x1,y1=y1,x2=x2,y2=y2))
        return i

    def xml(self, pw, ph):
        rows=[
            '<mxfile host="app.diagrams.net" version="21.0.0">',
            '  <diagram name="Page-1" id="fairgin-overview">',
            f'    <mxGraphModel dx="1422" dy="762" grid="0" gridSize="10" '
            f'guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="0" '
            f'pageScale="1" pageWidth="{pw}" pageHeight="{ph}" math="0" shadow="0">',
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
        rows+=['      </root>','    </mxGraphModel>','  </diagram>','</mxfile>']
        return '\n'.join(rows)

    def save(self, path, pw, ph):
        with open(path,'w',encoding='utf-8') as f:
            f.write(self.xml(pw,ph))
        print(f'Saved {path}')


def overview():
    d = DIO()
    # Layout constants
    SY  = 62   # sections top y
    SH  = 445  # section height
    HDR = 26   # header bar height
    PAD = 8    # inner padding

    # 5 sections: (x, width)
    S = [(10,238),(258,268),(536,242),(788,252),(1050,268)]
    def sx(i): return S[i][0]
    def sw(i): return S[i][1]
    def smid(i): return S[i][0] + S[i][1]//2

    # ── Title ──────────────────────────────────────────────────────────
    d.txt(10, 8, 1308, 28,
          "<b>Overall Framework of FairGIN</b>",
          fs=18, fc=DK, bold=True, align="center")
    d.txt(10, 36, 1308, 18,
          "Fairness-aware demand prediction for expanding bike-sharing systems",
          fs=11, fc=GY, align="center")

    # ══════════════════════════════════════════════════════════════════
    # Section 0 — Input Data
    # ══════════════════════════════════════════════════════════════════
    s0 = d.box(sx(0), SY, sw(0), SH, fill=BL_L, stroke=BL, rounded=3, sw=2)
    d.hdr(sx(0), SY, sw(0), HDR, "① Input Data", fill=DK, fs=12)

    # A. Existing stations
    d.txt(sx(0)+PAD, SY+HDR+6, sw(0)-PAD*2, 16,
          "<b>A.  Existing stations  V<sub>A</sub></b>",
          fs=10, fc=BL_S, align="left", bold=True)

    d.box(sx(0)+PAD, SY+HDR+26, sw(0)-PAD*2, 110,
          "<font style='font-size:9px'>"
          "&#x1F3EA; POI distributions (8 categories)<br/>"
          "&#x1F6E3;  Road network attributes<br/>"
          "&#x1F324;  Weather: temp, precip, wind<br/>"
          "&#x1F695;  Ambient taxi flow (500m radius)<br/>"
          "&#x1F4B0;  Census tract income (ACS 5-yr)</font>",
          fill=WH, stroke=BL, fc=GY_S, fs=10, rounded=2, sw=1)

    d.box(sx(0)+PAD, SY+HDR+142, sw(0)-PAD*2, 32,
          "<font style='font-size:9px'>"
          "&#x1F4CA;  Temporal demand  "
          "x<sub>i</sub><sup>tp</sup> &#x2208; &#x211D;<sup>T&#xD7;d</sup></font>",
          fill=BL_L, stroke=BL, fc=BL_S, fs=10, rounded=2, sw=1)

    # Divider
    d.ln(sx(0)+PAD, SY+HDR+184, sx(0)+sw(0)-PAD, SY+HDR+184, GY, sw=1)

    # B. New stations
    d.txt(sx(0)+PAD, SY+HDR+190, sw(0)-PAD*2, 16,
          "<b>B.  New stations  V<sub>B</sub></b>",
          fs=10, fc=OR_S, align="left", bold=True)

    d.box(sx(0)+PAD, SY+HDR+210, sw(0)-PAD*2, 80,
          "<font style='font-size:9px'>"
          "&#x2714;  Same spatial features as above<br/>"
          "&#x2718;  No temporal history  (x<sub>j</sub><sup>tp</sup>=0)<br/>"
          "&#x2718;  No ridership records</font>",
          fill=WH, stroke=OR, fc=GY_S, fs=10, rounded=2, sw=1)

    d.txt(sx(0)+PAD, SY+SH-48, sw(0)-PAD*2, 42,
          "<font style='font-size:9px' color='#607D8B'>"
          "<i>Cold-start nodes: absent during training,<br/>"
          "appear only at inference time.</i></font>",
          fs=9, fc=GY_S)

    # ══════════════════════════════════════════════════════════════════
    # Section 1 — Station Representation & Graph Construction
    # ══════════════════════════════════════════════════════════════════
    s1 = d.box(sx(1), SY, sw(1), SH, fill=TL_L, stroke=TL, rounded=3, sw=2)
    d.hdr(sx(1), SY, sw(1), HDR,
          "② Station Representation &amp; Graph Construction",
          fill=TL, fs=11)

    # Station encoder V_A
    d.txt(sx(1)+PAD, SY+HDR+6, sw(1)-PAD*2, 14,
          "<b>Station encoder  (V<sub>A</sub>)</b>",
          fs=10, fc=TL_S, align="left", bold=True)

    hw = (sw(1) - PAD*2 - 6) // 2
    e1 = d.box(sx(1)+PAD, SY+HDR+24, hw, 40,
               "MLP(x<sup>sp</sup>)<br/><font style='font-size:9px'>→ h<sup>ctx</sup></font>",
               fill=WH, stroke=TL, fc=TL_S, fs=10, rounded=2, sw=1)
    e2 = d.box(sx(1)+PAD+hw+6, SY+HDR+24, hw, 40,
               "GRU(x<sup>tp</sup>)<br/><font style='font-size:9px'>→ h<sup>gru</sup></font>",
               fill=WH, stroke=TL, fc=TL_S, fs=10, rounded=2, sw=1)
    e3 = d.box(sx(1)+PAD, SY+HDR+74, sw(1)-PAD*2, 26,
               "Concat &#x2192; <b>h<sub>i</sub><sup>A</sup></b> &#x2208; &#x211D;<sup>d</sup>",
               fill=TL_L, stroke=TL, fc=TL_S, fs=10, rounded=2, sw=1.5)
    d.arr_orth(e1, e3, color=TL, sw=1.2, ex=0.5, ey=1, nx=0.35, ny=0)
    d.arr_orth(e2, e3, color=TL, sw=1.2, ex=0.5, ey=1, nx=0.65, ny=0)

    # New station encoder V_B
    d.txt(sx(1)+PAD, SY+HDR+108, sw(1)-PAD*2, 14,
          "<b>New station encoder  (V<sub>B</sub>)</b>",
          fs=10, fc=OR_S, align="left", bold=True)
    d.box(sx(1)+PAD, SY+HDR+126, sw(1)-PAD*2, 26,
          "MLP(x<sup>sp</sup>) &#x2192; <b>h<sub>j</sub><sup>B</sup></b> &#x2208; &#x211D;<sup>d</sup>",
          fill=OR_L, stroke=OR, fc=OR_S, fs=10, rounded=2, sw=1)

    d.ln(sx(1)+PAD, SY+HDR+162, sx(1)+sw(1)-PAD, SY+HDR+162, GY, sw=1)

    # Dynamic Graph Construction
    d.txt(sx(1)+PAD, SY+HDR+168, sw(1)-PAD*2, 14,
          "<b>Dynamic Graph Construction</b>",
          fs=10, fc=TL_S, align="left", bold=True)

    # Mini graph
    gby = SY+HDR+186
    gbx = sx(1)+PAD
    gbw = sw(1)-PAD*2
    d.box(gbx, gby, gbw, 100, fill=WH, stroke=TL, rounded=2, sw=1)
    # nodes inside mini graph
    va_g = [(28,22),(72,12),(130,28),(18,72),(80,58),(138,78),(60,98)]
    vb_g = [(170,48),(175,90)]
    for a,b in [(0,1),(1,2),(0,3),(1,4),(2,5),(3,4),(4,5),(3,6),(4,6)]:
        d.ln(gbx+va_g[a][0],gby+va_g[a][1],
             gbx+va_g[b][0],gby+va_g[b][1],"#80DEEA",sw=1.2)
    d.ln(gbx+va_g[2][0],gby+va_g[2][1],gbx+vb_g[0][0],gby+vb_g[0][1],"#FFCCBC",sw=1.2)
    d.ln(gbx+va_g[5][0],gby+va_g[5][1],gbx+vb_g[1][0],gby+vb_g[1][1],"#FFCCBC",sw=1.2)
    for p,q in va_g: d.node(gbx+p,gby+q,9,fill=BL,stroke=BL_S)
    for p,q in vb_g: d.node(gbx+p,gby+q,9,fill=WH,stroke=OR,sw=2)
    d.txt(gbx+4, gby+82, 100, 14,
          "&#x25CF; V<sub>A</sub>  &#x25CB; V<sub>B</sub>",
          fs=8, fc=GY_S, align="left")

    d.box(sx(1)+PAD, SY+HDR+294, sw(1)-PAD*2, 40,
          "<font style='font-size:9px'>"
          "w(V<sub>A</sub>-V<sub>A</sub>): sim<sub>sp</sub>+dist+sim<sub>tp</sub><br/>"
          "w(V<sub>A</sub>-V<sub>B</sub>): sim<sub>sp</sub>+dist  (no temporal)</font>",
          fill=WH, stroke=TL, fc=GY_S, fs=9, rounded=2, sw=1)

    d.ln(sx(1)+PAD, SY+HDR+342, sx(1)+sw(1)-PAD, SY+HDR+342, GY, sw=1)

    # GCN
    d.txt(sx(1)+PAD, SY+HDR+348, sw(1)-PAD*2, 14,
          "<b>Graph Convolution Layers</b>",
          fs=10, fc=TL_S, align="left", bold=True)
    d.box(sx(1)+PAD, SY+HDR+366, sw(1)-PAD*2, 40,
          "H<sup>(l+1)</sup>=&#x03C3;(&#xC2;H<sup>(l)</sup>W<sup>(l)</sup>)<br/>"
          "<font style='font-size:9px'>L=2 layers on G' (train) / G (infer)</font>",
          fill=WH, stroke=TL, fc=TL_S, fs=10, rounded=2, sw=1)

    # ══════════════════════════════════════════════════════════════════
    # Section 2 — ESIT  (dashed amber border, training only)
    # ══════════════════════════════════════════════════════════════════
    s2 = d.box(sx(2), SY, sw(2), SH, fill=AM_L, stroke=AM, rounded=3, sw=2, dashed=1)
    d.hdr(sx(2), SY, sw(2), HDR,
          "③ Expansion-Simulated Increment Training (ESIT)",
          fill=AM, fs=10)

    # "Training only" badge
    d.box(sx(2)+sw(2)-88, SY+HDR+6, 82, 18, "Training only",
          fill=AM, stroke=AM, fc=WH, fs=9, rounded=3, sw=0)

    st1 = d.box(sx(2)+PAD, SY+HDR+30, sw(2)-PAD*2, 52,
                "<b>① Sample V<sub>B</sub>'</b><br/>"
                "<font style='font-size:9px'>"
                "&#x03C1;=15% of V<sub>A</sub> &#x2192; pseudo-new<br/>"
                "Uniform random each epoch</font>",
                fill=WH, stroke=AM, fc=AM_S, fs=10, rounded=2, sw=1)
    st2 = d.box(sx(2)+PAD, SY+HDR+92, sw(2)-PAD*2, 52,
                "<b>② Mask temporal features</b><br/>"
                "<font style='font-size:9px'>"
                "x<sub>i</sub><sup>tp</sup>&#x2190;<b>0</b>  for i&#x2208;V<sub>B</sub>'<br/>"
                "V<sub>A</sub>'=V<sub>A</sub>&#x2216;V<sub>B</sub>' (remaining set)</font>",
                fill=WH, stroke=AM, fc=AM_S, fs=10, rounded=2, sw=1)
    d.arr_orth(st1, st2, color=AM, sw=1.2, ex=0.5, ey=1, nx=0.5, ny=0)

    # Mini graph G'
    g2y = SY+HDR+154
    g2x = sx(2)+PAD
    g2w = sw(2)-PAD*2
    d.box(g2x, g2y, g2w, 115, fill=WH, stroke=AM, rounded=2, sw=1)
    va2 = [(22,18),(68,8),(138,22),(16,72),(78,56),(148,72),(58,100)]
    vb2 = [(170,45),(175,88)]
    for a,b in [(0,1),(1,2),(0,3),(1,4),(2,5),(3,4),(4,5),(3,6),(4,6)]:
        d.ln(g2x+va2[a][0],g2y+va2[a][1],g2x+va2[b][0],g2y+va2[b][1],"#90CAF9",sw=1.2)
    d.ln(g2x+va2[2][0],g2y+va2[2][1],g2x+vb2[0][0],g2y+vb2[0][1],"#FFCCBC",sw=1.2)
    d.ln(g2x+va2[5][0],g2y+va2[5][1],g2x+vb2[1][0],g2y+vb2[1][1],"#FFCCBC",sw=1.2)
    for p,q in va2: d.node(g2x+p,g2y+q,9,fill=BL,stroke=BL_S)
    for p,q in vb2: d.node(g2x+p,g2y+q,9,fill=WH,stroke=AM,sw=2.5)
    d.txt(g2x+4, g2y+100, g2w-8, 13,
          "&#x25CF; V<sub>A</sub>'  &#x25CB;&#x00D7; V<sub>B</sub>' (zeroed x<sup>tp</sup>)",
          fs=8, fc=GY_S, align="left")

    d.box(sx(2)+PAD, SY+HDR+278, sw(2)-PAD*2, 50,
          "<font style='font-size:9px'>"
          "y<sub>i</sub> retained &#x2192; L<sub>sim</sub> supervision<br/>"
          "Census join &#x2192; G<sup>+</sup>/G<sup>&#x2212;</sup>"
          " &#x2192; L<sub>fair</sub></font>",
          fill=WH, stroke=PU, fc=GY_S, fs=9, rounded=2, sw=1)

    d.txt(sx(2)+PAD, SY+SH-46, sw(2)-PAD*2, 40,
          "<font style='font-size:9px' color='#BF4900'>"
          "<i>ESIT bridges the training-inference<br/>"
          "graph gap (cold-start generalization)</i></font>",
          fs=9, fc=AM_S)

    # ══════════════════════════════════════════════════════════════════
    # Section 3 — Attention-Based Knowledge Transfer
    # ══════════════════════════════════════════════════════════════════
    s3 = d.box(sx(3), SY, sw(3), SH, fill=GR_L, stroke=GR, rounded=3, sw=2)
    d.hdr(sx(3), SY, sw(3), HDR,
          "④ Attention-Based Knowledge Transfer",
          fill=GR, fs=11)

    d.txt(sx(3)+PAD, SY+HDR+6, sw(3)-PAD*2, 14,
          "<b>Similarity attention:</b>",
          fs=10, fc=GR_S, align="left", bold=True)
    d.box(sx(3)+PAD, SY+HDR+24, sw(3)-PAD*2, 68,
          "<font style='font-size:9px'>"
          "S<sub>ji</sub> = sim(h<sub>j</sub><sup>B</sup>, h<sub>i</sub><sup>A</sup>)<br/>"
          "&#x03C4;<sub>j</sub> = softplus(w<sup>&#x22A4;</sup>h<sub>j</sub><sup>B</sup>)"
          "  <i>(temperature scaling)</i><br/>"
          "&#x03B1;<sub>ji</sub> = softmax(S<sub>ji</sub> / &#x03C4;<sub>j</sub>)</font>",
          fill=WH, stroke=GR, fc=GR_S, fs=10, rounded=2, sw=1)

    d.txt(sx(3)+PAD, SY+HDR+100, sw(3)-PAD*2, 14,
          "<b>Transfer and align:</b>",
          fs=10, fc=GR_S, align="left", bold=True)
    d.box(sx(3)+PAD, SY+HDR+118, sw(3)-PAD*2, 58,
          "<font style='font-size:9px'>"
          "u<sub>j</sub> = &#x03A3; &#x03B1;<sub>ji</sub> &#xB7; h<sub>i</sub><sup>A</sup><br/>"
          "&#x0169;<sub>j</sub> = X u<sub>j</sub>"
          "  <i>(orthogonal, Cayley transform)</i></font>",
          fill=WH, stroke=GR, fc=GR_S, fs=10, rounded=2, sw=1)

    d.txt(sx(3)+PAD, SY+HDR+184, sw(3)-PAD*2, 14,
          "<b>Gated fusion:</b>",
          fs=10, fc=GR_S, align="left", bold=True)
    d.box(sx(3)+PAD, SY+HDR+202, sw(3)-PAD*2, 62,
          "<font style='font-size:9px'>"
          "g<sub>j</sub> = &#x03C3;(W<sub>g</sub>"
          "[h<sub>j</sub><sup>B</sup> ; &#x0169;<sub>j</sub>])<br/>"
          "f<sub>j</sub> = g<sub>j</sub>&#x2297;&#x0169;<sub>j</sub>"
          " + (1&#x2212;g<sub>j</sub>)&#x2297;h<sub>j</sub><sup>B</sup></font>",
          fill=WH, stroke=GR, fc=GR_S, fs=10, rounded=2, sw=1)

    d.txt(sx(3)+PAD, SY+HDR+274, sw(3)-PAD*2, 80,
          "<font style='font-size:9px' color='#1B5E20'>"
          "Low &#x03C4;<sub>j</sub>: concentrate on<br/>most similar V<sub>A</sub>' station<br/><br/>"
          "High &#x03C4;<sub>j</sub>: diffuse over<br/>broader neighborhood</font>",
          fs=9, fc=GR_S)

    # ══════════════════════════════════════════════════════════════════
    # Section 4 — Prediction, Fairness & Deployment
    # ══════════════════════════════════════════════════════════════════
    s4 = d.box(sx(4), SY, sw(4), SH, fill=PU_L, stroke=PU, rounded=3, sw=2)
    d.hdr(sx(4), SY, sw(4), HDR,
          "⑤ Prediction, Fairness &amp; Deployment",
          fill=PU, fs=11)

    # Demand prediction
    d.txt(sx(4)+PAD, SY+HDR+6, sw(4)-PAD*2, 14,
          "<b>Demand Prediction:</b>",
          fs=10, fc=PU_S, align="left", bold=True)
    d.box(sx(4)+PAD, SY+HDR+24, sw(4)-PAD*2, 46,
          "<font style='font-size:9px'>"
          "Existing:  &#x0177;<sub>i</sub> = MLP(h<sub>i</sub><sup>A</sup>)<br/>"
          "New:  &#x0177;<sub>j</sub> = MLP(f<sub>j</sub>)</font>",
          fill=WH, stroke=PU, fc=PU_S, fs=10, rounded=2, sw=1)

    d.ln(sx(4)+PAD, SY+HDR+80, sx(4)+sw(4)-PAD, SY+HDR+80, GY, sw=1)

    # Fairness-Aware Optimization
    d.txt(sx(4)+PAD, SY+HDR+86, sw(4)-PAD*2, 14,
          "<b>Fairness-Aware Optimization:</b>",
          fs=10, fc=PU_S, align="left", bold=True)

    l1 = d.box(sx(4)+PAD, SY+HDR+104, sw(4)-PAD*2, 32,
               "L<sub>obs</sub>: MSE on V<sub>A</sub>'  "
               "<font style='font-size:8px'>(prediction fidelity)</font>",
               fill=BL_L, stroke=BL, fc=BL_S, fs=9, rounded=2, sw=1)
    l2 = d.box(sx(4)+PAD, SY+HDR+142, sw(4)-PAD*2, 36,
               "L<sub>sim</sub>: MSE on V<sub>B</sub>' via y<sub>i</sub><br/>"
               "<font style='font-size:8px'>(cold-start supervision)</font>",
               fill=OR_L, stroke=OR, fc=OR_S, fs=9, rounded=2, sw=1)
    l3 = d.box(sx(4)+PAD, SY+HDR+184, sw(4)-PAD*2, 46,
               "L<sub>fair</sub>: G<sup>+</sup>/G<sup>&#x2212;</sup> per-capita gap<br/>"
               "<font style='font-size:8px'>"
               "on V<sub>B</sub>'  (income parity)</font>",
               fill=PU_L, stroke=PU, fc=PU_S, fs=9, rounded=2, sw=1)
    lt = d.box(sx(4)+PAD, SY+HDR+246, sw(4)-PAD*2, 28,
               "<b>L = L<sub>obs</sub> + &#x03BB;<sub>s</sub>L<sub>sim</sub>"
               " + &#x03BB;<sub>f</sub>L<sub>fair</sub></b>",
               fill=PU_L, stroke=PU, fc=PU_S, fs=10, rounded=2, sw=2)
    d.arr_orth(l1, lt, color=BL, sw=1.1, ex=0.5, ey=1, nx=0.2, ny=0)
    d.arr_orth(l2, lt, color=OR, sw=1.1, ex=0.5, ey=1, nx=0.5, ny=0)
    d.arr_orth(l3, lt, color=PU, sw=1.1, ex=0.5, ey=1, nx=0.8, ny=0)

    d.ln(sx(4)+PAD, SY+HDR+284, sx(4)+sw(4)-PAD, SY+HDR+284, GY, sw=1)

    # Deployment score
    d.txt(sx(4)+PAD, SY+HDR+290, sw(4)-PAD*2, 14,
          "<b>Deployment Score:</b>",
          fs=10, fc=AM_S, align="left", bold=True)
    d.box(sx(4)+PAD, SY+HDR+308, sw(4)-PAD*2, 46,
          "Score<sub>j</sub> = &#x0177;<sub>j</sub> + &#x03B1;&#xB7;1[j&#x2208;G<sup>&#x2212;</sup>]<br/>"
          "<font style='font-size:8px'>"
          "Equity bonus for low-income stations</font>",
          fill=AM_L, stroke=AM, fc=AM_S, fs=10, rounded=2, sw=1.5)

    d.txt(sx(4)+PAD, SY+SH-48, sw(4)-PAD*2, 42,
          "<font style='font-size:9px' color='#4A148C'>"
          "<i>Equitable bike-sharing station<br/>"
          "placement recommendations</i></font>",
          fs=9, fc=PU_S)

    # ══════════════════════════════════════════════════════════════════
    # Inter-section arrows — all horizontal, no crossings
    # ══════════════════════════════════════════════════════════════════
    # S0 → S1
    d.arr(s0, s1, color=GY, sw=2.2)
    # S1 → S2
    d.arr(s1, s2, color=TL, sw=2.2)
    # S2 → S3
    d.arr(s2, s3, color=AM, sw=2.2)
    # S3 → S4
    d.arr(s3, s4, color=GR, sw=2.2)

    # Feedback arrow: ESIT (S2) → Graph Construction (S1)
    # Routes BELOW the sections to avoid crossings
    fb_y = SY + SH + 22   # y below all sections
    cx2  = smid(2)         # center x of S2
    cx1  = smid(1)         # center x of S1

    # 3 segments: down from S2 bottom, left, up to S1 bottom
    d.ln(cx2, SY+SH, cx2, fb_y, AM, sw=1.8, dashed=1)
    d.ln(cx2, fb_y, cx1, fb_y, AM, sw=1.8, dashed=1)
    d.ln(cx1, fb_y, cx1, SY+SH, AM, sw=1.8, arrow=True, dashed=1)

    # Label on feedback arrow
    lw=200; lh=18
    d.txt(cx1+(cx2-cx1)//2-lw//2, fb_y+4, lw, lh,
          "<i>Bridge training-inference graph gap</i>",
          fs=9, fc=AM_S, align="center")

    # ══════════════════════════════════════════════════════════════════
    # Bottom caption
    # ══════════════════════════════════════════════════════════════════
    d.txt(10, SY+SH+46, 1308, 18,
          "<font style='font-size:10px' color='#607D8B'>"
          "FairGIN jointly models dynamic expansion, cold-start prediction, "
          "and income-fairness for equitable bike-sharing deployment.</font>",
          fs=10, fc=GY_S, align="center")

    d.save(os.path.join(OUT,'fairgin_overview.drawio'), pw=1330, ph=560)


if __name__ == '__main__':
    overview()
    print('\nOpen at  https://app.diagrams.net')
