"""Hand-drawn SVG diagrams used in the content as {diagram NAME}."""
def svg(w,h,label,body):
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{body}</svg>'
def _layers():
    # stacked, stepped-back planes of a roof slope seen in perspective
    rows=[('Rafters and roof deck','#d9b382','#c0965f'),('Ice and water barrier','#4a5a6a','#36434f'),('Underlayment','#b9c2c9','#9aa5ad'),('Starter and shingles','#5b5f66','#43464c'),('Ridge vent and caps','#d3212b','#a5161f')]
    o='<rect width="600" height="450" fill="#e9f0f5"/>'
    for i,(t,a,b) in enumerate(rows):
        x=40+i*32; y=338-i*62; w=330
        o+=f'<path d="M{x} {y+46}L{x+70} {y}H{x+70+w-i*30}L{x+w-i*30} {y+46}Z" fill="{a}"/><path d="M{x} {y+46}H{x+w-i*30}V{y+58}H{x}Z" fill="{b}"/>'
        if i==0:
            for k in range(1,6): o+=f'<path d="M{x+k*55} {y+46}l70 -46" stroke="{b}" stroke-width="2"/>'
        if i==3:
            for k in range(1,4): o+=f'<path d="M{x+70-k*17.5} {y+k*11.5}h{w-i*30}" stroke="#83878e" stroke-width="2"/>'
            for k in range(1,8): o+=f'<path d="M{x+k*30} {y+46}l17 -11" stroke="#83878e" stroke-width="2"/>'
        ex=x+w-i*30+38
        o+=f'<path d="M{ex} {y+23}H424" stroke="#15171a" stroke-width="1.5"/><circle cx="{ex}" cy="{y+23}" r="4" fill="#15171a"/><text x="430" y="{y+28}">{t}</text>'
    o+='<text x="40" y="430" style="font-weight:500">Built from the bottom up. Each layer laps over the one below.</text>'
    return svg(600,450,'Layers of a roof from bottom to top: deck, ice and water barrier, underlayment, shingles, ridge vent',o)
def _chimney():
    o='<rect width="600" height="450" fill="#e9f0f5"/>'
    o+='<path d="M0 420L600 180V450H0Z" fill="#5b5f66"/>'
    for k in range(12): o+=f'<path d="M{k*52} {420-k*20.8+14}v26" stroke="#83878e" stroke-width="2"/>'
    o+='<path d="M0 446L600 206" stroke="#43464c" stroke-width="3"/>'
    o+='<path d="M230 60H390V264L230 328Z" fill="#a9523f"/><path d="M355 60h35v204l-35 14Z" fill="#8b3f30"/><rect x="218" y="42" width="184" height="24" fill="#c9c5bd"/>'
    for r in range(9):
        y=86+r*24
        o+=f'<path d="M230 {y}H390" stroke="#d9b7a8" stroke-width="2"/>'
        for c in range(4): o+=f'<path d="M{250+c*40+(r%2)*20} {y}v24" stroke="#d9b7a8" stroke-width="2"/>'
    o+='<path d="M230 330V450H400V262Z" fill="#5b5f66"/><path d="M230 328L390 264V230L230 294Z" fill="#c7ced4"/>'
    for k in range(5): o+=f'<path d="M{230+k*32} {328-k*12.8}v-34" stroke="#8d979f" stroke-width="2"/>'
    o+='<path d="M230 296L390 232V212L230 276Z" fill="#7d8890"/>'
    o+='<path d="M390 264L452 239L390 214Z" fill="#c7ced4" stroke="#8d979f"/>'
    L=[(250,278,30,150,'Counterflashing','set into the mortar'),(245,312,30,255,'Step flashing','one piece per course'),(420,238,440,110,'Cricket','splits water uphill')]
    for x,y,tx,ty,a,b in L:
        ex=tx+140 if tx<200 else tx
        o+=f'<path d="M{x} {y}L{ex} {ty+(26 if tx>200 else 6)}" stroke="#15171a" stroke-width="1.5"/><circle cx="{x}" cy="{y}" r="4" fill="#d3212b"/><text x="{tx}" y="{ty}">{a}</text><text x="{tx}" y="{ty+19}" style="font-weight:500;font-size:13px">{b}</text>'
    return svg(600,450,'Chimney flashing: step flashing on the roof, counterflashing in the mortar and a cricket uphill',o)
def _house(extra,snow=False):
    o='<rect width="600" height="450" fill="#dbe7f0"/><rect y="400" width="600" height="50" fill="%s"/>'%('#fff' if snow else '#8a9a76')
    o+='<rect x="130" y="258" width="470" height="142" fill="#f7f4ee"/><rect x="130" y="258" width="14" height="142" fill="#cfc8ba"/>'
    o+='<path d="M144 258L600 64V258Z" fill="#fbe9cf"/><rect x="144" y="236" width="456" height="24" fill="#f0a9ad"/>'
    o+='<path d="M52 290L600 54V38L52 272Z" fill="#5b5f66"/>'
    return o+extra
def _ice():
    e='<path d="M150 230L600 36V10L150 196Z" fill="#fff"/><path d="M48 272L150 229V196Q112 190 84 214Q46 232 40 262Z" fill="#a9d3ea"/><path d="M118 243L176 218L150 198Q120 200 104 226Z" fill="#4b93bd"/>'
    for x,h in((44,46),(56,64),(70,40)): e+=f'<path d="M{x-5} {292-(x-44)*.3}h11l-5 {h}Z" fill="#a9d3ea"/>'
    e+='<path d="M168 226l-6 46" stroke="#4b93bd" stroke-width="4" stroke-dasharray="7 6"/>'
    for x in(300,380,460): e+=f'<path d="M{x} 236V{282-(x*.43)+20}" stroke="#d3212b" stroke-width="4"/><path d="M{x-8} {316-(x*.43)}l8 -16 8 16Z" fill="#d3212b"/>'
    T=[(330,300,'Warm air leaks into the attic'),(300,32,'Snow melts from below'),(20,150,'Meltwater pools'),(20,420,'Ice forms on the cold overhang')]
    for x,y,t in T: e+=f'<text x="{x}" y="{y}">{t}</text>'
    e+='<path d="M90 158L132 212M100 404L64 300" stroke="#15171a" stroke-width="1.5"/>'
    return svg(600,450,'How an ice dam forms: attic heat melts snow, water refreezes at the overhang and backs up under shingles',_house(e,True))
def _vent():
    e='<path d="M52 290h92v-10h-70Z" fill="#cfc8ba"/><path d="M560 44l40 -17v14l-40 17Z" fill="#d3212b"/>'
    for p in('M96 330V296Q104 280 172 252','M196 242L336 182','M366 169L506 109'): e+=f'<path d="{p}" fill="none" stroke="#2f7fae" stroke-width="5" marker-end="url(#a)"/>'
    e='<defs><marker id="a" markerWidth="4" markerHeight="4" refX="2" refY="2" orient="auto"><path d="M0 0L4 2L0 4Z" fill="#2f7fae"/></marker></defs>'+e
    for x,y,t in((18,354,'Cool air in'),(18,373,'at the soffit'),(420,24,'Warm air out at the ridge'),(300,226,'Insulation kept clear of the vents')): e+=f'<text x="{x}" y="{y}">{t}</text>'
    return svg(600,450,'Attic ventilation: cool air enters at the soffit and warm air leaves at the ridge',_house(e))
def _pitch():
    o='<rect width="600" height="450" fill="#e9f0f5"/><text x="40" y="44">Pitch is inches of rise for every 12 inches of run</text>'
    for n,c in((12,'#c9cdd2'),(8,'#9da3aa'),(6,'#747a82'),(4,'#d3212b')):
        o+=f'<path d="M60 390H420V{390-n*24}Z" fill="{c}"/><text x="432" y="{395-n*24}">{n} in 12</text>'
    o+='<path d="M60 404H420" stroke="#15171a" stroke-width="2"/><path d="M60 398v12M420 398v12" stroke="#15171a" stroke-width="2"/><text x="190" y="430">12 inches of run</text>'
    return svg(600,450,'Roof pitch compared: 4, 6, 8 and 12 inches of rise per 12 inches of run',o)
D={'layers':_layers(),'chimney':_chimney(),'ice':_ice(),'vent':_vent(),'pitch':_pitch()}
