(function(){
var P=JSON.parse(document.getElementById('calc-data').textContent),f=document.getElementById('calc'),out=document.getElementById('calc-out');
if(!f)return;
var A=P.assumed,PF={low:1.054,mid:1.158,steep:1.302,vsteep:1.414};
function v(n){var e=f.elements[n];return e?e.value:''}
function on(n){return f.elements[n].checked}
function rd(x){var s=x<1000?25:x<5000?50:x<20000?100:500;return Math.round(x/s)*s}
function usd(x){return '$'+rd(x).toLocaleString('en-US')}
function mul(r,m){return [r[0]*m[0],r[1]*m[1]]}
function add(r,m,n){n=n||1;return [r[0]+m[0]*n,r[1]+m[1]*n]}
function repair(){
 var k=v('problem'),p=P.repair[k],r=p.r[+v('extent')].slice(),why=[p.name+': '+usd(r[0])+' to '+usd(r[1])+' before adjustments'],flat=k==='flat';
 if(!flat){
  var m=v('rroof');if(m!=='asphalt'){r=mul(r,A.repairRoof[m]);why.push('Slate, metal and wood roofs take special skills and parts')}
  if(v('rpitch')==='steep'){r=mul(r,P.steep);why.push('Steep roof: 20 to 30 percent more')}
 }
 if(v('rstories')!=='1'){r=mul(r,A.stories[v('rstories')]);why.push('Height adds setup and safety time')}
 if(on('soft')){r=add(r,P.decking);why.push('Soft wood under the roof: '+usd(P.decking[0])+' to '+usd(P.decking[1])+' more')}
 if(on('urgent')){r=add(r,P.tarp);why.push('Temporary cover first: '+usd(P.tarp[0])+' to '+usd(P.tarp[1])+' more')}
 var age=v('rage'),tip='';
 if(age==='old')tip='Your roof is past 20 years. Ask for a repair price and a replacement price on the same visit, since brittle shingles can make a repair short lived.';
 else if(r[1]>4000)tip='This is a large repair. If the roof is also near the end of its life, compare it with the price of a new roof.';
 else if(age==='new')tip='A roof under 10 years old may still have a workmanship or material warranty. Check the paperwork before you pay for a repair.';
 else tip='A repair looks like the sensible place to start.';
 return {r:r,why:why,tip:tip,h:'Estimated roof repair cost'};
}
function area(){
 var k=+v('known');if(v('areamode')==='roof')return k>0?{roof:k}:null;
 var s=+v('nstories'),flat=v('material')==='membrane',foot=k/s+(+v('garage'));
 return k>0?{roof:foot*A.overhang*(flat?1:PF[v('npitch')])}:null;
}
function fresh(){
 var a=area();if(!a||a.roof<200||a.roof>12000)return null;
 var mk=v('material'),m=P.material[mk],flat=mk==='membrane',q=a.roof*A.waste,r=[q*m.r[0],q*m.r[1]],why=['About '+(Math.round(a.roof/50)*50).toLocaleString('en-US')+' sq ft of roof, plus 12 percent for waste',m.name+': $'+m.r[0]+' to $'+m.r[1]+' per sq ft installed'];
 var pt=v('npitch');if(!flat&&(pt==='steep'||pt==='vsteep')){r=mul(r,P.steep);why.push('Steep roof: 20 to 30 percent more')}
 if(v('nstories')==='3'){r=mul(r,A.stories['3']);why.push('Three stories: more staging')}
 if(on('layers')){r=add(r,A.layer,a.roof);why.push('Second layer to remove: '+usd(A.layer[0]*a.roof)+' to '+usd(A.layer[1]*a.roof)+' more')}
 var c=+v('chimneys'),s=+v('skylights'),d=+v('dormers');
 if(c){r=add(r,P.chimney,c);why.push('Chimney flashing: '+usd(P.chimney[0]*c)+' to '+usd(P.chimney[1]*c)+' more')}
 if(s){r=add(r,P.skylight,s);why.push('Skylight flashing: '+usd(P.skylight[0]*s)+' to '+usd(P.skylight[1]*s)+' more')}
 if(d&&!flat){r=add(r,A.dormer,d);why.push('Dormers: '+usd(A.dormer[0]*d)+' to '+usd(A.dormer[1]*d)+' more')}
 if(on('nsoft')){r=add(r,P.decking);why.push('Some new decking: '+usd(P.decking[0])+' to '+usd(P.decking[1])+' more')}
 return {r:r,why:why,tip:'Decking is the usual surprise. Ask for a price per sheet in writing before the old roof comes off.',h:'Estimated roof replacement cost'};
}
function el(t,x,c){var e=document.createElement(t);if(x)e.textContent=x;if(c)e.className=c;return e}
function draw(){
 var rep=v('job')==='repair';
 document.getElementById('f-repair').hidden=!rep;document.getElementById('f-new').hidden=rep;
 document.getElementById('from-home').hidden=v('areamode')==='roof';
 document.getElementById('known-label').textContent=v('areamode')==='roof'?'Roof area in sq ft':'Living area of the home in sq ft';
 document.getElementById('no-flat').hidden=v('problem')==='flat';document.getElementById('no-flat2').hidden=v('material')==='membrane';
 var x=rep?repair():fresh();out.textContent='';
 if(!x){out.appendChild(el('p','Enter a size to see a range. The calculator works for roofs from about 200 to 12,000 square feet.'));return}
 out.appendChild(el('p',x.h,'k'));out.appendChild(el('p',usd(x.r[0])+' to '+usd(x.r[1]),'big'));
 out.appendChild(el('p','For planning, the middle of this range is about '+usd((x.r[0]+x.r[1])/2)+'.'));
 var u=el('ul');x.why.forEach(function(w){u.appendChild(el('li',w))});out.appendChild(u);out.appendChild(el('p',x.tip,'tip'));
 var t=P.towns[v('town')];
 if(t){var p=el('p');if(t.med)p.appendChild(document.createTextNode('Half the homes in '+v('town')+' were built by '+t.med+'. '+(t.med<1961?'Check for board decking or old layers. ':'')));
  var a=el('a',(rep||!t.n?'Roof repair in ':'Roof replacement in ')+v('town'));a.href=rep||!t.n?t.u:t.n;p.appendChild(a);out.appendChild(p)}
}
if(location.hash==='#new')f.elements.job.value='new';
f.addEventListener('input',draw);f.addEventListener('change',draw);f.addEventListener('submit',function(e){e.preventDefault()});
document.getElementById('calc-wrap').hidden=false;draw();
})();
