// Makhluk 3D (dihitung per piksel, bukan gambar): 0 = perempuan bermulut menganga, 1 = makhluk berbulu, 2 = si muka rata
window.MAKHLUK=`#version 300 es
precision highp float;in vec2 v;out vec4 o;
uniform float t,tipe,rahang,raih,bakar,hidup,fw;uniform vec4 kotak;uniform vec3 putar,Lapi,Capi,Llam,Clam;uniform vec2 mata;
#define T0 (tipe<.5)
#define T1 (tipe>.5&&tipe<1.5)
#define T2 (tipe>1.5&&tipe<2.5)
#define T3 (tipe>2.5&&tipe<3.5)
#define T4 (tipe>3.5)
float h1(vec3 p){p=fract(p*vec3(.1031,.11369,.13787));p+=dot(p,p.yzx+19.19);return fract((p.x+p.y)*p.z);}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){return n3(p)*.55+n3(p*2.1+7.)*.28+n3(p*4.3+3.)*.17;}
mat2 R(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float el(vec3 p,vec3 r){float k0=length(p/r),k1=length(p/(r*r));return k0*(k0-1.)/k1;}
float cap(vec3 p,vec3 a,vec3 b,float r1,float r2){vec3 pa=p-a,ba=b-a;float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);return length(pa-ba*h)-mix(r1,r2,h);}
float su(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float sk(float a,float b,float k){float h=max(k-abs(-a-b),0.)/k;return max(a,-b)+h*h*k*.25;}
float mt;void ambil(inout float d,float e,float m){if(e<d){d=e;mt=m;}}
float gigi(vec3 p,float lebar,float pj,float up){float n=13.;float x=p.x/lebar*n;float id=clamp(floor(x+.5),-6.,6.);float r=h1(vec3(id,up*3.,2.));vec3 q=p;q.x-=id/n*lebar;q.z+=abs(id)*abs(id)*.0036;float L=pj*(.55+.7*r);return cap(q,vec3(0),vec3((r-.5)*.03,-up*L,.012),.0165,.002);}
float tangan(vec3 p,vec3 w,vec3 d,float s,float sc){ // telapak di w, arah jari d
 vec3 z=normalize(d),x=normalize(cross(vec3(0,1,0),z)),y=cross(z,x);vec3 q=vec3(dot(p-w,x),dot(p-w,y),dot(p-w,z))/sc;if(length(q)>1.1)return (length(q)-.85)*sc;float e=el(q-vec3(0,0,.06),vec3(.085,.035,.11));
 for(int i=0;i<4;i++){float f=float(i)-1.5;float g=.10*sin(t*3.+f*1.7+s)+.05*sin(t*11.+f*3.);vec3 a=vec3(f*.047,0.,.14),b=a+vec3(f*.045,.075-.05*g,.20),c=b+vec3(f*.022,-.10-g*.9,.185),k=c+vec3(f*.01,-.115,.06);
  e=su(e,cap(q,a,b,.021,.0165),.02);e=su(e,cap(q,b,c,.0195,.013),.008);e=min(e,cap(q,c,k,.0125,.0015));}
 vec3 a=vec3(-s*.075,-.005,.05),b=a+vec3(-s*.10,.01,.09),c=b+vec3(-s*.015,-.05,.12);e=su(e,cap(q,a,b,.024,.018),.02);e=su(e,cap(q,b,c,.017,.006),.008);return e*sc;}
float sisik(vec2 q){q*=vec2(1.,1.35);vec2 i=floor(q);float m=9.;for(int y=0;y<2;y++)for(int x=-1;x<2;x++){vec2 c=i+vec2(float(x)+.5*mod(i.y+float(y),2.),float(y));vec2 d=q-c-vec2(.5,.0);m=min(m,length(d*vec2(1.,.8)));}return clamp(1.-m*1.35,0.,1.);}
float naga(vec3 p){float j=rahang;vec3 k=p;k.xz=k.xz*R(putar.x);k.yz=k.yz*R(putar.y-.10);k.xy=k.xy*R(putar.z);vec3 m=vec3(abs(k.x),k.yz);
 float d=el(k-vec3(0,.14,-.22),vec3(.44,.36,.58));d=su(d,el(k-vec3(0,.02,.42),vec3(.30,.19,.56)),.20);d=su(d,el(m-vec3(.12,.07,.86),vec3(.11,.09,.13)),.09);
 d=su(d,cap(m,vec3(.14,.29,.42),vec3(.42,.42,-.12),.085,.10),.08);d=su(d,el(m-vec3(.36,-.06,-.02),vec3(.15,.20,.26)),.12);
 vec3 q=k-vec3(0,-.16,-.25);q.yz=q.yz*R(-(.10+.62*j));float rh=el(q-vec3(0,-.10,.50),vec3(.255,.105,.60));rh=su(rh,el(vec3(abs(q.x),q.yz)-vec3(.26,-.04,.08),vec3(.12,.15,.22)),.1);
 float mul=el(k-vec3(0,-.20-.20*j,.42),vec3(.225,.05+.26*j,.62));d=sk(d,mul,.05);rh=sk(rh,el(q-vec3(0,.02,.50),vec3(.20,.085,.56)),.04);
 d=sk(d,el(m-vec3(.245,.17,.36),vec3(.13,.075,.13)),.05);d=sk(d,el(m-vec3(.085,.115,.965),vec3(.035,.028,.05)),.03);
 // leher meliuk ke belakang
 vec3 a=vec3(0,-.05,-.55);float s0=1e3;for(int i=0;i<9;i++){float f=float(i)+1.;vec3 b=vec3(.55*sin(f*.85+t*.6),-.10-.42*f+.22*sin(f*1.1),-.55-.30*f);s0=su(s0,cap(p,a,b,.36+.02*f,.38+.02*f),.10);a=b;}
 float tub=su(d,s0,.22);tub=su(tub,rh,.03);
 vec2 u=vec2(atan(k.x,k.y+.25)*7.,k.z*8.);float sc=sisik(u)*smoothstep(.95,.55,k.z);tub-=.030*sc+.010*(fb(k*10.)-.5);
 for(int i=0;i<5;i++){float f=float(i);tub=su(tub,cap(m,vec3(.20+.06*f,.40-.03*f,.28-.13*f),vec3(.24+.10*f,.56-.02*f,.16-.17*f),.045,.006),.03);}
 mt=6.;float e=tub;
 for(int i=0;i<9;i++){float f=float(i)/8.;float r=h1(vec3(f*9.,1.,2.));float bs=i==1?2.1:1.;vec3 b0=vec3(mix(.245,.10,f*f*f),-.075-.01*f,mix(.02,.90,f));ambil(e,cap(m,b0,b0+vec3(-.01,-(.10+.05*r)*bs,.02),.027*sqrt(bs),.003),2.);vec3 mq=vec3(abs(q.x),q.yz);vec3 b1=vec3(mix(.205,.085,f*f*f),-.02,mix(.10,.98,f));float b2=i==7?1.9:1.;ambil(e,cap(mq,b1,b1+vec3(0,(.08+.05*r)*b2,.02),.023*sqrt(b2),.003),2.);}
 ambil(e,cap(m,vec3(.24,.42,-.25),vec3(.42,.80,-.62),.085,.055),7.);ambil(e,cap(m,vec3(.42,.80,-.62),vec3(.36,1.18,-.80),.055,.006),7.);ambil(e,cap(m,vec3(.36,.62,-.45),vec3(.66,.86,-.52),.040,.004),7.);
 float mh=max(length(k.xz-vec2(0,-.05))-.20+.17*smoothstep(.42,.98,k.y)+.022*sin(atan(k.x,k.z+.05)*8.),abs(k.y-.70)-.30);mh-=.018*sin(k.y*42.);ambil(e,mh*.7,7.);
 for(int i=0;i<2;i++){float f=float(i);vec3 w=m+vec3(.03*sin(k.y*7.+t*2.),0,0);ambil(e,cap(w,vec3(.17,.02,.90),vec3(.52+.1*f,-.25-.3*f,.95),.016,.010),1.);ambil(e,cap(w,vec3(.52+.1*f,-.25-.3*f,.95),vec3(.44+.25*f,-.85-.2*f,.75),.010,.002),1.);}
 ambil(e,length(m-vec3(.245,.165,.325))-.072,4.);vec3 ld=q-vec3(.03*sin(t*4.+q.z*5.),-.0,.45);ambil(e,el(ld,vec3(.085,.028,.42)),3.);return e;}
float topeng(vec3 p){float j=rahang;vec3 k=p;k.xz=k.xz*R(putar.x);k.yz=k.yz*R(putar.y);k.xy=k.xy*R(putar.z*.7);vec3 m=vec3(abs(k.x),k.yz);
 float d=el(k-vec3(0,.05,-.10),vec3(.70,.86,.40));d=sk(d,el(k-vec3(0,.05,-.42),vec3(.62,.78,.42)),.05);
 d=su(d,cap(m,vec3(.06,.36,.30),vec3(.42,.52,.18),.085,.05),.05);d=su(d,cap(m,vec3(.42,.52,.18),vec3(.52,.74,.05),.05,.012),.05);
 d=su(d,el(m-vec3(.13,-.10,.36),vec3(.115,.09,.12)),.05);d=su(d,cap(k,vec3(0,.26,.30),vec3(0,-.06,.44),.075,.11),.06);d=su(d,el(m-vec3(.44,-.16,.15),vec3(.20,.17,.17)),.10);
 d=sk(d,length(m-vec3(.285,.20,.36))-.200,.06);
 float jm=.05+.30*j;d=sk(d,el(vec3(m.x,k.y+.42+.10*j-.32*m.x*m.x,k.z-.28),vec3(.50,jm,.34)),.03);
 float dg=el(k-vec3(0,-.84-.26*j,.06),vec3(.36,.14,.20));dg=su(dg,cap(m,vec3(.56,-.22,-.02),vec3(.44,-.62-.24*j,.0),.10,.09),.1);dg=su(dg,cap(m,vec3(.44,-.62-.24*j,.0),vec3(.22,-.84-.26*j,.05),.09,.10),.12);d=su(d,dg,.08);
 float uk=sin(length((m.xy-vec2(.44,-.16))*vec2(1.,1.2))*52.)*smoothstep(.24,.10,length(m.xy-vec2(.44,-.16)));uk+=sin(k.y*60.-m.x*30.)*smoothstep(.62,.72,k.y)*.8;uk+=sin((k.y-.34-m.x*.35)*70.)*smoothstep(.13,.05,abs(k.y-.42-m.x*.3))*.6;d-=.010*uk;
 float rt=abs(n3(vec3(k.xy*4.,1.))-.5)+.35*abs(n3(vec3(k.xy*11.,4.))-.5);d+=.030*smoothstep(.055,.0,rt);d+=.008*(fb(k*14.)-.5);
 float ps=max(length(m.xy-vec2(.285,.20))-.195,0.);
 mt=8.;float e=d; ambil(e,length(m-vec3(.285,.20,.20))-.135,9.);
 for(int s=0;s<2;s++){float up=s==0?1.:-1.;float yb=s==0?(-.375+.05*j):(-.50-.40*j);for(int i=0;i<5;i++){float f=float(i);float x=.045+f*.088;vec3 c=vec3(x,yb+.32*x*x-up*.035,.40-.42*x*x);vec3 q=abs(m-c)-vec3(.036,.052,.030);float b=length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-.010;ambil(e,b,2.);}}
 ambil(e,cap(m,vec3(.40,-.44-.36*j,.34),vec3(.50,-.18-.30*j,.46),.050,.034),2.);ambil(e,cap(m,vec3(.50,-.18-.30*j,.46),vec3(.44,.02-.26*j,.52),.034,.004),2.);ambil(e,cap(m,vec3(.22,-.38,.42),vec3(.25,-.62,.50),.040,.005),2.);
 float an=atan(k.x,k.y);float rb=length(k.xy*vec2(1.,.86));float hr=max(rb-1.18-.22*n3(vec3(an*9.,1.,t*.5))-.10*sin(an*3.+t),.60-rb);hr=max(hr,abs(k.z+.20+.25*(rb-.7))-.09-.05*n3(vec3(an*16.,rb*2.,3.)));hr-=.034*sin(an*58.+n3(vec3(an*6.,rb*3.,0.))*8.);ambil(e,hr*.55,1.);
 vec3 cq=p-vec3(0,-1.75,-.45);float cn=el(cq,vec3(.42,1.0,.22))-.05*sin(atan(cq.x,cq.z)*9.+cq.y*3.+t*.5)-.06*n3(cq*5.);ambil(e,cn*.7,5.);return e;}
float map(vec3 p){mt=0.;if(T3)return naga(p)*.86;if(T4)return topeng(p)*.8;float d=1e3;float j=rahang;vec3 P=p;
 // ---- badan (mengikuti kepala dengan jeda) ----
 vec3 b=p;float be=T1?1.25:1.;
 if(T2){b.x+=sin(p.y*1.6+t*1.4)*.10*smoothstep(-.3,-1.5,p.y);}
 float leher=T2?cap(b,vec3(0,-.42,-.08),vec3(.0,-1.55,-.28),.085,.13):cap(b,vec3(0,-.42,-.1),vec3(0,-.98,-.25),.105*be,.15*be);
 leher-=.012*abs(sin(atan(b.x,b.z)*7.));
 float by=T2?-1.95:-1.42;vec3 q=b-vec3(0,by,-.36);
 float dada=el(q,vec3(.50*be,.62,.29*be));dada=su(dada,cap(b,vec3(-.50*be,by+.32,-.34),vec3(.50*be,by+.32,-.34),.13*be,.13*be),.2);
 if(!T1){float rb=sin(q.y*30.+abs(q.x)*7.);dada+=.018*smoothstep(.1,.9,rb)*smoothstep(.62,.2,abs(q.y+.05))*smoothstep(.03,.12,abs(q.x));dada=sk(dada,el(q-vec3(0,-.52,.27),vec3(.24,.22,.17)),.12);}
 dada=su(dada,el(q-vec3(0,-.85,.02),vec3(.36*be,.6,.22*be)),.22);
 float kulit=su(leher,dada,.16);
 // ---- lengan ----
 for(int i=0;i<2;i++){float s=i==0?-1.:1.;float u=clamp(raih+.10*sin(t*2.3+s),0.,1.2)*(i==0?1.:.86);vec3 sh=vec3(s*.56*be,by+.33,-.34);
  vec3 tg=mix(vec3(s*.86*be,by-1.15,.18),vec3(s*(.74+.05*sin(t*1.7+s)),by+.66+.09*sin(t*2.1+s*2.),1.25),u);vec3 md=(sh+tg)*.5+vec3(s*(.36-.08*u),-.16-.10*u,-.12);
  float a=cap(b,sh,md,.105*be*be,.066*be*be);a=su(a,cap(b,md,tg,.074*be*be,.040*be),.05);kulit=su(kulit,a,.09);vec3 dr=mix(vec3(s*.12,-1.,.25),vec3(s*.16,.86,.52),smoothstep(.1,.8,u));kulit=su(kulit,tangan(b,tg,dr,s,T1?1.35:1.12),.03);}
 // ---- kepala ----
 vec3 k=p;k.xz=k.xz*R(putar.x);k.yz=k.yz*R(putar.y);k.xy=k.xy*R(putar.z);float ax=abs(k.x);vec3 m=vec3(ax,k.yz);
 float c;
 if(T1){c=el(k-vec3(0,.10,-.06),vec3(.47,.44,.46));c=su(c,el(k-vec3(0,-.17,.20),vec3(.34,.27,.30)),.16);c=su(c,cap(m,vec3(.0,.13,.36),vec3(.33,.19,.24),.085,.07),.10);c=su(c,el(m-vec3(.27,-.09,.26),vec3(.13,.10,.12)),.08);}
 else{c=el(k-vec3(0,.15,-.07),T2?vec3(.36,.40,.42):vec3(.385,.45,.45));c=su(c,el(k-vec3(0,-.17,.07),vec3(.255,.36,.285)),.15);if(T0){c=su(c,cap(m,vec3(.05,.145,.36),vec3(.25,.125,.27),.045,.035),.07);c=su(c,el(m-vec3(.215,-.085,.235),vec3(.07,.042,.07)),.07);}}
 // rahang bawah turun, pipi tertarik
 float J=j*(T2?.34:T1?.30:.46);vec3 dg=vec3(0,-.44-J,.16-J*.22);float rh=el(k-dg,vec3(T1?.25:T2?.215:.155,.10,.155));for(int i=0;i<2;i++)rh=su(rh,cap(m,vec3(.215*be,-.10,.08),vec3((T1?.19:T2?.20:.115),dg.y+.03,dg.z-.04),.062*be,.045*be),.09);c=su(c,rh,.10);
 // rongga mulut
 float ml=T2?mix(.24,.30,j):(T1?.225:.105+.045*j);float mc=el(k-vec3(0,-.315-J*.47,.33-J*.10),vec3(ml,.030+J*.56,.27)+(T2?vec3(0,.02,0):vec3(0)));if(T2){float ck=el(vec3(m.x,k.y-.10*smoothstep(.12,.34,m.x),k.z)-vec3(.17,-.27,.20),vec3(.16,.028+.05*j,.22));mc=su(mc,ck,.05);}c=sk(c,mc,.045);
 if(T0){c=sk(c,el(m-vec3(.150,.045,.365),vec3(.105,.095,.16)),.05);c=sk(c,el(m-vec3(.028,-.125,.37),vec3(.020,.045,.07)),.03);c=sk(c,el(m-vec3(.30,-.23,.20),vec3(.10,.15,.12)),.10);}
 if(T1){c=sk(c,el(m-vec3(.165,.055,.40),vec3(.082,.055,.12)),.045);c=sk(c,el(m-vec3(.055,-.085,.50),vec3(.030,.030,.07)),.03);}
 if(T2){c+=.010*sin(k.y*46.+sin(k.x*18.)*2.)*smoothstep(.30,.0,abs(k.y-.05))*smoothstep(.1,.35,k.z);c=sk(c,el(m-vec3(.145,.06,.40),vec3(.105,.085,.12)),.07);c=sk(c,el(m-vec3(.030,-.10,.40),vec3(.020,.05,.07)),.03);c=sk(c,el(m-vec3(.28,-.12,.18),vec3(.09,.12,.10)),.09);}
 float kasar=(fb(k*9.)-.5)*.030+(n3(k*34.)-.5)*.010;if(T1){}else c+=kasar*(T2?.35:1.);
 kulit=su(kulit,c,T2?.08:.06);
 if(T1){float bl=fb(vec3(p.x*17.,p.y*3.6+t*.3,p.z*17.));float mk=smoothstep(.30,.48,length((k-vec3(0,-.07,.40))*vec3(1.,.95,.8)));kulit-=mk*(bl*.17+n3(vec3(p.x*46.,p.y*9.,p.z*46.))*.05)-.02;}
 mt=0.;d=kulit;
 // gigi & lidah
 float gl=ml*1.62;vec3 g0=k-vec3(0,-.285,.335),g1=k-vec3(0,dg.y+.075,dg.z+.125);
 ambil(d,gigi(g0,gl,T2?.13:.085,1.),2.);ambil(d,gigi(g1,gl*.88,T2?.12:.07,-1.),2.);
 if(T1){for(int i=0;i<1;i++){ambil(d,cap(m,vec3(.135,dg.y+.06,dg.z+.13),vec3(.185,dg.y+.30,dg.z+.19),.034,.004),2.);ambil(d,cap(m,vec3(.125,-.27,.40),vec3(.13,-.42,.44),.026,.004),2.);}}
 // bola mata
 if(!T2){ambil(d,length(m-vec3(T1?.165:.150,T1?.055:.045,T1?.335:.265))-(T1?.040:.050),4.);}
 // rambut
 if(T2){for(int i=0;i<4;i++){float f=float(i);float s2=i<2?-1.:1.;ambil(d,cap(k+vec3(.03*sin(k.y*9.+f*2.+t*1.4),0,0),vec3(s2*(.12+.12*mod(f,2.)),.44,.05),vec3(s2*(.36+.05*mod(f,2.)),-1.0-.25*f,.12+.1*mod(f,2.)),.014,.004),1.);}}
 if(T0){vec3 r=p;r.x+=.10*sin(p.y*1.7+t*1.3)*smoothstep(.2,-1.6,p.y);r.z-=.05*sin(p.y*2.3+t*1.9);float a=atan(r.x,r.z+.12);
  float hr=el(k-vec3(0,.17,-.10),vec3(.445,.485,.485));hr=su(hr,el(r-vec3(0,-.85,-.30),vec3(.47,1.75,.27)),.24);
  float buka=el(k-vec3(-.035,-.24,.52),vec3(.205+.03*sin(k.y*9.),.66,.42));hr=sk(hr,buka,.05);
  hr-=.030*sin(a*46.+n3(vec3(a*7.,p.y*2.,0.))*7.)*.5+.045*(n3(vec3(a*19.,p.y*1.3,1.))-.4);
  for(int i=0;i<5;i++){float f=float(i);float x0=-.17+f*.085;hr=min(hr,cap(k+vec3(.03*sin(k.y*11.+f*2.+t),0,0),vec3(x0*.7,.36,.36),vec3(x0+.03*sin(f*4.),-.55-.12*f*sin(f*7.),.40),.0095,.003));}
  ambil(d,hr*.72,1.);
  vec3 gq=b-vec3(0,by-.62,-.34);float ga=atan(gq.x,gq.z),lp=sin(ga*11.+gq.y*2.2+n3(vec3(ga*3.,gq.y*1.4,2.))*6.);float gn=el(gq,vec3(.44,1.15,.27)*(1.+.10*smoothstep(.0,-1.2,gq.y)))-.030*lp-.05*(n3(vec3(ga*5.,gq.y*3.,5.))-.5);gn=max(gn,b.y-by-.22+.10*sin(b.x*13.)+.06*n3(b*9.));ambil(d,gn*.7,5.);}
 return d;}
vec3 nor(vec3 p){vec2 e=vec2(.0045,-.0045);return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx));}
void main(){vec2 s=(vec2(v.x,1.-v.y)*vec2(786.,1397.)-kotak.xy)/kotak.z;s.y=-s.y;if(abs(s.x)>2.4||s.y>2.3||s.y<-3.6){o=vec4(0);return;}
 vec3 ro=vec3(0,-.15,4.2),rd=normalize(vec3(s.x,s.y+.15,-4.2));float z=1.9,d=0.;bool kena=false;vec3 p;float dk=9.;
 for(int i=0;i<84;i++){p=ro+rd*z;d=map(p);dk=min(dk,d);if(d<.0022*z*.6){kena=true;break;}z+=d*.78;if(z>6.6)break;}
 float asap=0.;if(!kena){float a=smoothstep(.10,.0,dk)*.0;o=vec4(0,0,0,a);return;}
 map(p);float M=mt;vec3 n=nor(p);float ao=0.;for(int i=1;i<5;i++){float h=.035*float(i*i)*.55+.01;ao+=(h-map(p+n*h))/float(i);}ao=clamp(1.-ao*3.6,0.,1.);
 vec3 al;float kil=.25;float f=fb(p*7.);
 if(M<.5){if(T0)al=mix(vec3(.36,.43,.45),vec3(.56,.61,.58),f);else if(T1)al=mix(vec3(.050,.040,.036),vec3(.15,.115,.09),f*f*1.4);else al=mix(vec3(.30,.33,.33),vec3(.52,.54,.51),f);
  if(!T1){float u=fb(p*vec3(15.,9.,15.)+3.);al*=mix(.74,1.,smoothstep(.0,.10,abs(u-.5)));al=mix(al,al*vec3(.62,.50,.62),smoothstep(.5,.72,n3(p*5.+9.)));}kil=T2?.55:.45;if(T1)kil=.2;}
 else if(M<1.5){al=vec3(.014,.015,.018);kil=.9;}else if(M<2.5){al=mix(vec3(.45,.36,.20),vec3(.74,.68,.52),n3(p*22.));kil=.8;}else if(M<3.5){al=vec3(.16,.035,.05);kil=1.;}else if(M<4.5){al=vec3(.01);kil=1.4;}else if(M>5.5&&M<6.5){al=mix(vec3(.030,.075,.070),vec3(.13,.21,.16),f);al=mix(al,vec3(.30,.20,.08),smoothstep(.55,.75,n3(p*6.))*.5);kil=1.1;}else if(M>6.5&&M<7.5){al=mix(vec3(.24,.15,.045),vec3(.52,.36,.12),f);kil=1.3;}else if(M>7.5&&M<8.5){float cr=n3(p*vec3(7.,7.,3.)+5.);al=mix(vec3(.13,.014,.012),vec3(.30,.040,.028),f);al=mix(al,vec3(.36,.33,.27),smoothstep(.70,.74,cr)*.7);al=mix(al,vec3(.035,.024,.018),smoothstep(.45,.70,fb(p*vec3(6.,3.,6.)+3.)));al*=mix(.35,1.,smoothstep(.0,.06,abs(n3(vec3(p.xy*4.,1.))-.5)+.35*abs(n3(vec3(p.xy*11.,4.))-.5)));kil=.9;}else if(M>8.5){al=mix(vec3(.50,.47,.40),vec3(.30,.10,.07),smoothstep(.52,.62,n3(p*26.)));kil=1.6;}else{al=mix(vec3(.10,.105,.10),vec3(.27,.28,.26),fb(p*vec3(9.,2.5,9.)))*(1.-.5*smoothstep(-1.4,-2.8,p.y));kil=.06;}
 vec3 V=-rd;vec3 c=al*vec3(.030,.045,.058)*ao;
 vec3 l1=normalize(Lapi-p),l2=normalize(Llam-p),l3=normalize(vec3(.55,.75,-.85));
 float d1=max(dot(n,l1),0.),d2=max(dot(n,l2),0.);
 float sh=1.;{float q=.06;for(int i=0;i<9;i++){float h=map(p+n*.02+l1*q);sh=min(sh,7.*h/q);q+=clamp(h,.05,.22);if(sh<.02)break;}sh=clamp(sh,0.,1.);}
 c+=al*Capi*d1*sh*mix(.5,1.,ao)+al*Clam*d2*mix(.4,1.,ao);
 if(M<.5&&!T1)c+=al*Capi*vec3(1.,.25,.15)*pow(clamp(dot(n,l1)*.5+.5,0.,1.),2.)*.12;
 c+=Capi*kil*pow(max(dot(n,normalize(l1+V)),0.),38.)*sh*.55+Clam*kil*pow(max(dot(n,normalize(l2+V)),0.),30.)*.5;
 float rim=pow(1.-max(dot(n,V),0.),3.2)*max(dot(n,l3)*.6+.55,0.);c+=vec3(.16,.34,.42)*rim*(M<1.5&&M>.5?.55:.85)*mix(.35,1.,ao);
 if(M>8.5){vec3 q=n;float pu=length(q.xy-vec2(putar.x*.4,-.05));al=vec3(0);c*=smoothstep(.13,.20,pu);c+=vec3(1.1,.20,.04)*smoothstep(.30,.20,pu)*smoothstep(.12,.17,pu)*hidup;}
 if(T3&&M>3.5&&M<4.5){vec3 q=n;q.xz=q.xz*R(putar.x);float sl=smoothstep(.10,.03,abs(q.x-.0));c+=vec3(1.7,1.0,.16)*smoothstep(-.1,.5,n.z)*(1.-sl*.96)*hidup;}
 else if(M>3.5&&M<4.5){float g=pow(max(dot(n,normalize(vec3(p.x*.2,.05,1.))),0.),T1?3.:14.);c+=(T1?vec3(1.6,.26,.05):vec3(1.25,.92,.62))*g*hidup;}
 float A=smoothstep(-3.3,-1.75,p.y+.25*(fb(vec3(p.xy*3.,t*.7))-.5));
 // terbakar menjadi bara
 float N=fb(p*4.2+vec3(0,-t*.25,0))*.8+n3(p*19.)*.2;float e=N-bakar*1.15+.06;if(e<0.)A=0.;c+=step(.001,bakar)*vec3(2.6,.72,.12)*smoothstep(.10,.0,e);c=mix(c,c*vec3(.35,.22,.18),smoothstep(.30,.06,e)*step(.001,bakar));
 o=vec4(c,A);}`;
