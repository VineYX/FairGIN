#!/usr/bin/env python3
"""
FairGIN figures v2 — no crossing arrows, graph nodes in boxes.
  fairgin_fig1.drawio  – Overall Framework  (1280 × 510)
  fairgin_fig2.drawio  – ESIT Detail        (1150 × 510)
"""
import os, html as _html

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
os.makedirs(OUT, exist_ok=True)

def _esc(s): return _html.escape(str(s), quote=True)

BL="#1565C0"; BL_L="#DDEEFF"; BL_S="#0D3B7A"
OR="#D84315"; OR_L="#FDECD8"; OR_S="#8D2B0A"
AM="#E65C00"; AM_L="#FFF3E0"; AM_S="#BF4900"
TL="#00695C"; TL_L="#D4EDE9"; TL_S="#00332E"
GR="#2E7D32"; GR_L="#DFF0DF"; GR_S="#1A4D1D"
PU="#5E1A8A"; PU_L="#F0E4FA"; PU_S="#3A0D5A"
GY="#607D8B"; GY_L="#ECEFF1"; GY_S="#37474F"
DK="#1A237E"; WH="#FFFFFF"

class DIO:
    def __init__(self): self._c=[]; self._n=1
    def _id(self): self._n+=1; return str(self._n)

    def box(self, x,y,w,h, label="", fill=WH, stroke=GY, fc=DK,
            fs=11, bold=False, rounded=2, sw=1.5, dashed=0):
        i=self._id()
        st=(f"rounded={rounded};whiteSpace=wrap;html=1;fillColor={fill};"
            f"strokeColor={stroke};strokeWidth={sw};fontColor={fc};"
            f"fontSize={fs};fontStyle={'1' if bold else '0'};"
            f"dashed={dashed};verticalAlign=top;")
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

    def arr(self, src,tgt, color=GY, sw=1.8, dashed=0,
            ex=1,ey=0.5,nx=0,ny=0.5):
        i=self._id()
        st=(f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;"
            f"strokeColor={color};strokeWidth={sw};dashed={dashed};"
            f"endArrow=block;endFill=1;"
            f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
            f"entryX={nx};entryY={ny};entryDx=0;entryDy=0;")
        self._c.append(dict(id=i,val="",st=st,src=src,tgt=tgt,edge=True))
        return i

    def arr_direct(self, src,tgt, color=GY, sw=2.2,
                   ex=1,ey=0.5,nx=0,ny=0.5):
        """Straight arrow — no routing detour."""
        i=self._id()
        st=(f"edgeStyle=none;html=1;strokeColor={color};strokeWidth={sw};"
            f"endArrow=block;endFill=1;"
            f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
            f"entryX={nx};entryY={ny};entryDx=0;entryDy=0;")
        self._c.append(dict(id=i,val="",st=st,src=src,tgt=tgt,edge=True))
        return i

    def ln(self, x1,y1,x2,y2, color="#90CAF9", sw=1.2):
        i=self._id()
        st=f"endArrow=none;html=1;strokeColor={color};strokeWidth={sw};"
        self._c.append(dict(id=i,val="",st=st,edge=True,line=True,
                            x1=x1,y1=y1,x2=x2,y2=y2))
        return i

    def xml(self, pw, ph):
        rows=[
            '<mxfile host="app.diagrams.net" version="21.0.0">',
            '  <diagram name="Page-1" id="fairgin">',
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


# ─────────────────────────────────────────────────────────────────────────────
# Figure 1 — Overall Framework  (6 sections, left→right, no crossing arrows)
# ─────────────────────────────────────────────────────────────────────────────
def fig1():
    d = DIO()
    Y=15; H=465

    # Section positions: (x, w)
    S=[(15,195),(230,180),(430,175),(625,145),(790,200),(1010,205)]
    def x(i): return S[i][0]
    def w(i): return S[i][1]
    def cx(i): return S[i][0]+S[i][1]//2
    mid_y = Y + H//2

    # ── S0: Input Graph ────────────────────────────────────────────────
    s0=d.box(x(0),Y,w(0),H, fill=BL_L, stroke=BL, rounded=3, sw=2)
    d.txt(x(0),Y+5,w(0),20, "<b>Input Graph G</b>", fs=12, fc=BL)

    # Graph box
    gbox0=d.box(x(0)+8,Y+30,w(0)-16,200, fill=WH, stroke=BL, rounded=2, sw=1)
    ox,oy=x(0)+8,Y+30
    va=[(30,30),(85,15),(155,35),(20,90),(90,75),(160,95),(55,155),(140,150)]
    vb=[(55,175),(135,180)]
    ea=[(0,1),(1,2),(0,3),(1,4),(2,5),(3,4),(4,5),(4,6),(5,7),(6,7)]
    eb=[(3,0),(4,0),(5,1),(6,1)]
    for a,b in ea:
        d.ln(ox+va[a][0],oy+va[a][1],ox+va[b][0],oy+va[b][1],"#90CAF9")
    for a,b in eb:
        d.ln(ox+va[a][0],oy+va[a][1],ox+vb[b][0],oy+vb[b][1],"#FFCCBC")
    for px,py in va:
        d.node(ox+px,oy+py,10,fill=BL,stroke=BL_S)
    for px,py in vb:
        d.node(ox+px,oy+py,10,fill=WH,stroke=OR,sw=2)

    # Legend inside graph box
    d.node(ox+12,oy+185,7,fill=BL,stroke=BL_S)
    d.txt(ox+24,oy+178,90,16,"V<sub>A</sub> — Existing",fs=9,fc=GY_S,align="left")
    d.node(ox+12,oy+200,7,fill=WH,stroke=OR,sw=2)
    d.txt(ox+24,oy+193,90,16,"V<sub>B</sub> — New",fs=9,fc=GY_S,align="left")

    # Features
    d.box(x(0)+8,Y+240,w(0)-16,80,
          "<b>Node Features</b><br/>"
          "<font style='font-size:9px'>"
          "x<sup>sp</sup>: POI · road · weather · taxi · income<br/>"
          "<font color='#1565C0'>x<sup>tp</sup>: demand history (V<sub>A</sub> only)</font>"
          "</font>",
          fill=WH,stroke=BL_L,fc=GY_S,fs=10,rounded=2,sw=1)

    d.txt(x(0)+5,Y+330,w(0)-10,70,
          "<font style='font-size:9px'>"
          "Training: G' = (V<sub>A</sub>'∪V<sub>B</sub>', E')<br/>"
          "Inference: G = (V<sub>A</sub>∪V<sub>B</sub>, E)"
          "</font>",fs=9,fc=GY_S)

    # ── S1: ESIT ───────────────────────────────────────────────────────
    s1=d.box(x(1),Y,w(1),H, fill=AM_L, stroke=AM, rounded=3, sw=2, dashed=1)
    d.txt(x(1),Y+5,w(1),16,"<b>ESIT</b>  (Training Only)",fs=12,fc=AM)

    st1=d.box(x(1)+8,Y+28,w(1)-16,55,
              "<b>① Sample V<sub>B</sub>'</b><br/>"
              "<font style='font-size:9px'>ρ=15% of V<sub>A</sub> → pseudo-new<br/>"
              "Uniform random per epoch</font>",
              fill=WH,stroke=AM,fc=AM_S,fs=10,rounded=2,sw=1)
    st2=d.box(x(1)+8,Y+93,w(1)-16,55,
              "<b>② Zero Temporal</b><br/>"
              "<font style='font-size:9px'>x<sub>i</sub><sup>tp</sup>←<b>0</b>"
              " for all i∈V<sub>B</sub>'<br/>Location features intact</font>",
              fill=WH,stroke=AM,fc=AM_S,fs=10,rounded=2,sw=1)
    st3=d.box(x(1)+8,Y+158,w(1)-16,65,
              "<b>③ Retain Ground Truth</b><br/>"
              "<font style='font-size:9px'>y<sub>i</sub> known → L<sub>sim</sub><br/>"
              "Census join → G<sup>+</sup>/G<sup>−</sup> → L<sub>fair</sub></font>",
              fill=WH,stroke=AM,fc=AM_S,fs=10,rounded=2,sw=1)
    d.arr(st1,st2,color=AM,sw=1.3,ex=0.5,ey=1,nx=0.5,ny=0)
    d.arr(st2,st3,color=AM,sw=1.3,ex=0.5,ey=1,nx=0.5,ny=0)

    # Mini graph G'
    gbox1=d.box(x(1)+8,Y+235,w(1)-16,155, fill=WH, stroke=AM, rounded=2, sw=1)
    ox,oy=x(1)+8,Y+235
    va2=[(25,25),(75,12),(148,28),(18,80),(80,68),(148,85),(50,130)]
    vb2=[(125,115),(148,140)]
    ea2=[(0,1),(1,2),(0,3),(1,4),(2,5),(3,4),(4,5),(4,6),(5,6)]
    for a,b in ea2:
        d.ln(ox+va2[a][0],oy+va2[a][1],ox+va2[b][0],oy+va2[b][1],"#90CAF9")
    d.ln(ox+va2[2][0],oy+va2[2][1],ox+vb2[0][0],oy+vb2[0][1],"#FFCCBC")
    d.ln(ox+va2[5][0],oy+va2[5][1],ox+vb2[1][0],oy+vb2[1][1],"#FFCCBC")
    for px,py in va2:
        d.node(ox+px,oy+py,9,fill=BL,stroke=BL_S)
    for px,py in vb2:
        d.node(ox+px,oy+py,9,fill=WH,stroke=AM,sw=2)

    d.txt(ox+5,oy+140,w(1)-21,14,
          "G' = V<sub>A</sub>' (filled) + V<sub>B</sub>' (hollow)",
          fs=8,fc=AM_S)

    d.txt(x(1)+5,Y+H-25,w(1)-10,20,
          "<font style='font-size:9px'>At inference: ESIT disabled, use G directly</font>",
          fs=8,fc=GY_S)

    # ── S2: Feature Encoding ───────────────────────────────────────────
    s2=d.box(x(2),Y,w(2),H, fill=GY_L, stroke=GY, rounded=3, sw=1.5)
    d.txt(x(2),Y+5,w(2),20,"<b>Feature Encoding</b>",fs=12,fc=DK)

    d.txt(x(2)+5,Y+30,w(2)-10,16,
          "<font color='#0D3B7A'><b>V<sub>A</sub>' path:</b></font>",
          fs=10,fc=BL_S,align="left")
    f1=d.box(x(2)+8,Y+50,w(2)-16,38,
             "MLP(x<sup>sp</sup>) → h<sup>ctx</sup>",
             fill=BL_L,stroke=BL,fc=BL_S,fs=10,rounded=2,sw=1)
    f2=d.box(x(2)+8,Y+98,w(2)-16,38,
             "GRU(x<sup>tp</sup>) → h<sup>gru</sup>",
             fill=BL_L,stroke=BL,fc=BL_S,fs=10,rounded=2,sw=1)
    f3=d.box(x(2)+8,Y+146,w(2)-16,35,
             "Concat → <b>h<sup>A</sup></b> ∈ ℝ<sup>d</sup>",
             fill=BL_L,stroke=BL,fc=BL_S,fs=10,rounded=2,sw=1.5)
    d.arr(f1,f3,color=BL,sw=1.2,ex=0.35,ey=1,nx=0.35,ny=0)
    d.arr(f2,f3,color=BL,sw=1.2,ex=0.65,ey=1,nx=0.65,ny=0)

    d.ln(x(2)+8,Y+192,x(2)+w(2)-8,Y+192,GY,sw=1)

    d.txt(x(2)+5,Y+198,w(2)-10,16,
          "<font color='#8D2B0A'><b>V<sub>B</sub>' path:</b></font>",
          fs=10,fc=OR_S,align="left")
    d.box(x(2)+8,Y+218,w(2)-16,38,
          "MLP(x<sup>sp</sup>) → <b>h<sup>B</sup></b> ∈ ℝ<sup>d</sup>",
          fill=OR_L,stroke=OR,fc=OR_S,fs=10,rounded=2,sw=1)
    d.txt(x(2)+8,Y+260,w(2)-16,30,
          "<font style='font-size:9px'>(x<sup>tp</sup>=0 → no GRU branch)</font>",
          fs=9,fc=GY_S)

    # ── S3: GCN ────────────────────────────────────────────────────────
    s3=d.box(x(3),Y,w(3),H, fill=TL_L, stroke=TL, rounded=3, sw=1.5)
    d.txt(x(3),Y+5,w(3),20,"<b>Graph Conv.</b>",fs=12,fc=TL)

    d.box(x(3)+8,Y+35,w(3)-16,95,
          "<b>GCN  (L=2)</b><br/>"
          "<font style='font-size:9px'>"
          "H<sup>(l+1)</sup>=σ(ÂH<sup>(l)</sup>W<sup>(l)</sup>)<br/><br/>"
          "Message passing on G'<br/>"
          "(training) / G (inference)</font>",
          fill=WH,stroke=TL,fc=TL_S,fs=10,rounded=2,sw=1)

    d.txt(x(3)+5,Y+145,w(3)-10,120,
          "<font style='font-size:9px'>"
          "V<sub>B</sub>' nodes aggregate<br/>spatial context from<br/>"
          "V<sub>A</sub>' neighbors<br/>via message passing</font>",
          fs=9,fc=TL_S)

    # ── S4: Knowledge Transfer ─────────────────────────────────────────
    s4=d.box(x(4),Y,w(4),H, fill=GR_L, stroke=GR, rounded=3, sw=2)
    d.txt(x(4),Y+5,w(4),20,"<b>Knowledge Transfer</b>",fs=12,fc=GR)

    k1=d.box(x(4)+8,Y+32,w(4)-16,78,
             "<b>Soft Attention</b><br/>"
             "<font style='font-size:9px'>"
             "S<sub>ji</sub>=sim(h<sub>j</sub><sup>B</sup>, h<sub>i</sub><sup>A</sup>)<br/>"
             "τ<sub>j</sub>=softplus(w<sup>⊤</sup>h<sub>j</sub><sup>B</sup>)<br/>"
             "α<sub>ji</sub>=softmax(S<sub>ji</sub>/τ<sub>j</sub>)</font>",
             fill=WH,stroke=GR,fc=GR_S,fs=10,rounded=2,sw=1)
    k2=d.box(x(4)+8,Y+120,w(4)-16,58,
             "<b>Orthogonal Mapping</b><br/>"
             "<font style='font-size:9px'>"
             "u<sub>j</sub>=Σα<sub>ji</sub>·h<sub>i</sub><sup>A</sup><br/>"
             "ũ<sub>j</sub>=Xu<sub>j</sub>  (Cayley)</font>",
             fill=WH,stroke=GR,fc=GR_S,fs=10,rounded=2,sw=1)
    k3=d.box(x(4)+8,Y+188,w(4)-16,68,
             "<b>Adaptive Gate</b><br/>"
             "<font style='font-size:9px'>"
             "g<sub>j</sub>=σ(W<sub>g</sub>[h<sub>j</sub><sup>B</sup>;ũ<sub>j</sub>])<br/>"
             "f<sub>j</sub>=g<sub>j</sub>⊙ũ<sub>j</sub>+(1-g<sub>j</sub>)⊙h<sub>j</sub><sup>B</sup>"
             "</font>",
             fill=WH,stroke=GR,fc=GR_S,fs=10,rounded=2,sw=1)
    k4=d.box(x(4)+8,Y+266,w(4)-16,42,
             "<b>MLP Decoder</b>   ŷ<sub>j</sub>=MLP(f<sub>j</sub>)",
             fill=GR_L,stroke=GR,fc=GR_S,fs=10,rounded=2,sw=1.5)
    d.arr(k1,k2,color=GR,sw=1.3,ex=0.5,ey=1,nx=0.5,ny=0)
    d.arr(k2,k3,color=GR,sw=1.3,ex=0.5,ey=1,nx=0.5,ny=0)
    d.arr(k3,k4,color=GR,sw=1.3,ex=0.5,ey=1,nx=0.5,ny=0)

    # ── S5: Output ─────────────────────────────────────────────────────
    s5=d.box(x(5),Y,w(5),H, fill=GY_L, stroke=GY, rounded=3, sw=1.5)
    d.txt(x(5),Y+5,w(5),20,"<b>Training Objective</b>",fs=12,fc=DK)

    o1=d.box(x(5)+8,Y+32,w(5)-16,58,
             "<b>L<sub>obs</sub></b><br/>"
             "<font style='font-size:9px'>"
             "MSE on V<sub>A</sub>'  — prediction fidelity</font>",
             fill=BL_L,stroke=BL,fc=BL_S,fs=10,rounded=2,sw=1)
    o2=d.box(x(5)+8,Y+100,w(5)-16,58,
             "<b>L<sub>sim</sub></b><br/>"
             "<font style='font-size:9px'>"
             "MSE on V<sub>B</sub>' via GT y<sub>i</sub><br/>Cold-start supervision</font>",
             fill=OR_L,stroke=OR,fc=OR_S,fs=10,rounded=2,sw=1)
    o3=d.box(x(5)+8,Y+168,w(5)-16,68,
             "<b>L<sub>fair</sub></b><br/>"
             "<font style='font-size:9px'>"
             "G<sup>+</sup>/G<sup>−</sup> per-capita gap on V<sub>B</sub>'<br/>"
             "Income parity constraint</font>",
             fill=PU_L,stroke=PU,fc=PU_S,fs=10,rounded=2,sw=1)
    o4=d.box(x(5)+8,Y+252,w(5)-16,42,
             "<b>L = L<sub>obs</sub>+λ<sub>s</sub>L<sub>sim</sub>+λ<sub>f</sub>L<sub>fair</sub></b>",
             fill=PU_L,stroke=PU,fc=PU_S,fs=11,rounded=2,sw=2)
    d.arr(o1,o4,color=BL,sw=1.2,ex=0.5,ey=1,nx=0.25,ny=0)
    d.arr(o2,o4,color=OR,sw=1.2,ex=0.5,ey=1,nx=0.5,ny=0)
    d.arr(o3,o4,color=PU,sw=1.2,ex=0.5,ey=1,nx=0.75,ny=0)

    d.box(x(5)+8,Y+310,w(5)-16,55,
          "<b>Inference: Fair Station Placement</b><br/>"
          "<font style='font-size:9px'>"
          "Score<sub>j</sub>=ŷ<sub>j</sub>+α·1[j∈G<sup>−</sup>]</font>",
          fill=AM_L,stroke=AM,fc=AM_S,fs=10,rounded=2,sw=1.5)

    # ── Inter-section arrows (straight, no routing) ────────────────────
    d.arr_direct(s0,s1,color=GY)
    d.arr_direct(s1,s2,color=AM)
    d.arr_direct(s2,s3,color=GY)
    d.arr_direct(s3,s4,color=TL)
    d.arr_direct(s4,s5,color=GR)

    d.save(os.path.join(OUT,'fairgin_fig1.drawio'), pw=1265, ph=500)


# ─────────────────────────────────────────────────────────────────────────────
# Figure 2 — ESIT Detail  (4 panels, left→right, no crossing arrows)
# ─────────────────────────────────────────────────────────────────────────────
def fig2():
    d = DIO()
    Y=15; H=465

    # Panel positions: (x, w)
    P=[(15,235),(275,235),(535,310),(870,245)]
    def px(i): return P[i][0]
    def pw(i): return P[i][1]

    # ── P0: Original Graph G ───────────────────────────────────────────
    p0=d.box(px(0),Y,pw(0),H, fill=BL_L, stroke=BL, rounded=3, sw=2)
    d.txt(px(0),Y+5,pw(0),20,
          "<b>Training Graph G = (V<sub>A</sub>, E)</b>",fs=11,fc=BL)

    gbox=d.box(px(0)+8,Y+30,pw(0)-16,215, fill=WH, stroke=BL, rounded=2, sw=1)
    ox,oy=px(0)+8,Y+30
    va=[(30,25),(90,10),(180,30),(15,85),(95,70),(190,90),(55,155),(155,150),(110,200)]
    ea=[(0,1),(1,2),(0,3),(1,4),(2,5),(3,4),(4,5),(3,6),(4,7),(6,7),(6,8),(7,8)]
    for a,b in ea:
        d.ln(ox+va[a][0],oy+va[a][1],ox+va[b][0],oy+va[b][1],"#90CAF9")
    for px2,py2 in va:
        d.node(ox+px2,oy+py2,11,fill=BL,stroke=BL_S)

    d.node(ox+10,oy+202,7,fill=BL,stroke=BL_S)
    d.txt(ox+22,oy+196,130,16,"All nodes: V<sub>A</sub> (existing)",fs=9,fc=GY_S,align="left")

    d.box(px(0)+8,Y+255,pw(0)-16,90,
          "<b>All V<sub>A</sub> nodes have:</b><br/>"
          "<font style='font-size:9px'>"
          "✓  x<sup>sp</sup>  spatial features<br/>"
          "✓  x<sup>tp</sup>  temporal demand history<br/>"
          "✓  y<sub>i</sub>    ground-truth demand<br/>"
          "✓  Census income label</font>",
          fill=WH,stroke=BL_L,fc=GY_S,fs=10,rounded=2,sw=1)

    d.txt(px(0)+8,Y+358,pw(0)-16,50,
          "<font style='font-size:9px' color='#37474F'>"
          "Inductive challenge:<br/>"
          "New stations V<sub>B</sub> absent during training<br/>"
          "→ cold-start prediction problem</font>",
          fs=9,fc=GY_S)

    # ── P1: After ESIT ─────────────────────────────────────────────────
    p1=d.box(px(1),Y,pw(1),H, fill=AM_L, stroke=AM, rounded=3, sw=2)
    d.txt(px(1),Y+5,pw(1),16,
          "<b>ESIT: Simulated Expansion (Training)</b>",fs=10,fc=AM)

    gbox2=d.box(px(1)+8,Y+26,pw(1)-16,200, fill=WH, stroke=AM, rounded=2, sw=1)
    ox,oy=px(1)+8,Y+26
    va2=[(25,22),(85,8),(55,80),(20,130),(95,120),(180,90),(155,155)]
    vb2=[(180,30),(185,160)]
    ea2=[(0,1),(0,2),(1,2),(2,3),(2,4),(3,4),(4,5),(4,6),(5,6)]
    for a,b in ea2:
        d.ln(ox+va2[a][0],oy+va2[a][1],ox+va2[b][0],oy+va2[b][1],"#90CAF9")
    d.ln(ox+va2[1][0],oy+va2[1][1],ox+vb2[0][0],oy+vb2[0][1],"#FFCCBC")
    d.ln(ox+va2[5][0],oy+va2[5][1],ox+vb2[1][0],oy+vb2[1][1],"#FFCCBC")
    for px2,py2 in va2:
        d.node(ox+px2,oy+py2,11,fill=BL,stroke=BL_S)
    for px2,py2 in vb2:
        d.node(ox+px2,oy+py2,11,fill=WH,stroke=AM,sw=2.5)
        d.txt(ox+px2-7,oy+py2-8,14,16,"✕",fs=10,fc=AM)

    d.node(ox+10,oy+185,7,fill=BL,stroke=BL_S)
    d.txt(ox+22,oy+179,70,16,"V<sub>A</sub>'",fs=9,fc=GY_S,align="left")
    d.node(ox+80,oy+185,7,fill=WH,stroke=AM,sw=2)
    d.txt(ox+92,oy+179,100,16,"V<sub>B</sub>' (pseudo-new)",fs=9,fc=GY_S,align="left")

    d.box(px(1)+8,Y+235,pw(1)-16,45,
          "<font style='font-size:9px'>"
          "<b>V<sub>B</sub>':</b>  x<sup>tp</sup> ← <b>0</b>  (temporal masked)<br/>"
          "y<sub>i</sub> retained  →  supervision for L<sub>sim</sub></font>",
          fill=WH,stroke=AM,fc=AM_S,fs=10,rounded=2,sw=1)

    d.box(px(1)+8,Y+290,pw(1)-16,50,
          "<font style='font-size:9px'>"
          "Census tract spatial join:<br/>"
          "<font color='#E65100'>G<sup>+</sup></font> high-income  ·  "
          "<font color='#5E1A8A'>G<sup>−</sup></font> low-income<br/>"
          "→ Fairness labels for L<sub>fair</sub></font>",
          fill=WH,stroke=PU,fc=GY_S,fs=9,rounded=2,sw=1)

    d.txt(px(1)+8,Y+355,pw(1)-16,65,
          "<font style='font-size:9px' color='#BF4900'>"
          "Key insight: V<sub>B</sub>' originates from<br/>"
          "V<sub>A</sub> so ground-truth y<sub>i</sub> is known,<br/>"
          "enabling direct supervision without<br/>"
          "extra annotation.</font>",
          fs=9,fc=AM_S)

    # ── P2: Knowledge Transfer ─────────────────────────────────────────
    p2=d.box(px(2),Y,pw(2),H, fill=GR_L, stroke=GR, rounded=3, sw=2)
    d.txt(px(2),Y+5,pw(2),20,"<b>Knowledge Transfer to V<sub>B</sub>'</b>",fs=11,fc=GR)

    # Left column: V_A' embedding block
    emb_col=d.box(px(2)+8,Y+32,110,H-50,
                  "<b>V<sub>A</sub>'</b><br/>"
                  "<font style='font-size:9px'>"
                  "Embeddings<br/>{h<sub>i</sub><sup>A</sup>}<br/><br/>"
                  "After GCN<br/>message<br/>passing</font>",
                  fill=BL_L,stroke=BL,fc=BL_S,fs=10,rounded=2,sw=1.5)

    # Right column: KT stack (x = px(2)+130)
    rx2=px(2)+130; rw=pw(2)-138

    hb=d.box(rx2,Y+32,rw,38,
             "<b>h<sub>j</sub><sup>B</sup></b>  =  MLP(x<sub>j</sub><sup>sp</sup>)  — spatial embedding of V<sub>B</sub>' node",
             fill=OR_L,stroke=OR,fc=OR_S,fs=10,rounded=2,sw=1.5)

    attn=d.box(rx2,Y+82,rw,72,
               "<b>Soft Attention</b><br/>"
               "<font style='font-size:9px'>"
               "S<sub>ji</sub>=sim(h<sub>j</sub><sup>B</sup>, h<sub>i</sub><sup>A</sup>)<br/>"
               "τ<sub>j</sub>=softplus(w<sup>⊤</sup>h<sub>j</sub><sup>B</sup>)   (per-node temp.)<br/>"
               "α<sub>ji</sub>=softmax(S<sub>ji</sub>/τ<sub>j</sub>)</font>",
               fill=WH,stroke=GR,fc=GR_S,fs=10,rounded=2,sw=1)

    orth=d.box(rx2,Y+166,rw,55,
               "<b>Orthogonal Mapping</b><br/>"
               "<font style='font-size:9px'>"
               "u<sub>j</sub>=Σ α<sub>ji</sub>·h<sub>i</sub><sup>A</sup><br/>"
               "ũ<sub>j</sub>=X u<sub>j</sub>   (Cayley transform)</font>",
               fill=WH,stroke=GR,fc=GR_S,fs=10,rounded=2,sw=1)

    gate=d.box(rx2,Y+233,rw,65,
               "<b>Adaptive Gate</b><br/>"
               "<font style='font-size:9px'>"
               "g<sub>j</sub>=σ(W<sub>g</sub>[h<sub>j</sub><sup>B</sup> ; ũ<sub>j</sub>])<br/>"
               "f<sub>j</sub>=g<sub>j</sub>⊙ũ<sub>j</sub> + (1−g<sub>j</sub>)⊙h<sub>j</sub><sup>B</sup></font>",
               fill=WH,stroke=GR,fc=GR_S,fs=10,rounded=2,sw=1)

    mlp=d.box(rx2,Y+310,rw,42,
              "<b>MLP Decoder</b>  →  ŷ<sub>j</sub> = MLP(f<sub>j</sub>)",
              fill=GR_L,stroke=GR,fc=GR_S,fs=10,rounded=2,sw=2)

    # Internal arrows — all vertical, no crossings
    d.arr(hb,  attn, color=OR, sw=1.3, ex=0.5,ey=1,nx=0.5,ny=0)
    d.arr(attn,orth, color=GR, sw=1.3, ex=0.5,ey=1,nx=0.5,ny=0)
    d.arr(orth,gate, color=GR, sw=1.3, ex=0.5,ey=1,nx=0.5,ny=0)
    d.arr(gate,mlp,  color=GR, sw=1.3, ex=0.5,ey=1,nx=0.5,ny=0)

    # V_A' embeds → Soft Attention: single horizontal arrow
    d.arr_direct(emb_col, attn, color=BL, sw=1.8)

    d.txt(px(2)+8,Y+H-38,pw(2)-16,30,
          "<font style='font-size:9px' color='#37474F'>"
          "At inference: same pipeline applied to real V<sub>B</sub></font>",
          fs=9,fc=GY_S)

    # ── P3: Supervision Signals ────────────────────────────────────────
    p3=d.box(px(3),Y,pw(3),H, fill=GY_L, stroke=GY, rounded=3, sw=1.5)
    d.txt(px(3),Y+5,pw(3),20,"<b>Supervision Signals</b>",fs=11,fc=DK)

    sv1=d.box(px(3)+8,Y+32,pw(3)-16,68,
              "<b>L<sub>obs</sub></b>  (existing stations)<br/>"
              "<font style='font-size:9px'>"
              "MSE(ŷ<sub>i</sub>, y<sub>i</sub>)  on V<sub>A</sub>'<br/>"
              "Maintains prediction fidelity</font>",
              fill=BL_L,stroke=BL,fc=BL_S,fs=10,rounded=2,sw=1)

    sv2=d.box(px(3)+8,Y+112,pw(3)-16,78,
              "<b>L<sub>sim</sub></b>  (pseudo-new stations)<br/>"
              "<font style='font-size:9px'>"
              "MSE(ŷ<sub>j</sub>, y<sub>i</sub>)  on V<sub>B</sub>'<br/>"
              "GT y<sub>i</sub> retained by ESIT<br/>"
              "Cold-start supervision</font>",
              fill=OR_L,stroke=OR,fc=OR_S,fs=10,rounded=2,sw=1)

    sv3=d.box(px(3)+8,Y+202,pw(3)-16,88,
              "<b>L<sub>fair</sub></b>  (fairness on V<sub>B</sub>')<br/>"
              "<font style='font-size:9px'>"
              "Per-capita demand gap:<br/>"
              "G<sup>+</sup> (high-income) vs G<sup>−</sup> (low-income)<br/>"
              "Income-stratified parity</font>",
              fill=PU_L,stroke=PU,fc=PU_S,fs=10,rounded=2,sw=1)

    sv4=d.box(px(3)+8,Y+308,pw(3)-16,48,
              "<b>L<sub>total</sub> = L<sub>obs</sub> + λ<sub>s</sub>·L<sub>sim</sub>"
              " + λ<sub>f</sub>·L<sub>fair</sub></b>",
              fill=PU_L,stroke=PU,fc=PU_S,fs=11,rounded=2,sw=2)

    d.arr(sv1,sv4,color=BL,sw=1.2,ex=0.5,ey=1,nx=0.2,ny=0)
    d.arr(sv2,sv4,color=OR,sw=1.2,ex=0.5,ey=1,nx=0.5,ny=0)
    d.arr(sv3,sv4,color=PU,sw=1.2,ex=0.5,ey=1,nx=0.8,ny=0)

    d.box(px(3)+8,Y+372,pw(3)-16,50,
          "<b>Inference: Fair Station Placement</b><br/>"
          "<font style='font-size:9px'>"
          "Score<sub>j</sub>=ŷ<sub>j</sub>+α·1[j∈G<sup>−</sup>]</font>",
          fill=AM_L,stroke=AM,fc=AM_S,fs=10,rounded=2,sw=1.5)

    # ── Inter-panel arrows ─────────────────────────────────────────────
    d.arr_direct(p0,p1,color=GY)
    d.arr_direct(p1,p2,color=AM)
    d.arr_direct(p2,p3,color=GR)

    d.save(os.path.join(OUT,'fairgin_fig2.drawio'), pw=1140, ph=500)


if __name__ == '__main__':
    fig1()
    fig2()
    print('\nOpen at  https://app.diagrams.net')
