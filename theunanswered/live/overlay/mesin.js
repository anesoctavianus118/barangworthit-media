// Mesin gambar v2 (WebGL2): adegan ilustrasi hidup + tubuh Sang Penjaga yang bergerak per bagian
window.Mesin=(cv,PIK)=>{
const W=Math.round(1080/PIK),H=Math.round(1920/PIK);cv.width=W;cv.height=H;
const g=cv.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true});if(!g)return null;
const V=`#version 300 es
in vec2 a;out vec2 v;void main(){v=a*.5+.5;gl_Position=vec4(a,0,1);}`;
const COM=`#version 300 es
precision highp float;in vec2 v;out vec4 o;const vec2 S=vec2(786,1397);uniform float t;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.5,r=0.;for(int i=0;i<4;i++){r+=a*n2(p);p=p*2.03+17.;a*=.5;}return r/.94;}
mat2 R(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}`;
const FS=COM+`
uniform sampler2D T,M,TB,TK,TL;uniform vec4 cam;uniform vec2 par;uniform float bic,s0,hantu,fog,amb,swOn,awan,padam;uniform vec4 sw;uniform vec3 L0,L1,C0,C1;
uniform vec4 tub;uniform vec4 pose;uniform vec4 ch;uniform vec3 tint;uniform float ta;uniform vec3 api;uniform float retak,lubang,maju;uniform vec4 liar;uniform vec4 J[3],Jp[3];uniform sampler2D RL,DB,DL,DK,DR;uniform vec4 j0,j1,j2,j3,j4,kA,kB,j5;uniform sampler2D MX,BB,BR;uniform float mx,sinar;
vec4 lay(sampler2D X,vec2 q,vec4 b){vec2 u=(q-b.xy)/(b.zw-b.xy);if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)return vec4(0);return texture(X,u,-.6);}
vec4 over(vec4 a,vec4 b){float A=a.a+b.a*(1.-a.a);return vec4((a.rgb*a.a+b.rgb*b.a*(1.-a.a))/max(A,1e-4),A);}
vec3 nyala(vec2 q,vec2 b,vec2 r,float sp,out float al){vec2 p=(q-b)/r;p.y=-p.y;float n=fb(vec2(p.x*1.7+3.,p.y*1.5-t*sp)),m=fb(vec2(p.x*3.4,p.y*2.6-t*sp*1.7));
 p.x+=((n-.5)*1.25+(m-.5)*.75)*pow(max(p.y,0.),.8);float y=p.y,w=(1.-y)*(.5+.5*sqrt(max(y,0.)+.04));float e=w-abs(p.x)+(m-.5)*1.05*y;e*=smoothstep(-.12,.05,y);
 al=smoothstep(0.,.035,e);float k=e*1.45+(1.-y)*.2;vec3 c=api*.28;c=mix(c,api*vec3(.95,.62,.5),step(.07,e));c=mix(c,api*vec3(1.,1.05,1.),step(.3,k));c=mix(c,mix(api,vec3(1.,.95,.6),.55)*1.12,step(.52,k));c=mix(c,vec3(1.,.98,.86)*1.15,step(.8,k));return c;}
vec4 lamp(vec2 e){vec4 K=lay(TK,e,vec4(250,590,390,790));float kc=smoothstep(34.,18.,abs(e.x-314.))*smoothstep(662.,682.,e.y)*smoothstep(766.,748.,e.y);
 if(K.a>0.){float af;vec3 fl=nyala(e,vec2(312,758),vec2(24.+bic*5.,78.+bic*26.),1.7,af);K.rgb=mix(K.rgb,K.rgb*vec3(.9,.62,.4)+api*.22,kc*.75);K.rgb=mix(K.rgb,fl,af*kc);K.rgb+=api*kc*(.12+bic*.35);}return K;}
// j0: x,y kaki,skala,alfa  j1: hadap(putar 2.5D),fase langkah,besar langkah,miring  j2: angguk,tangan,balik,jauh
vec3 cahaya(vec3 n,vec2 q,float jr,float f){vec3 L=normalize(vec3(575.-q.x,(1110.-q.y)*.8,jr));float d=max(dot(n,L),0.),r=pow(clamp(1.-n.z,0.,1.),1.5);
 return api*f*(d*1.75)/(1.+pow(length(q-vec2(575,1110))/430.,2.)*1.4)+vec3(.12,.2,.25)*r*max(-n.x*.6-n.y*.8+.35,0.)*2.2;}
vec4 diri(vec2 q,float f){vec2 z=R(-j1.w)*(q-j0.xy)/j0.z;z.x*=j2.z;z+=vec2(430,1600);if(z.x<-60.||z.x>1000.||z.y<-40.||z.y>1690.)return vec4(0);
 // j4: ayun mantel,jongkok,goyang pinggul,naik-turun   kA/kB: geser x,geser y,angkat,jinjit tiap kaki
 {float h=1600.-z.y,L=900.,M=L*(1.-.42*j4.y);z.y=1600.-(h<M?h*L/M:h+L-M);}
 z.x=430.+(z.x-430.)*(1.+.16*j1.x*j1.x);vec4 F=vec4(0,0,942,1672);vec4 X=vec4(0);vec2 u=z;
 float dp0=kA.y>kB.y?1.:0.;
 for(int ii=0;ii<2;ii++){int i=(dp0>.5)?1-ii:ii;vec4 q4=i==0?kA:kB;vec2 k=z;float w=clamp((z.y+q4.z-1090.)/420.,0.,1.3),wb=smoothstep(0.,1.,w);
  k.x-=q4.x*w+j4.z*(1.-w)+sin(min(w,1.)*3.1416)*q4.z*.34*(i==0?-1.:1.);k.y+=(q4.z-q4.y)*wb;
  vec2 an=vec2(i==0?372.:508.,1530.);float fw=smoothstep(1440.,1540.,k.y);vec2 kf=an+R(q4.w*(i==0?1.:-1.)*.5)*(k-an);kf.y=an.y+(kf.y-an.y)*(1.+abs(q4.w)*.55);k=mix(k,kf,fw);
  if((i==0&&k.x<447.)||(i==1&&k.x>=447.)){vec4 c=lay(DK,k,F);c.rgb*=.80+.2*clamp(q4.y*.02+.6,0.,1.);X=over(c,X);if(c.a>.5)u=k;}}
 vec2 b=z;b.y+=j4.w;float cf=smoothstep(620.,1310.,b.y);b.x-=j4.z*(1.-cf*.55);b.x+=cf*cf*(j4.x+sin(t*1.5+b.y*.005)*5.);b.y+=cf*(b.x-430.)*j4.x*.0011;b.y+=cf*sin(b.x*.010+t*1.1)*3.;
 b.x-=(b.x-430.)*.035*j1.y*smoothstep(1000.,480.,b.y);
 float sf=smoothstep(590.,900.,b.x)*smoothstep(740.,690.,b.y);b.y+=(sin(t*2.7-b.x*.011)*20.+sin(t*4.3-b.x*.019)*7.)*sf;b.x+=(sin(t*1.9-b.x*.009)*10.+j4.x*.5)*sf;b.y+=sin(t*1.45)*3.*smoothstep(1000.,500.,b.y);
 vec2 b0=b;float hh=texture(DR,b/F.zw,2.6).b;b.x+=(hh-.5)*j1.x*46.;vec4 B=lay(DB,b,F);if(B.a>.5)u=b;X=over(B,X);
 vec2 nk=vec2(428,346),e=nk+R(j2.x)*(b0-nk);vec4 K=lamp(vec2(318,772)+(e-nk+vec2(-j1.x*16.,0))/1.55);float ik=K.a;X=over(K,X);
 vec2 el=vec2(246,628);vec2 a=el+R(j2.y)*(b-el);vec4 A=lay(DL,a,F);if(A.a>.5){u=a;ik=0.;}X=over(A,X);
 if(X.a<.01)return X;vec3 n=texture(DR,u/F.zw).rgb*2.-1.;n=vec3(-n.r*j2.z,-n.g,0);n.z=sqrt(max(1.-dot(n.xy,n.xy),.05));
 float dp=clamp((q.y-1200.)/160.,-1.,1.);vec3 l=cahaya(n,q,mix(120.,-60.,dp*.5+.5),f);vec3 lk=api*(.5+bic*.6)*smoothstep(420.,40.,length(z-vec2(428,300)))*max(-n.y*.7+n.z*.45,0.);
 vec3 c=X.rgb*(amb*.85+l*1.25+lk)+l*.055;X.rgb=mix(c,X.rgb*1.1,ik*.85);X.rgb=mix(X.rgb,vec3(.2,.29,.32),j2.w*(1.-ik*.9));X.a*=j0.w;return X;}
vec4 bukuan(vec2 q,float f){vec2 z=(q-j5.xy)/j5.z;z.x*=1.+.05*j1.x*j1.x;z+=vec2(393,425);vec2 F=vec2(786,1397);z.y+=sin(t*1.45)*3.*smoothstep(1100.,600.,z.y);z.x+=sin(t*.8)*2.5*smoothstep(1300.,500.,z.y);
 vec2 b0=z;float hh=texture(BR,z/F,2.6).b;z.x+=(hh-.5)*j1.x*34.;z.x+=smoothstep(1000.,1397.,z.y)*sin(t*1.2+z.y*.006)*6.;vec4 B=(z.x<0.||z.x>786.||z.y<380.||z.y>1395.)?vec4(0):texture(BB,z/F,-.6);
 vec2 e=R(j2.x)*(b0-vec2(393,432));vec4 K=lamp(vec2(318,772)+(e+vec2(-j1.x*16.,0))/1.47);vec4 X=over(K,B);if(X.a<.01)return X;
 vec3 n=texture(BR,z/F).rgb*2.-1.;n=vec3(-n.r,-n.g,0);n.z=sqrt(max(1.-dot(n.xy,n.xy),.05));vec3 l=cahaya(n,vec2(575.+(q.x-575.)*.5,min(q.y,1000.)),70.,f);
 float hal=smoothstep(.62,.8,dot(B.rgb,vec3(.5,.35,.15))*1.5); vec3 L=normalize(vec3((384.-z.x)*.8,850.-z.y,130.));float bk=max(dot(n,L),0.)/(1.+pow(length(z-vec2(384,850))/260.,2.))*smoothstep(1060.,940.,z.y);vec3 lk=api*(.6+bic*.6)*smoothstep(520.,60.,length(z-vec2(393,330)))*max(-n.y*.8+n.z*.5,0.);
 vec3 c=X.rgb*(amb*.8+l*1.0+lk*1.1+vec3(1.,.74,.36)*bk*sinar*mix(1.4,.35,hal))+l*.03+X.rgb*vec3(1.,.8,.45)*hal*sinar*.10;X.rgb=mix(c,X.rgb*1.1,K.a*.85);X.a*=j5.w;return X;}
void main(){vec2 p=vec2(v.x,1.-v.y)*S,C=cam.xy;vec2 q=C+R(cam.w)*(p-C)/cam.z;float d=texture(M,q/S).b;q+=par*(d-.45);vec4 m=texture(M,q/S);vec2 q0=q;
 for(int i=0;i<3;i++)if(J[i].z>0.){vec2 u=(q-J[i].xy)/J[i].zw;float w=smoothstep(1.,.35,length(u));q=mix(q,Jp[i].xy+R(Jp[i].z)*(q-Jp[i].xy)/(1.+Jp[i].w),w);}
 float an=smoothstep(.35,.75,fb(vec2(t*.23,3.)));float ga=(.55+an);
 q+=m.r*vec2(sin(t*1.5+q.y*.017+q.x*.012)*7.+sin(t*3.3+q.y*.05)*2.5,sin(t*1.9+q.x*.021)*3.5)*ga;
 q+=m.g*(1.-s0)*vec2(fb(vec2(q.x*.03,q.y*.03+t*2.6))-.5,fb(vec2(q.x*.03+9.,q.y*.03+t*2.2))-.5)*vec2(30,44)*(1.+bic*.6);
 float si=0.,sl=1.;if(swOn>0.){vec2 r=(q-sw.xy)/sw.zw;sl=length(r);si=smoothstep(1.,.75,sl)*swOn;r=R(si*(.16*sin(t*.5)+(1.-sl)*1.3*sin(t*.37+1.)))*r;r*=1.+si*.06*sin(t*1.7+sl*8.);q=mix(q,sw.xy+r*sw.zw,step(sl,1.));}
 if(hantu>0.){vec2 c=vec2(406,860);float a=m.a;q=mix(q,c+(q-c)/(1.+hantu*.85),a);q.x+=a*sin(t*1.3+q.y*.02)*5.;}
 vec3 c=texture(T,q/S,-.6).rgb;
 if(awan>0.){vec2 u=vec2(22,-3);float f1=fract(t*.02),f2=fract(t*.02+.5);vec3 x=mix(texture(T,(q-u*(f1-.5)*5.)/S).rgb,texture(T,(q-u*(f2-.5)*5.)/S).rgb,abs(f1*2.-1.));c=mix(c,x,m.a);c+=m.a*step(.9975,h(floor(q/3.)))*(.5+.5*sin(t*2.+q.x))*.7;}
 float f=.82+.12*sin(t*12.3)+.1*sin(t*23.7)+.1*(n2(vec2(t*7.,1.))-.5);
 c+=c*m.g*(f*.35+bic*.9)*(1.-s0);
 if(swOn>0.){float re=smoothstep(.22,.5,c.r-max(c.g,c.b)*.95)*step(330.,q0.x)*step(q0.y,960.)*step(q0.y,1.e4);c+=re*vec3(1.1,.3,.38)*pow(n2(q0*.03+vec2(0,t*5.)),2.)*2.2*swOn;
  vec2 r=(q0-sw.xy)/sw.zw;float an2=atan(r.y,r.x),l=length(r);c+=si*vec3(.12,.75,.72)*pow(max(sin(an2*3.+log(l+.05)*7.+t*4.),0.),6.)*.55*(1.2-l);c+=vec3(.5,1.,.95)*smoothstep(.3,0.,l)*swOn*(.35+.15*sin(t*5.));}
 vec3 Lg=C0*f/(1.+pow(length((q0-L0.xy)*vec2(1.,1.15))/L0.z,2.)*3.)+C1*(.8+.2*f+bic*.7)/(1.+pow(length(q0-L1.xy)/L1.z,2.)*3.);
 c*=amb+Lg;c*=1.-padam*.94;
 if(retak>0.){float y=q0.y/620.;float x=420.+(fb(vec2(y*9.,2.))-.5)*230.+(fb(vec2(y*34.,t*1.5))-.5)*46.;float w=retak*(46.*(1.-y)+4.)*(.8+.4*n2(vec2(y*20.,t*9.)));float e=1.-abs(q0.x-x)/w;float br=smoothstep(1.02,.9,y);
  c=mix(c,vec3(.9,.16,.12),smoothstep(-1.6,0.,e)*br*.5*retak);c=mix(c,mix(vec3(1.,.55,.2),vec3(1.,.97,.85),smoothstep(.2,.7,e)),smoothstep(0.,.12,e)*br);c+=vec3(1.,.25,.12)*retak*.3*exp(-abs(q0.x-x)/170.)*br;}
 // kabut bergulung di belakang tokoh
 float kb=fb(q0*vec2(.0042,.011)+vec2(t*.05,t*.01))*fb(q0*vec2(.009,.02)-vec2(t*.07,0.));float pt=smoothstep(690.,810.,q0.y)*smoothstep(1010.,860.,q0.y);
 if(s0>.5)c=mix(c,vec3(.42,.54,.58)*(.75+Lg*.35),clamp(kb*2.1-.28,0.,.8)*pt*fog);
 if(s0>.5){
  if(lubang>0.){vec2 r=(q0-vec2(325,1205))/vec2(215.*lubang,40.*lubang);float l=length(r)+(.12*fb(r*4.+t)-.06);c=mix(c,vec3(.42,.2,.07)*(.5+n2(r*12.+t*2.)),smoothstep(1.12,1.,l));c=mix(c,vec3(.008,.01,.015),smoothstep(1.,.92,l));}
  // ---- tubuh ----
  vec2 k=vec2(318,1190);vec2 z=k+(q0-k-tub.xy)/tub.z;if(tub.w<0.)z.x=2.*k.x-z.x;
  {float hs=exp(-max(1212.-q0.y,0.)/170.)*liar.y;z.x=(z.x-325.)*(1.+hs*1.5)+325.+sin(q0.y*.045-t*11.)*hs*22.;}
  z=vec2(318,960)+R(liar.x)*(z-vec2(318,960));{float kk=smoothstep(1015.,1200.,z.y),kr=smoothstep(335.,360.,z.x);float a=mix(liar.z,liar.w,kr);z.x-=a*kk*kk*85.;z.y+=abs(a)*kk*26.;}
  float up=smoothstep(1010.,830.,z.y);vec2 hip=vec2(290,1000);
  vec2 b=z;b=mix(b,hip+R(pose.x)*(b-hip),smoothstep(1015.,900.,z.y));float na=sin(t*1.45);b.y+=(na*2.6+1.)*up;b.x+=(b.x-300.)*-.012*na*smoothstep(0.,1.,up)*smoothstep(760.,860.,z.y);
  vec2 sy=b;float kt=smoothstep(196.,140.,b.x)*smoothstep(840.,880.,b.y)*step(b.y,935.);float lr=1.+liar.y*1.6+abs(liar.x)*3.;sy+=kt*vec2(sin(t*3.1*lr+b.x*.05)*5.,sin(t*3.7*lr+b.x*.07)*13.*(.6+an)*min(lr,2.));
  float kd=smoothstep(325.,336.,b.x)*smoothstep(372.,360.,b.x)*smoothstep(830.,925.,b.y)*step(b.y,945.);sy.x+=kd*sin(t*2.1+b.y*.03)*4.*(.6+an);
  float hh=texture(RL,clamp((sy-vec2(110,590))/vec2(410,650),0.,1.),2.6).b;sy.x+=(hh-.5)*pose.w*26.;sy.y+=(hh-.5)*pose.x*30.;
  vec4 B=lay(TB,sy,vec4(110,740,520,1240));
  vec2 nk=vec2(318,772);vec2 e=nk+R(pose.y)*(b-nk);float tg=clamp((772.-e.y)/170.,0.,1.2);e.x-=pose.w*tg*20.;e.x=nk.x+(e.x-nk.x)*(1.+pose.w*(e.x-nk.x)*.0022);e.y+=abs(pose.w)*3.;
  vec4 K=abs(b.x-318.)<130.?lay(TK,e,vec4(250,590,390,790)):vec4(0);float kc=smoothstep(34.,18.,abs(e.x-314.))*smoothstep(662.,682.,e.y)*smoothstep(766.,748.,e.y);
  if(K.a>0.){float af;vec2 fe=e;vec3 fl=nyala(fe,vec2(312,758),vec2(24.+bic*5.,78.+bic*26.),1.7,af);K.rgb=mix(K.rgb,K.rgb*vec3(.9,.62,.4)+api*.22,kc*.75);K.rgb=mix(K.rgb,fl,af*kc);K.rgb+=api*kc*(.12+bic*.35);}
  vec2 sk=vec2(404,922);vec2 r=sk+R(pose.z)*(b-sk);vec4 A=lay(TL,r,vec4(396,870,516,956));
  vec4 X=over(A,over(B,K));
  float N=fb(z*.022)*.7+h(floor(z/5.))*.3;float hl=smoothstep(ch.x*1.25-.12,ch.x*1.25,N+.001);float bara=smoothstep(ch.x*1.25+.13,ch.x*1.25,N)*step(.001,ch.x);X.a*=mix(1.,hl,step(.001,ch.x))*ch.y;if(q0.y>ch.z)X.a=0.;
  vec3 xc=X.rgb;float isK=K.a*(1.-B.a)*(1.-A.a);vec3 ap=(C0*f)/(1.+pow(length(q0-L0.xy)/(L0.z*.95),2.)*2.6);xc*=mix(vec3(amb)+ap*1.15,vec3(1.1),isK*.8);
  float ka=lay(TB,sy+vec2(7,5),vec4(110,740,520,1240)).a;xc+=(1.-ka)*B.a*api*(.22+.35*f*ap.r)*(1.-isK);float ats=lay(TB,sy+vec2(-3,-7),vec4(110,740,520,1240)).a;xc+=(1.-ats)*B.a*vec3(.16,.27,.33)*.8*(1.-isK);
  {vec3 n=lay(RL,sy,vec4(110,590,520,1240)).rgb*2.-1.;n=vec3(-n.r,-n.g,0);n.z=sqrt(max(1.-dot(n.xy,n.xy),.05));vec3 l=cahaya(n,q0,95.,f);xc=mix(xc,xc*(.66+l*1.0)+l*.05,B.a*(1.-isK));}
  xc+=B.a*api*smoothstep(150.,20.,length(b-vec2(316,800)))*(.05+bic*.2);
  xc=mix(xc,tint*(.35+dot(xc,vec3(.4))*1.3),ta);xc+=bara*vec3(1.6,.6,.15);c=mix(c,xc,X.a);
  if(j0.w>0.&&j0.y<1215.){float sh=j0.w*.5*exp(-pow(length((q0-j0.xy)/vec2(210.,26.)/j0.z),2.));c*=1.-sh;vec4 Y=diri(q0,f);c=mix(c,Y.rgb,Y.a);}
  // ---- api unggun ----
  float gd=smoothstep(1198.,1165.,q0.y);for(int i=0;i<6;i++){float fi=float(i);float al;vec2 bs=i<2?vec2(575.+(fi*2.-1.)*13.,1172.):vec2(575.+(i==2?-44.:i==3?43.:i==4?-20.:23.),1182.-fi*.5);
   vec2 rr=i<2?vec2(70.,250.-fi*50.):vec2(i<4?40.:44.,(i<4?118.:92.));rr.y*=.78+.44*n2(vec2(t*2.3,fi*7.));bs.x+=(n2(vec2(t*1.4,fi*3.))-.5)*16.;
   vec2 qq=q0+vec2(fi*61.,0.);vec3 fl=nyala(qq,bs+vec2(fi*61.,0.),rr,1.5+fi*.12,al);c=mix(c,fl,al*gd);}
  c+=C0*.2*f*exp(-length((q0-vec2(575,1120))*vec2(1.,.8))/150.);
  if(j0.w>0.&&j0.y>=1215.){float sh=j0.w*.6*exp(-pow(length((q0-j0.xy-vec2((j0.x-575.)*.12,8.))/vec2(230.,30.)/j0.z),2.));c*=1.-sh;if(j3.w>0.){float al;vec2 qq=q0;qq.x-=(j3.y-q0.y)*.16*smoothstep(0.,300.,j3.y-q0.y);vec3 fl=nyala(qq,j3.xy,j3.zw,2.3,al);c=mix(c,fl*1.1,al);}
   vec4 Y=diri(q0,f);c=mix(c,Y.rgb,Y.a);if(j3.w>0.){float al;vec3 fl=nyala(q0+vec2(40.,0.),j3.xy+vec2(40.,10.),j3.zw*vec2(.42,.55),2.9,al);c=mix(c,fl*1.2,al*.92);}}
  if(j5.w>0.){vec4 Y=bukuan(q0,f);c=mix(c,Y.rgb,Y.a);}
  float k2=smoothstep(1110.,1260.,q0.y)*smoothstep(1500.,1330.,q0.y);c=mix(c,vec3(.33,.42,.45)*(.6+Lg*.3),clamp(kb*1.7-.32,0.,.5)*k2*fog);
  if(mx>0.){vec4 Y=texture(MX,q0/S);c=mix(c,Y.rgb,Y.a*mx);}
 }else{c=mix(c,vec3(.36,.5,.52),clamp(kb*1.9-.3,0.,.65)*fog*smoothstep(550.,1000.,q0.y));}
 c*=smoothstep(-130.,20.,q0.y);o=vec4(c,1);}`;
const FP=COM+`
uniform sampler2D A,B;uniform float mix_,gel,kilat,des;uniform vec3 wa;uniform vec2 gc;
vec3 amb_(sampler2D X,vec2 u){vec3 c=texture(X,u).rgb;vec2 px=1./vec2(textureSize(X,0));vec3 s=(texture(X,u+vec2(px.x,0)).rgb+texture(X,u-vec2(px.x,0)).rgb+texture(X,u+vec2(0,px.y)).rgb+texture(X,u-vec2(0,px.y)).rgb)*.25;c+=(c-s)*.55;
 vec3 b=vec3(0);float lv=log2(float(textureSize(X,0).x)/360.);for(float i=2.;i<6.;i+=1.)b+=max(textureLod(X,u,i+lv).rgb-.42,0.)*(.34-i*.03);return max(c,0.)+b;}
void main(){vec3 c=amb_(A,v);if(mix_>0.){vec2 q=v*vec2(1,1.777);float N=fb(q*5.5)*.8+n2(q*26.)*.2;N=mix(N,distance(q,gc)*.9,.35);float k=mix_*1.3-.15;float e=N-k;vec3 d=amb_(B,v);c=e<0.?d:c;c+=vec3(1.7,.62,.14)*smoothstep(.055,0.,abs(e-.012));c=mix(c,vec3(.02),smoothstep(.12,.03,e)*step(.0,e)*.7);}
 c*=mix(vec3(1),wa,des);float vg=length((v-.5)*vec2(1.05,.92));c*=1.-smoothstep(.36,.86,vg)*.62;c*=1.-gel;c+=kilat;
 c=c/(1.+max(max(c.r,c.g),c.b)*.12)*1.1;c=pow(max(c,0.),vec3(1.04))*mix(vec3(.94,1.01,1.05),vec3(1.04,1.,.95),smoothstep(.1,.7,c.r));
 ivec2 f=ivec2(gl_FragCoord.xy)&3;float by=float((f.x^f.y)*4+f.y*2+f.x)/40.-.2;c=floor(c*90.+by+.5)/90.;o=vec4(c,1);}`;
const sh=(ty,s)=>{const x=g.createShader(ty);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(x));return x};
const prog=f=>{const p=g.createProgram();g.attachShader(p,sh(g.VERTEX_SHADER,V));g.attachShader(p,sh(g.FRAGMENT_SHADER,f));g.bindAttribLocation(p,0,'a');g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));const u={};for(let i=0;i<g.getProgramParameter(p,g.ACTIVE_UNIFORMS);i++){const n=g.getActiveUniform(p,i).name;u[n]=g.getUniformLocation(p,n)}return{p,u}};
const P1=prog(FS),P2=prog(FP);let P3=null;try{if(window.MAKHLUK)P3=prog(window.MAKHLUK)}catch(e){console.error(e)}const bf=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,bf);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
const tex=()=>{const x=g.createTexture();g.bindTexture(g.TEXTURE_2D,x);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.MIRRORED_REPEAT);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.MIRRORED_REPEAT);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);return x};
let sisa=0;const muat=n=>{sisa++;const x=tex(),i=new Image;g.texImage2D(g.TEXTURE_2D,0,g.RGBA,1,1,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(4));i.onload=()=>{g.bindTexture(g.TEXTURE_2D,x);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,i);g.generateMipmap(g.TEXTURE_2D);sisa--};i.onerror=()=>console.error('gagal memuat '+n);i.src=(window.IMG||{})[n]||'img/'+n;return x};
const TX={};for(const n of['s0','ssst','toleh','lorong','portal','buku','berkas','dinding','lemari','bisik','jauh','cermin','pintu','koran','hotel','jendela','pantai','gelap'])TX[n]=[muat(n+'.jpg'),muat(n+'_m.png')];const BD=muat('badan.png'),KP=muat('kepala.png'),LG=muat('lengan.png'),RL=muat('relief.png'),DB=muat('d_badan.png'),DL=muat('d_lengan.png'),DK=muat('d_kaki.png'),DR=muat('d_relief.png'),BB=muat('b_badan.png'),BR=muat('b_relief.png');
const fbo=(W_=W,H_=H)=>{const x=tex();g.texImage2D(g.TEXTURE_2D,0,g.RGBA8,W_,H_,0,g.RGBA,g.UNSIGNED_BYTE,null);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);const f=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,f);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,x,0);return{x,f}};
const MW=Math.min(W,420),MH=Math.round(MW*H/W),F=[fbo(),fbo(),P3?fbo(MW,MH):{x:tex()}],MT=tex();for(const x of[F[2].x,MT]){g.bindTexture(g.TEXTURE_2D,x);for(const q of[g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,q,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR)}g.bindTexture(g.TEXTURE_2D,MT);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,1,1,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(4));let MG=null;
function pasang(b){if(b===MG)return;MG=b;g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,MT);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,b)}
function makhluk(m,k){const u=P3.u,s=(a,...z)=>u[a]&&g['uniform'+z.length+'f'](u[a],...z);g.bindFramebuffer(g.FRAMEBUFFER,F[2].f);g.viewport(0,0,MW,MH);g.useProgram(P3.p);const[x,y,z]=m.kotak,L=(X,Y,Z)=>[(X-x)/z,(y-Y)/z,Z];s('t',m.t);s('tipe',m.tipe);s('rahang',m.rahang);s('raih',m.raih);s('bakar',m.bakar);s('hidup',m.hidup);s('kotak',x,y,z,0);s('putar',...m.putar);s('Lapi',...L(575,1130,1.5));s('Capi',...m.capi);s('Llam',...L(m.lam[0],m.lam[1],1.3));s('Clam',...m.clam);g.drawArrays(g.TRIANGLES,0,3)}
const DEF={s0:{L0:[575,1130,430],C0:[1.0,.56,.26],L1:[314,715,150],C1:[.5,.3,.12],amb:.74,fog:1,awan:1},ssst:{L0:[393,470,520],C0:[.6,.38,.18],L1:[393,470,260],C1:[.35,.2,.08],amb:.66,fog:.35},toleh:{L0:[400,474,330],C0:[.8,.5,.22],L1:[400,474,90],C1:[.4,.25,.1],amb:.78,fog:.9},lorong:{L0:[273,570,380],C0:[.85,.5,.2],L1:[273,570,60],C1:[.3,.2,.1],amb:.72,fog:1},portal:{L0:[560,560,420],C0:[.35,.55,.6],L1:[301,440,130],C1:[.4,.25,.1],amb:.7,fog:.8,sw:[582,590,118,235]}};
// [pusat x,y, jangkauan x,y, engsel x,y, sudut, napas]
const SENDI={ssst:[[393,330,300,400,393,640,.05],[430,760,190,250,420,1010,.045],[393,1000,390,420,393,1250,.012,.018]],buku:[[400,370,160,230,430,560,.085],[210,900,260,170,460,930,.05],[430,760,300,300,430,1000,.012,.022]],berkas:[[395,215,160,230,395,425,.085],[400,880,320,190,400,640,.045],[395,640,330,330,395,900,.012,.022]],
dinding:[[382,480,150,210,425,620,.1],[190,650,140,190,330,820,.075],[450,850,280,300,470,1150,.018,.02]],lemari:[[475,330,140,180,495,450,.1],[290,500,140,140,440,540,.09],[560,680,220,330,560,1050,.018,.018]],bisik:[[344,175,140,190,350,300,.085],[335,350,110,160,220,420,.05],[390,600,260,420,390,1000,.014,.018]],
jauh:[[393,590,60,75,393,640,.09],[393,770,130,290,393,985,.035,.02]],cermin:[[400,450,70,80,400,520,.13],[400,640,130,290,400,930,.04,.02]],koran:[[581,480,150,250,581,290,.06]],pantai:[[440,615,80,90,440,690,.13],[440,860,170,390,440,1210,.032,.018]],
toleh:[[400,450,120,150,412,550,.11],[420,780,200,380,420,1190,.022,.016]],portal:[[301,400,120,170,312,515,.1],[400,700,140,200,300,560,.05],[270,820,270,440,280,1200,.018,.016]],lorong:[[273,560,80,130,250,470,.12]],gelap:[[602,560,70,110,602,480,.13]]};
const AM=[.55,.36,.16],HJ=[.12,.62,.36];for(const[n,x,y,r,c,amb,fog]of[['buku',405,460,430,AM,.86,.45],['berkas',395,300,430,AM,.9,.4],['dinding',382,523,380,AM,.86,.4],['lemari',472,363,380,AM,.86,.35],['bisik',344,209,380,AM,.86,.45],['jauh',393,577,260,AM,.84,.8],['cermin',240,980,340,AM,.84,.6],['pintu',406,1094,340,HJ,.8,1.],['koran',581,496,420,AM,.86,.35],['hotel',500,463,300,[.3,.22,.1],.88,.8],['jendela',419,453,170,HJ,.9,.7],['pantai',60,600,430,[.4,.26,.12],.88,.7],['gelap',602,570,360,AM,.9,1.]])DEF[n]={L0:[x,y,r],C0:c,L1:[x,y,r*.28],C1:c.map(v=>v*.5),amb,fog};
const bind=(i,x)=>{g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,x)};
function adegan(n,k,ke){const d=DEF[n],u=P1.u,s=(a,...z)=>u[a]&&g['uniform'+z.length+'f'](u[a],...z);g.bindFramebuffer(g.FRAMEBUFFER,F[ke].f);g.viewport(0,0,W,H);g.useProgram(P1.p);
 [TX[n][0],TX[n][1],BD,KP,LG,RL,DB,DL,DK,DR,MT,BB,BR].forEach((x,i)=>bind(i,x));['T','M','TB','TK','TL','RL','DB','DL','DK','DR','MX','BB','BR'].forEach((a,i)=>g.uniform1i(u[a],i));
 s('t',k.t);s('cam',...k.cam);s('par',...k.par);s('bic',k.bic);s('s0',n=='s0'?1:0);s('hantu',k.hantu||0);s('fog',d.fog*(k.fog??1));s('amb',d.amb);s('swOn',d.sw?1:0);s('awan',d.awan||0);s('padam',k.padam||0);s('sw',...(d.sw||[0,0,1,1]));
 const cf=n=='s0'?k.api.map((v,i)=>v*[1,.95,.9][i]*.98):d.C0;s('L0',...d.L0);s('C0',...cf);s('L1',...d.L1);s('C1',...d.C1);s('tub',...k.tub);s('pose',...k.pose);s('ch',...k.ch);s('tint',...k.tint);s('ta',k.ta);s('api',...k.api);s('j0',...(k.j0||[0,0,1,0]));s('j5',...(k.j5||[0,0,1,0]));s('mx',ke==0&&k.mk?k.mk.a:0);s('sinar',k.sinar||0);s('j3',...(k.j3||[0,0,1,0]));s('j4',...(k.j4||[0,0,0,0]));s('kA',...(k.kA||[0,0,0,0]));s('kB',...(k.kB||[0,0,0,0]));s('j1',...(k.j1||[0,0,0,0]));s('j2',...(k.j2||[0,0,1,0]));s('retak',k.retak||0);s('liar',...(k.liar||[0,0,0,0]));{const A=SENDI[n]||[],a=new Float32Array(12),b=new Float32Array(12),T=k.t,B=k.bic;A.forEach((j,i)=>{const w=i*2.1+n.length;a.set(j.slice(0,4),i*4);b.set([j[4],j[5],j[6]*(Math.sin(T*(1.1+i*.37)+w)*.6+Math.sin(T*2.3+w*2)*.25+B*Math.sin(T*6.1+w)*.9),(j[7]||0)*Math.sin(T*1.5+w)],i*4)});g.uniform4fv(u['J[0]'],a);g.uniform4fv(u['Jp[0]'],b)}s('lubang',k.lubang||0);
 g.drawArrays(g.TRIANGLES,0,3);g.bindTexture(g.TEXTURE_2D,F[ke].x);g.generateMipmap(g.TEXTURE_2D)}
return{W,H,MW,MH,ekspor(m){makhluk(m);const a=new Uint8Array(MW*MH*4);g.readPixels(0,0,MW,MH,g.RGBA,g.UNSIGNED_BYTE,a);return a},siap:()=>sisa==0,gambar(A,B,k){if(k.mk)pasang(k.mk.img);adegan(A,k,0);if(B&&k.mix>0)adegan(B,{...k,cam:k.camB||k.cam},1);g.bindFramebuffer(g.FRAMEBUFFER,null);g.viewport(0,0,W,H);g.useProgram(P2.p);bind(0,F[0].x);bind(1,F[1].x);const u=P2.u;g.uniform1i(u.A,0);g.uniform1i(u.B,1);g.uniform1f(u.t,k.t);g.uniform1f(u.mix_,B?k.mix:0);g.uniform1f(u.gel,k.gelap||0);g.uniform1f(u.kilat,k.kilat||0);g.uniform1f(u.des,k.wa?1:0);g.uniform3f(u.wa,...(k.wa||[1,1,1]));g.uniform2f(u.gc,...(k.pusat||[.5,.9]));g.drawArrays(g.TRIANGLES,0,3)}}};
