// Agua vista desde abajo: banda clara arriba (ahí va el texto), línea de agua, superficie en perspectiva con manchas planas y
// contorno, columna de luz, rayos, destellos, piedras y arena. Todo sale de fórmulas; no usa ninguna imagen.
// La vuelta es exacta: cada ruido se repite en el tiempo un número entero de veces por vuelta.
// La usan agua.html (el fondo) y plantilla.html (el agua dentro de las letras y las barras).
'use strict';
const AGUA_FS = `#version 300 es
precision highp float;
uniform vec2 uRes;
uniform float uT, uDur, uLinea, uHorizonte, uRelleno;
uniform vec4 uCaja;
out vec4 sal;
const float TAU = 6.28318530718;
#define C(r,g,b) (vec3(r,g,b)/255.)
const vec3 PAPEL = vec3(253.,253.,251.)/255.;

uvec3 pcg(uvec3 v){ v=v*1664525u+1013904223u; v.x+=v.y*v.z; v.y+=v.z*v.x; v.z+=v.x*v.y; v^=v>>16u; v.x+=v.y*v.z; v.y+=v.z*v.x; v.z+=v.x*v.y; return v; }
vec3 azar(vec3 p){ return vec3(pcg(uvec3(ivec3(floor(p))+ivec3(40000))))/4294967295.; }
vec3 hg(float x,float y,float z){ return azar(vec3(x,y,z))*2.-1.; }
// ruido de gradiente, periódico en z cada P celdas
float g3(vec3 p,float P){
  vec3 i=floor(p),f=p-i,u=f*f*f*(f*(f*6.-15.)+10.);
  float a=mod(i.z,P),b=mod(i.z+1.,P);
  float n0=mix(mix(dot(hg(i.x,i.y,a),f),dot(hg(i.x+1.,i.y,a),f-vec3(1,0,0)),u.x),
               mix(dot(hg(i.x,i.y+1.,a),f-vec3(0,1,0)),dot(hg(i.x+1.,i.y+1.,a),f-vec3(1,1,0)),u.x),u.y);
  float n1=mix(mix(dot(hg(i.x,i.y,b),f-vec3(0,0,1)),dot(hg(i.x+1.,i.y,b),f-vec3(1,0,1)),u.x),
               mix(dot(hg(i.x,i.y+1.,b),f-vec3(0,1,1)),dot(hg(i.x+1.,i.y+1.,b),f-vec3(1,1,1)),u.x),u.y);
  return mix(n0,n1,u.z);
}
float q2(vec2 p,float s){ return g3(vec3(p+s*7.31,s+.5),4096.); }           // quieto
float paso(float f,float l,float w){ return smoothstep(-.75,.75,(f-l)/w); }
float raya(float f,float l,float w,float g){ return 1.-smoothstep(g,g+1.1,abs(f-l)/w); }

float Y0,YH,Z;

vec3 superficie(vec2 P){
  float alto=YH-Y0, s=(YH-P.y)/alto, ss=max(s,.045), d=1./ss;
  vec2 w=vec2((P.x-540.)/390.*d,(pow(d,.4)-1.)/.4);
  float dwx=d/390., dwy=pow(d,1.4)/alto;                                    // un pixel, medido en la superficie
  vec2 a=vec2(g3(vec3(w*vec2(2.1,4.3)+7.3,Z*7.),7.),g3(vec3(w*vec2(2.1,4.3)+31.7,Z*7.),7.));
  vec2 q=w+a*vec2(.17,.05);
  float ver1=clamp(1.5-dwy*13.*2.2,0.,1.), ver2=clamp(1.5-dwy*29.*2.2,0.,1.), ver3=clamp(1.5-dwy*58.*2.2,0.,1.);
  float f=g3(vec3(q*vec2(3.7,13.),Z*11.),11.)*ver1+.55*g3(vec3(q*vec2(8.6,29.)+3.7,Z*19.),19.)*ver2+.26*g3(vec3(q*vec2(18.,58.)+8.1,Z*29.),29.)*ver3;
  float wf=max(fwidth(f),1e-4), lado=smoothstep(.18,.85,abs(P.x-540.)/540.);
  vec3 c=mix(C(3,150,198),C(22,142,194),lado);
  c=mix(c,mix(C(28,172,212),C(62,160,208),lado),paso(f,-.20,wf));
  c=mix(c,mix(C(69,184,220),C(109,172,216),lado),paso(f,.015,wf));
  c=mix(c,mix(C(128,204,226),C(148,192,224),lado),paso(f,.24,wf));
  float gr=mix(.1,.85,clamp(s,0.,1.)), tinta=.35+.65*smoothstep(-.12,.16,g3(vec3(w*vec2(3.1,6.)+53.,Z*5.),5.));
  float li=max(raya(f,.015,wf,gr),max(raya(f,.24,wf,gr*.8),.6*raya(f,-.20,wf,gr*.6)));
  c=mix(c,C(8,126,178),li*tinta*.62*smoothstep(.08,.42,s));

  // manchas sueltas: cada una nace, crece y se va en su lugar, a su tiempo
  vec2 cs=vec2(.37,.104), g=w/cs, ig=floor(g);
  for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){
    vec2 k=ig+vec2(i,j); vec3 h=azar(vec3(k,11.)), m=azar(vec3(k,23.)), n=azar(vec3(k,37.));
    if(h.z>.56) continue;
    float vel=2.+floor(n.x*2.99), fa=fract(Z*vel+n.y), vida=smoothstep(0.,.16,fa)*smoothstep(1.,.80,fa);
    vec2 c0=(k+.5+(h.xy-.5)*.72)*cs, r=cs*vec2(mix(.30,.66,m.y),mix(.24,.50,m.z))*sqrt(vida)+1e-4;
    vec2 e=(w+a*vec2(.07,.018)-c0)/r;
    float dd=length(e)-1.+.30*g3(vec3(e*.95+h.xy*50.,Z*9.+floor(n.z*9.)),9.);
    float gp=max(dwx/r.x,dwy/r.y);
    if(gp>.55) continue;
    float x=c0.x/(1./(max(s,.045)))*390./540., t=m.x;                         // lugar en la pantalla, de -1 a 1
    vec3 co = x<-.30&&t<.52 ? C(240,170,154) : (abs(x)>.62&&t<.66 ? (n.z<.5?C(134,196,40):C(93,171,135)) :
              (t<.36 ? C(183,207,201) : (t<.50 ? C(255,243,213) : (t<.60 ? C(189,201,222) : (t<.80 ? C(109,172,216) : C(165,214,230))))));
    float cu=smoothstep(.75,-.75,dd/gp)*smoothstep(.16,.36,s);
    c=mix(c,co,cu*.96);
    c=mix(c,C(10,112,160),(1.-smoothstep(gr,gr+1.1,abs(dd)/gp))*.6*smoothstep(.18,.45,s)*step(.02,vida));
  }

  // la luz: tiñe primero, quema a blanco solo en manchas chicas
  float cx=540.+34.*g3(vec3(w.y*1.3,3.,Z*4.),4.), an=mix(80.,215.,clamp(s,0.,1.));
  float gx=exp(-pow((P.x-cx)/an,2.)), gy=.42*smoothstep(.02,.35,s)+.58*smoothstep(.45,1.,s);
  float n2=g3(vec3(q*vec2(3.2,11.)+11.,Z*17.),17.)*ver1+.35*g3(vec3(q*vec2(8.,27.)+5.,Z*23.),23.)*ver2;
  float G=gx*gy*(.72+1.15*n2);
  c=mix(c,C(44,214,240),.34*gx*gy);
  c=mix(c,C(64,230,247),.82*smoothstep(.27,.33,G));
  c=mix(c,C(158,247,252),.92*smoothstep(.55,.60,G));
  c=mix(c,vec3(1.),.97*smoothstep(.80,.85,G));
  c=mix(c,C(66,188,222),smoothstep(.17,.02,s));
  return c;
}

vec3 arena(vec2 P){
  float s=clamp((P.y-YH)/(1920.-YH),0.,1.), d=1./(s+.12);
  vec3 c=mix(C(96,196,224),C(160,210,228),smoothstep(0.,.55,s));
  c=mix(c,C(214,226,222),exp(-pow((P.x-540.)/170.,2.))*smoothstep(.62,0.,s)*.85);
  vec2 w=vec2((P.x-540.)/520.*d,d*1.7);
  vec2 a=vec2(g3(vec3(w*1.6+3.,Z*6.),6.),g3(vec3(w*1.6+19.,Z*6.),6.));
  float n=g3(vec3((w+a*.35)*vec2(2.,3.4),Z*9.),9.), wn=max(fwidth(n),1e-4);
  float gor=.018+.035*smoothstep(-.2,.3,g3(vec3(w*1.1+41.,Z*5.),5.));
  c=mix(c,C(255,243,213),smoothstep(gor+wn,gor-wn,abs(n))*.86*smoothstep(.03,.25,s));
  return c;
}

void piedra(inout vec3 c,vec2 P,vec4 r,float se,float cerca,float sal){
  vec2 q=(P-r.xy)/r.zw; float l=length(q); if(l>1.45) return;
  vec2 u=q/max(l,1e-3);
  float bo=1.+.20*q2(u*1.15,se)+.085*q2(u*3.4,se+3.), m=min(r.z,r.w), e=(l-bo)*m;
  if(e>3.) return;
  float z=sqrt(max(0.,1.-min(1.,l*l/(bo*bo))));
  vec3 n=normalize(vec3(q.x,q.y,z+.15)), L=normalize(vec3((540.-r.x)/520.,-1.15,.55));
  float t1=q2(P*.0105,se+5.), t2=q2(P*.027,se+9.), lam=dot(n,L)+.62*t1+.30*t2;
  float o=.02;
  vec3 k=mix(C(74,180,218),C(52,160,210),cerca);
  k=mix(k,C(112,182,221),smoothstep(.10-o,.10+o,lam));
  k=mix(k,C(188,198,222),smoothstep(.58-o,.58+o,lam));
  k=mix(k,C(241,170,160),smoothstep(.62-o,.62+o,lam)*smoothstep(.02,.05,t2)*sal);
  k=mix(k,C(255,243,213),smoothstep(.96-o,.96+o,lam)*mix(.55,1.,cerca));
  k=mix(k,C(3,150,196),smoothstep(.27,.30,-t1)*smoothstep(.02,.10,-e/m)*.9);
  // la luz que baja también corre por las piedras
  vec2 a=vec2(g3(vec3(P*.006+3.+se,Z*6.),6.),g3(vec3(P*.006+19.+se,Z*6.),6.));
  float v=g3(vec3(P*vec2(.0085,.015)+a*.9+se,Z*10.),10.), wv=max(fwidth(v),1e-4);
  k=mix(k,C(255,243,213),smoothstep(.026+wv,.026-wv,abs(v))*.62*smoothstep(.12,.32,lam)*cerca);
  k=mix(C(96,192,224),k,mix(.62,1.,cerca));
  c=mix(c,k,smoothstep(.75,-.75,e));
  c=mix(c,C(10,112,160),(1.-smoothstep(1.,2.2,abs(e)))*mix(.5,.9,cerca));
}

float haz(vec2 P,vec2 V,float gra,float an,float r0,float r1,float va){
  float g=radians(gra+.45*sin(TAU*(Z+va))); vec2 D=P-V,u=vec2(sin(g),cos(g));
  float al=dot(D,u), pe=abs(dot(D,vec2(u.y,-u.x))), w=an*(.55+al/1500.);
  return smoothstep(w+.9,w-.9,pe)*smoothstep(r0,r0+70.,al)*smoothstep(r1,r1-210.,al);
}
float estrella(vec2 p,float L){ p=abs(p); float w=1.2+L*.045;
  float a=exp(-p.x*p.x/(w*w))*exp(-p.y*3./L)+exp(-p.y*p.y/(w*w))*exp(-p.x*3./L);
  return clamp(a*.95+exp(-dot(p,p)/(L*L*.022)),0.,1.); }

vec3 pinta(vec2 P){
  Y0=uLinea; YH=uHorizonte; Z=uT/uDur;
  float h=P.y-Y0;
  if(h<-95.) return PAPEL;
  vec3 c;
  if(P.y<YH+2.) c=superficie(P); else c=arena(P);
  c=mix(c,C(66,188,222),smoothstep(26.,0.,abs(P.y-YH))*.75);
  // piedras, de la más lejana a la más cercana; coordenadas contadas desde el horizonte
  float b=YH;
  piedra(c,P,vec4(262.,b+34.,152.,88.),1.,.25,0.);
  piedra(c,P,vec4(812.,b+40.,158.,92.),2.,.25,0.);
  piedra(c,P,vec4(28.,b+66.,250.,205.),3.,.72,.7);
  piedra(c,P,vec4(1062.,b+50.,232.,196.),4.,.72,.5);
  piedra(c,P,vec4(338.,b+176.,140.,86.),5.,.80,.5);
  piedra(c,P,vec4(772.,b+182.,146.,90.),6.,.80,.6);
  piedra(c,P,vec4(552.,b+300.,150.,70.),7.,.90,.6);
  piedra(c,P,vec4(18.,b+366.,286.,232.),8.,1.,1.);
  piedra(c,P,vec4(1074.,b+356.,304.,246.),9.,1.,1.);
  piedra(c,P,vec4(372.,b+438.,150.,94.),10.,1.,.8);
  piedra(c,P,vec4(716.,b+452.,186.,104.),11.,1.,.9);

  // rayos: vienen de un punto arriba de la línea de agua
  vec2 V=vec2(540.,Y0-240.); vec3 R=C(255,242,217); float bajo=smoothstep(12.,60.,h);
  #define PU(k,f) (.5+.5*sin(TAU*(Z*k+f)))
  c=mix(c,R,bajo*.30*haz(P,V,-33.,7.,300.,1010.,.1)*PU(3.,.2));
  c=mix(c,R,bajo*.90*haz(P,V,-26.,4.4,430.,1010.,.3)*(.55+.45*PU(2.,.6)));
  c=mix(c,R,bajo*.28*haz(P,V,-19.,9.,280.,960.,.7)*PU(3.,.5));
  c=mix(c,R,bajo*.92*haz(P,V,-13.5,3.6,360.,1000.,.5)*(.5+.5*PU(3.,.1)));
  c=mix(c,R,bajo*.32*haz(P,V,-8.,8.,300.,900.,.9)*PU(4.,.8));
  c=mix(c,R,bajo*.80*haz(P,V,-4.,2.2,450.,860.,.2)*PU(4.,.3));
  c=mix(c,R,bajo*.34*haz(P,V,1.,9.,270.,1040.,.4)*(.4+.6*PU(2.,.9)));
  c=mix(c,R,bajo*.86*haz(P,V,6.5,2.6,470.,900.,.8)*PU(3.,.7));
  c=mix(c,R,bajo*.26*haz(P,V,16.,10.,290.,930.,.6)*PU(3.,.35));
  c=mix(c,R,bajo*.44*haz(P,V,21.5,8.,310.,1040.,.15)*(.4+.6*PU(2.,.15)));
  c=mix(c,R,bajo*.94*haz(P,V,28.,4.8,330.,1100.,.55)*(.6+.4*PU(2.,.4)));
  c=mix(c,R,bajo*.60*haz(P,V,36.,2.4,420.,960.,.05)*PU(3.,.95));

  // espuma: el borde del agua y los huecos claros de abajo
  if(h<150.){
    float e=g3(vec3(P*vec2(.0105,.021),Z*9.),9.)+.55*g3(vec3(P*vec2(.028,.055)+9.,Z*15.),15.)+.32*g3(vec3(P*vec2(.071,.125)+4.,Z*21.),21.);
    float m=e+(h<0.?h*.0125:h*.0082)+.02, wm=max(fwidth(m),1e-4);
    c=mix(PAPEL,c,smoothstep(-.75,.75,m/wm));
    c=mix(c,C(30,140,190),(1.-smoothstep(.7,1.9,abs(m)/wm))*.75);
  }
  // luces que queman y destellos
  for(int i=0;i<7;i++){ vec3 a=azar(vec3(float(i),71.,3.)); float k=3.+floor(a.z*2.99), fa=Z*k+a.x, ep=mod(floor(fa),k);
    vec3 b2=azar(vec3(float(i),ep,91.)); float r=mix(9.,27.,b2.z), pu=pow(sin(3.14159265*fract(fa)),2.);
    vec2 o=vec2(540.+(b2.x-.5)*430.,Y0+34.+b2.y*150.); c=mix(c,vec3(1.),smoothstep(r*1.7,r*.35,length((P-o)*vec2(.72,1.)))*pu*.95); }
  for(int i=0;i<24;i++){ vec3 a=azar(vec3(float(i),17.,5.)); float k=4.+floor(a.z*4.99), fa=Z*k+a.x, ep=mod(floor(fa),k);
    vec3 b2=azar(vec3(float(i),ep,29.)), b3=azar(vec3(float(i),ep,43.)); float pu=pow(sin(3.14159265*fract(fa)),3.);
    float y=b2.y*b2.y, x=(b2.x+b3.x-1.); vec2 o=vec2(540.+x*mix(330.,150.,y),Y0+70.+y*(YH-Y0-40.)); float L=mix(34.,11.,y)*(.6+.6*b3.y);
    vec2 v=P-o; if(max(abs(v.x),abs(v.y))<L*2.2) c=mix(c,vec3(1.),estrella(v,L)*pu); }
  return c;
}
// Agua de cerca, sin perspectiva ni horizonte: el relleno de las letras y de las barras.
vec3 relleno(vec2 P){
  Z=uT/uDur; vec2 w=P/100.; float bajo=clamp((P.y-uCaja.y)/uCaja.w,0.,1.);
  vec2 a=vec2(g3(vec3(w*vec2(.9,1.5)+7.3,Z*7.),7.),g3(vec3(w*vec2(.9,1.5)+31.7,Z*7.),7.));
  vec2 q=w+a*vec2(.42,.16);
  float f=g3(vec3(q*vec2(1.15,2.9),Z*11.),11.)+.5*g3(vec3(q*vec2(2.5,6.4)+3.7,Z*17.),17.), wf=max(fwidth(f),1e-4);
  vec3 c=mix(C(10,134,190),C(4,112,172),bajo);
  c=mix(c,mix(C(28,160,206),C(12,136,192),bajo),paso(f,-.17,wf));
  c=mix(c,mix(C(69,184,220),C(40,162,208),bajo),paso(f,.03,wf));
  c=mix(c,mix(C(150,214,232),C(112,192,222),bajo),paso(f,.25,wf));
  float li=max(raya(f,.03,wf,.8),max(raya(f,.25,wf,.7),.6*raya(f,-.17,wf,.5)));
  c=mix(c,C(4,92,150),li*.55);
  vec2 cs=vec2(1.35,.62), g=w/cs, ig=floor(g);
  for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){
    vec2 k=ig+vec2(i,j); vec3 h=azar(vec3(k,111.)), m=azar(vec3(k,123.)), n=azar(vec3(k,137.));
    if(h.z>.40) continue;
    float vel=2.+floor(n.x*2.99), fa=fract(Z*vel+n.y), vida=smoothstep(0.,.16,fa)*smoothstep(1.,.80,fa);
    vec2 r=cs*vec2(mix(.24,.52,m.y),mix(.22,.44,m.z))*sqrt(vida)+1e-4, e=(w+a*vec2(.2,.07)-(k+.5+(h.xy-.5)*.7)*cs)/r;
    float dd=length(e)-1.+.32*g3(vec3(e*.95+h.xy*50.,Z*9.+floor(n.z*9.)),9.), gp=max(fwidth(dd),1e-4);
    vec3 co = m.x<.26 ? C(240,170,154) : (m.x<.40 ? C(134,196,40) : (m.x<.58 ? C(255,243,213) : (m.x<.80 ? C(189,215,224) : C(93,171,135))));
    c=mix(c,co,smoothstep(.75,-.75,dd/gp)*.94);
    c=mix(c,C(4,92,150),(1.-smoothstep(.8,1.9,abs(dd)/gp))*.55*step(.02,vida));
  }
  float G=.5+1.5*g3(vec3(q*vec2(.8,1.9)+11.,Z*13.),13.)+.5*g3(vec3(q*vec2(2.6,6.)+5.,Z*19.),19.)-.30*bajo;
  c=mix(c,C(64,230,247),.85*smoothstep(.80,.84,G));
  c=mix(c,C(178,249,252),.9*smoothstep(1.02,1.06,G));
  c=mix(c,vec3(1.),.95*smoothstep(1.22,1.26,G));
  return c;
}
void main(){
  if(uRelleno>.5){ vec2 P=uCaja.xy+vec2(gl_FragCoord.x,uRes.y-gl_FragCoord.y)*(uCaja.zw/uRes); sal=vec4(relleno(P),1.); return; }
  vec2 P=vec2(gl_FragCoord.x,uRes.y-gl_FragCoord.y)*(1080./uRes.x);
  sal=vec4(pinta(P),1.);
}
`;

// Un lienzo propio de WebGL. escena() pinta el cuadro entero; relleno() pinta solo el agua de cerca de una caja de la página.
window.creaAgua = function (duracion = 10) {
  const cv = document.createElement('canvas');
  const gl = cv.getContext('webgl2', { antialias: false, preserveDrawingBuffer: true, alpha: false });
  if (!gl) throw new Error('este Chrome no tiene WebGL 2');
  const sh = (tipo, src) => {
    const s = gl.createShader(tipo);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  };
  const pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, '#version 300 es\nin vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'));
  gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, AGUA_FS));
  gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(pr));
  gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const lp = gl.getAttribLocation(pr, 'p');
  gl.enableVertexAttribArray(lp);
  gl.vertexAttribPointer(lp, 2, gl.FLOAT, false, 0, 0);
  const U = n => gl.getUniformLocation(pr, n);
  const pinta = (w, h, t, f) => {
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    gl.viewport(0, 0, w, h);
    gl.uniform2f(U('uRes'), w, h);
    gl.uniform1f(U('uT'), t % duracion);
    gl.uniform1f(U('uDur'), duracion);
    f();
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    const e = gl.getError();
    if (e) throw new Error('WebGL dio el error ' + e);
    return cv;
  };
  return {
    escena: (t, ancho, linea, horizonte) => pinta(ancho, Math.round(ancho * 1920 / 1080), t, () => {
      gl.uniform1f(U('uRelleno'), 0);
      gl.uniform1f(U('uLinea'), linea);
      gl.uniform1f(U('uHorizonte'), horizonte);
    }),
    relleno: (t, x, y, w, h, escala = 2) => pinta(Math.ceil(w * escala), Math.ceil(h * escala), t, () => {
      gl.uniform1f(U('uRelleno'), 1);
      gl.uniform4f(U('uCaja'), x, y, w, h);
    }),
  };
};
