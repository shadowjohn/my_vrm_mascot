import * as T from 'three'
// Head-surface shading in the shot's own view coordinates.
// Map samples are linear; the output canvas is authored directly in display gray.
const vertex=`
 #ifdef FEATHER
 attribute float skinWeightQ;
 #endif
 varying vec3 vN;
 varying vec2 vAtlas;
 varying vec3 vLocal;
 #ifdef FEATHER
 varying float feather;
 #endif
 #include <common>
 #include <skinning_pars_vertex>
 void main(){
   #include <beginnormal_vertex>
   #include <skinbase_vertex>
   #include <skinnormal_vertex>
   #include <begin_vertex>
   #include <skinning_vertex>
   vec4 mv=modelViewMatrix*vec4(transformed,1.);
   vN=normalize(normalMatrix*objectNormal);
   vAtlas=uv;
   vLocal=position;
   #ifdef FEATHER
   feather=skinWeightQ;
   #endif
   gl_Position=projectionMatrix*mv;
 }`
const frag=`
 varying vec3 vN;
 varying vec2 vAtlas;
 varying vec3 vLocal;
 #ifdef FEATHER
 varying float feather;
 #endif
 uniform sampler2D paint;
 uniform vec3 tint;
 uniform float textured;
 uniform vec3 fid;
 uniform vec2 dir;
 uniform vec3 key;
 uniform vec3 tone;
 uniform float zone;
 uniform float role;
 uniform float closeup;
 uniform vec2 canvas;
 float fill(float d){float w=max(.0016,fwidth(d)*.65);return 1.-smoothstep(-w,w,d);}
 float lum(vec3 v){return dot(v,vec3(.26,.64,.10));}
 float smoothBand(float x,float hardness){
   float t=0.5+0.5*x;
   return mix(t,(smoothstep(.27,.31,t)*.25+smoothstep(.53,.565,t)*.52+smoothstep(.77,.81,t)*.23),hardness);
 }
 float bump(vec2 p,vec2 r){vec2 d=p/r;return exp(-dot(d,d));}
 float line(float d,float a){return 1.-smoothstep(a*.67,a*1.28,abs(d));}
 void main(){
   vec2 pixel=vec2(gl_FragCoord.x/canvas.x,1.-gl_FragCoord.y/canvas.y)*vec2(720.,388.);

   vec2 face=vec2(vLocal.x,fid.y-vLocal.y)/fid.x;
   vec2 q=vec2(abs(face.x)-.50,face.y);
   bool skin=zone==1.;
   vec3 raw=tint;
   if(textured>.5)raw*=texture2D(paint,vAtlas).rgb;
   vec3 rgb=pow(max(raw,vec3(0.)),vec3(1./2.2));
   float albedo=lum(rgb);
   vec3 n=normalize(vN);
   float side=sign(key.x);
   float lit=dot(n,normalize(key));
   float mask = 0.;
   if(skin){
     // graphic wedge at the forehead and a sharp drop under each brow
     float split = face.x*side+.08+sin(face.y*6.)*.079;
     if(role==1.)split=.12-abs(face.x);
     if(role==4.)split=abs(face.x)-.315-.14*sin(face.y*8.);
     if(role==3.)split=face.x+.088+.03*sin(face.y*15.);
     if(role==2.)split=face.x*side+.18+.12*sin(face.y*11.);
     float broken = smoothstep(-.084,.073,split)*2.-1.;
     lit=lit*.65+broken*.21-.03;
     if(role==1.)lit=.77*n.z-abs(n.x)*.35-.33-.54*bump(face-vec2(0.,.13),vec2(.24,.39));
     if(role==3.)lit-=.15;
     if(role==0.)lit+=.07;
     float brow=bump(vec2(q.x,q.y+.044+q.x*.20),vec2(.41,.17));
     lit-=.57*brow;
     float castShadow=bump(vec2(q.x,q.y-.112+q.x*.26),vec2(.35,.145));
     lit-=.29*castShadow;
     lit+=.17*bump(face-vec2(0,.32),vec2(.16,.27));
     lit-=.33*bump(face-vec2(0,.43),vec2(.17,.066));
     lit-=.12*smoothstep(.48,1.,face.y);
     if(role==4.){
       lit-=.86*(1.-smoothstep(-.16,.38,face.y));
       lit-=.56*bump(face-vec2(.07,.34),vec2(.36,.67));
       lit+=.23*smoothstep(.32,.68,-face.x);lit-=.20*smoothstep(.22,.55,face.x);
     }
   }
   float stepL=smoothBand(lit,skin?.465:.61);
   float ramp=clamp(.415+.6*stepL,0.,1.025);
   float base=clamp((albedo-.08)*1.20,0.,1.);
   float gray=(base*ramp)*tone.x+tone.y;
   if(skin){
     gray=(pow(base,.89)*ramp)*tone.x+tone.y;

     float old=gray;
     float sgn=sign(face.x);
     float u=q.x, v=q.y;
     float ax=abs(face.x);
     bool dm=role==1.,wei=role==4.,hei=role==0.,zh=role==2.,shan=role==3.;
     float ink=.062;
     float lidSlope=wei?-.32:hei?.29:zh?-.14:shan?-.14:0.;
     float ew=wei?.321:dm?.254:.275;
     float a=u/ew;
     float wing=sqrt(max(0.,1.-a*a));
     float level=lidSlope*u;
     float top=level-(dm?.237:wei?.083:hei?.064:zh?.082:.089)*wing;
     float bot=level+(dm?.22:wei?.111:hei?.099:zh?.132:.095)*wing;
     float dist=max(max(top-v,v-bot),abs(u)-ew);
     float rec=(hei?.081:wei?.097:zh?.107:.092);
     float off=zh?.021:wei?.015:hei?.017:.003;
     dist=(length(vec2(a,(v-level-off)/rec))-1.)*rec;
     if(dm)dist=(length(q*vec2(.93,1.))-.209);
     gray*=1.-.30*bump(vec2(u,v-top+.041),vec2(.255,.076));
     gray*=1.-.28*bump(vec2(u,v-bot-.016),vec2(.235,.065));
     // Concentric irises with a sharp catch light. Damin looks a little cross-eyed.
     vec2 delta=vec2((face.x-.5*sgn)-(dm?-.05*sgn:dir.x*6.),v-(dm?-.003:dir.y*6.));
     float size=dm?.047:wei?.103:hei?.118:zh?.119:.112;
     vec2 st=delta/size;
     float radius=length(st*vec2(1.,dm?1.:.845));
     float iris=.112+.48*smoothstep(-.04,1.1,st.y);
     iris+=.08*cos(atan(st.y,st.x)*21.)*smoothstep(.18,.84,st.y);
     iris=mix(iris,.046,fill(radius-.53));
     iris=mix(iris,.043,smoothstep(.76,.98,radius));
     iris+=.91*fill(length(st+vec2(.29,.063))-.151);
     iris+=.59*fill(length(st-vec2(.37,.32))-.074);
     float white=.989-.112*pow(clamp(1.+dist*5.,0.,1.),2.)-.16*(1.-smoothstep(-.03,.068,v-top));
     float eye=mix(white,iris,fill(radius-1.));
     gray=mix(gray,.13,fill(dist-(dm?.011:.007)));
     gray=mix(gray,eye,fill(dist));
     // Lid, crease, and tapered brows.
     if(!dm){
       float tail=wei?.108:shan?.068:.03;
       float arc=clamp(a,-.999,.90);
       float lidY=lidSlope*u+off-rec*sqrt(1.-arc*arc);
       float thick=(wei?.032:.019)*(.57+.52*smoothstep(-.97,.5,arc));
       float wingT=smoothstep(.89,1.+tail/ew,a);
       if(wei)lidY-=.029*wingT;
       else lidY+=.022*wingT;
       float lash=abs(v-lidY)-thick*(1.-wingT)*smoothstep(-.989,-.77,a);
       gray=mix(gray,.047,fill(lash)*(1.-wingT)*smoothstep(-1.,-.96,a));
       if(wei){
        float extra=abs(v-lidY+.052*(u-.18)/.139)-.012*(1.-smoothstep(.225,.345,u));
        gray=mix(gray,.068,fill(extra)*smoothstep(.19,.26,u)*(1.-smoothstep(.3,.345,u)));
       }
       float crease=(v-lidY+.074);
       gray*=1.-.33*line(crease,.007)*bump(q-vec2(.033,-.14),vec2(.22,.098))*(1.-smoothstep(.71,1.,abs(a)));
       float lower=v-.155-.8*lidSlope*u+.35*u*u;
       gray*=1.-.35*line(lower,.008)*bump(q-vec2(.008,.153),vec2(.195,.102))*(1.-smoothstep(.8,1.28,abs(a)));
     }else{
       float crease=v-.267+.81*u*u;
       gray*=1.-.44*line(crease,.008)*bump(q-vec2(.012,.258),vec2(.165,.081));
       gray*=1.-.28*line(crease-.029,.005)*bump(q-vec2(.04,.28),vec2(.131,.068));
     }
     float by=(dm?-.476:wei?-.235:hei?-.251:zh?-.225:-.216)+(hei?.27:dm?-.035:wei?-.38:-.41)*u+(dm?1.14:wei?.68:.43)*u*u;
     float width=dm?.044:wei?.025:shan?.029:.043;
     float ends=clamp((u+.235)/.56,0.,1.);
     float thick=width*(1.-.74*ends*ends);
     float brow=length(vec2(max(0.,max(-u-.222,u-.312)),v-by))-thick*(1.-smoothstep(.24,.321,u)*.995);
     gray*=1.-.28*bump(vec2(u,v-by-.066),vec2(.26,.088));
     gray=mix(gray,.049+.055*smoothstep(-.062,.032,v-by),fill(brow)*(1.-smoothstep(.29,.315,u)));
     float nose=dm?.279:wei?.258:.248;
     gray+=.12*bump(face-vec2(-.017,nose-.018),vec2(.042,.032));
     gray*=1.-.26*bump(face-vec2(.012,nose+.026),vec2(.058,.018));
     if(dm){
       float t=ax/.672;
       float curve=.608-.183*t*t;
       float h=.106*pow(max(0.,1.-pow(t,2.72)),.62);
       float l=v-curve;
       float smile=max(abs(l)-h,ax-.672);
       float corner=bump(vec2(ax-.667,v-.425),vec2(.032,.019));
       gray*=1.-.61*bump(vec2(max(ax-.56,0.),l),vec2(.092,.134));
       gray*=1.-.33*bump(vec2(ax,v-curve-.14),vec2(.35,.035));
       gray=mix(gray,.047,fill(smile-.011));
       float piece=abs(fract(ax*4.56*(1.+.37*t*t))-.5)*2.;
       float seam=abs(l+.002*pow(piece,4.))-.0041;
       float tooth=mix(.94,.815,smoothstep(-.002,.002,l))-.055*t*t;
       tooth-=.22*smoothstep(.883,.992,piece)*smoothstep(.008,.053,abs(l));
       tooth-=.18*smoothstep(.65,1.,piece)*smoothstep(.063,.109,abs(l));
       tooth+=.061*bump(vec2(ax,l+.053),vec2(.36,.048));
       float gap=smile+.028*pow(piece,13.)+.014*smoothstep(.66,.91,t);
       tooth=mix(tooth,.11,fill(seam-.012*pow(piece,8.)));
       gray=mix(gray,tooth,fill(gap)*(1.-smoothstep(.767,.94,t)));
       gray*=1.-.48*corner;
       gray*=1.-.33*smoothstep(.29,.37,v)*line(ax-.7+.68*(v-.478)*(v-.478),.0085)*bump(vec2(ax-.7,v-.454),vec2(.12,.188));
     }else{
       float reach=wei?.378:hei?.339:zh?.298:.33;
       float t=clamp(face.x/reach,-1.,1.);
       float curve=(wei?.593:hei?.592:zh?.582:.557)+(wei?-.105:hei?.063:zh?.091:-.074)*t*t+(wei?-.039:hei?.015:shan?-.049:0.)*t;
       float m=v-curve;
       float d=length(vec2(m,max(0.,ax-reach)))-.0094;
       gray*=1.-.38*bump(vec2(m,max(0.,ax-reach+.017)),vec2(.023,.032));
       gray*=1.-.25*bump(vec2(m-.071,ax),vec2(.031,.164));
       gray=mix(gray,.043,fill(d));
       gray*=1.-.38*bump(vec2(m,ax-reach),vec2(.024,.023));
       if(wei)gray+=.13*bump(vec2(m-.037,ax),vec2(.013,.091));
       if(zh){
         float h=abs(fract((u-.048+.55*(v-.241))/.076+.5)-.5)*.076;
         gray*=1.-.26*fill(h-.007)*(1.-smoothstep(.029,.053,abs(v-.238)))*fill(abs(u-.048+.55*(v-.241))-.104);
       }
       if(hei){
         gray*=1.-.24*bump(vec2(u,v-.174),vec2(.18,.069));
       }
     }
     float front=smoothstep(.48,.63,vLocal.z/fid.z);
     gray=mix(old,gray,front);
   }else {
     gray=pow(max(.001,albedo),1.32)*(.33+.67*stepL)*.79+tone.y*.76;
   }
   #ifdef FEATHER
   if(feather>.0001&&feather<.9999&&face.y<1.03){
     float aHair=role==3.?.442:.153;
     float hair=aHair*(.78+.31*stepL);
     float nearSkin=role==4.?.493+.124*stepL:.429+.317*stepL;
     float skinVal=skin?mix(nearSkin,gray,smoothstep(.5,.91,feather)):nearSkin;
     float hairVal=skin?hair:mix(gray,hair,smoothstep(.02,.5,feather));
     gray=mix(hairVal,skinVal,smoothstep(.338,.793,feather));
   }
   #endif
   if(role==3.&&zone>1.5)gray=.18+gray*1.17+.063*stepL;
   float rim=pow(1.-clamp(n.z,0.,1.),3.1);
   gray+=rim*(.055+.29*max(0.,side*n.x+n.y*.48));
   gray*=mix(.79,1.,smoothstep(.08,.29,abs(n.z)));
   #ifdef FEATHER
   // The lower face and collar share a narrow contact shadow.
   float neck=smoothstep(.92,1.06,face.y)*(1.-smoothstep(.42,.68,vLocal.z/fid.z));
   float seam=1.-smoothstep(.16,.48,abs(feather-.5));
   gray=mix(gray,.27+.065*clamp(n.z,0.,1.),seam*neck);
   gray*=1.-.2*neck*smoothstep(.52,.87,feather);
   #endif
   // Taper the low half of the shot into charcoal
   float fade=smoothstep(.54,1.24,pixel.y/388.);
   gray*=1.-.115*fade;
   if(role==4.&&skin)gray*=1.-.36*smoothstep(1.1,1.65,face.y);
   // Retain a slight edge to the high-contrast ink without hard polygons on the chin.
   gray=mix(gray,gray*gray*(3.-2.*gray),.08);
   gl_FragColor=vec4(vec3(clamp(gray,.024,.977)),1.);
 }`

const val=value=>({value})

export const eyes=[[.132,.832,.170],[.175,1.12,.210],[.132,.842,.157],[.141,1.099,.156],[.129,1.043,.171]]
export function material(m,role,wh){
 const skin=m.name==='Apricot'?1:m.name==='Hair • Silver'?2:0
 const uniforms={paint:val(m.map||null),tint:val(m.color||new T.Color(1,1,1)),textured:val(m.map?1:0),fid:val(new T.Vector3(...eyes[role])),dir:val(new T.Vector2()),zone:val(skin),role:val(role),key:val(new T.Vector3()),tone:val(new T.Vector3()),canvas:val(new T.Vector2(...wh)),closeup:val(0)}
 const mat=new T.ShaderMaterial({defines:(skin===1||m.name.startsWith("Hair •")||m.name.startsWith("Tailoring •"))?{FEATHER:1}:{},uniforms,vertexShader:vertex,fragmentShader:frag,side:T.DoubleSide})
 mat.name=m.name
 return mat
}
