// The Earth, drawn on the graphics card. Both pages use it.
// Maps: NASA Blue Marble and Black Marble, heights from ETOPO.
const Earth = (() => {
const TILT = .36, cosT = Math.cos(TILT), sinT = Math.sin(TILT)
const VERT = "attribute vec2 a;void main(){gl_Position=vec4(a,0,1);}"
const FRAG = `precision highp float;
uniform vec2 ctr;uniform float rad,rot,time,sea,ice,soot,temp,off,aur,flash;uniform vec3 light3,ai3;uniform sampler2D day,night,high,mask;
float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return .5*noise(p)+.25*noise(p*2.1+7.)+.125*noise(p*4.3+3.)+.06*noise(p*8.7);}
void main(){
 vec2 p=(gl_FragCoord.xy-ctr)/rad;float r=length(p);vec3 sun=normalize(vec3(-.90,.36,.16)),col=vec3(.012,.020,.034);
 vec2 g=floor(gl_FragCoord.xy/2.6);float s=hash(g);if(s>.9988)col+=vec3(.75,.82,.95)*(s-.9988)*620.*hash(g+3.);
 vec3 airc=mix(vec3(.25,.52,.95),vec3(.72,.42,.24),clamp(soot,0.,1.));
 if(r>1.){float a=exp(-(r-1.)*17.)*(.16+.95*smoothstep(-.45,.8,dot(normalize(vec3(p,.15)),sun)));col+=airc*a*.85;}
 else{
  vec3 n=vec3(p,sqrt(1.-r*r));float t=.36;vec3 w=vec3(n.x,n.y*cos(t)+n.z*sin(t),n.z*cos(t)-n.y*sin(t));
  float lat=asin(clamp(w.y,-1.,1.)),lon=atan(w.x,w.z)+rot,deg=lat*57.2958;vec2 uv=vec2(fract(lon/6.28318+.5),.5-lat/3.14159);
  float ldeg=(uv.x-.5)*360.,h=texture2D(high,uv).r*255.-150.,water=texture2D(mask,uv).r,land=1.-water;vec3 c=pow(texture2D(day,uv).rgb,vec3(1.5))*1.5;
  float under=land*smoothstep(-2.5,2.5,sea-h+noise(uv*900.)*3.-1.5)*smoothstep(1.2,4.,sea),dry=water*smoothstep(-6.,2.,h-sea)*smoothstep(4.,20.,-sea);
  float f=fbm(uv*vec2(36.,18.)),white=smoothstep(.55,.8,min(c.r,min(c.g,c.b)))*step(50.,abs(deg));
  c=mix(c,mix(c,vec3(.52,.36,.19),.55)*1.05,land*(1.-white)*clamp((temp-2.)/7.,0.,.75));
  c=mix(c,vec3(.27,.25,.19)*(.7+.6*f),white*smoothstep(6.,45.,sea)*.95);
  c=mix(c,vec3(.30,.31,.17)*(.75+.5*f),dry);c=mix(c,vec3(.05,.33,.42)+.05*f,under*.93);
  float away=1.-max(smoothstep(-150.,-122.,ldeg)*(1.-smoothstep(-62.,-48.,ldeg)),smoothstep(-18.,-4.,ldeg)*(1.-smoothstep(48.,75.,ldeg)));
  float edge=deg>0.?mix(92.,46.,ice)+away*17.*ice:mix(96.,56.,ice),frost=smoothstep(edge-1.5,edge+2.5,abs(deg)+(f-.45)*13.)*step(.02,ice);c=mix(c,vec3(.88,.93,.98)*(.82+.3*f),frost*mix(1.,.82,water));
  float d=dot(n,sun),lit=smoothstep(-.10,.42,d),dark=1.-smoothstep(-.16,.12,d);
  c*=mix(vec3(1.),vec3(.80,.82,.74),water*(1.-under)*(1.-frost));vec3 o=c*(.05+1.10*lit)*(1.-.72*soot);vec3 hv=normalize(sun+vec3(0,0,1));o+=vec3(.9,.85,.7)*pow(max(dot(n,hv),0.),240.)*.10*max(water*(1.-dry),under)*(1.-frost)*lit*(1.-soot);
  o=mix(o,vec3(.30,.24,.19)*(.06+.9*lit)*(.75+.5*fbm(uv*vec2(14.,9.)+time*.03)),soot*.62);
  float coast=smoothstep(60.,66.,ldeg)*(1.-smoothstep(150.,155.,ldeg))*smoothstep(-13.,-10.,deg)*(1.-smoothstep(35.,40.,deg)),north=smoothstep(29.,34.,deg)*(1.-coast);
  vec3 who=vec3(north,coast,max(0.,1.-north-coast));float light=dot(who,light3),ai=dot(who,ai3);
  float L=texture2D(night,uv).r,glow=(pow(L,.8)*2.4+smoothstep(.02,.3,L)*.10)*min(light,1.)+smoothstep(.012,.3,L)*max(light-1.,0.)*.42;
  glow*=(1.-under)*(1.-frost*.9)*(1.-off*(.55+.45*noise(uv*vec2(60.,30.)+floor(time*7.))));
  o+=mix(vec3(1.,.68,.33),vec3(.36,.82,1.),ai)*glow*(dark*1.35+.06)*(1.-.5*soot);
  float mag=abs(deg+9.*cos((ldeg+70.)*.01745)*sign(deg)),band=mix(70.,43.,aur),au=exp(-pow((mag-band)/mix(3.,9.,aur),2.))*(.45+.75*noise(vec2(ldeg*.22+time*.8,mag*.12)));
  o+=mix(vec3(.12,.95,.50),vec3(.85,.18,.42),smoothstep(band-9.,band+2.,60.-mag+band*.35))*au*aur*(dark*.9+.12);
  float rim=pow(1.-n.z,2.6);o+=airc*rim*(.10+.95*smoothstep(-.30,.75,d))*.8;col=o;}
 col+=flash*vec3(1.,.9,.78)*exp(-r*1.3);
 gl_FragColor=vec4(pow(clamp(col,0.,1.),vec3(.88)),1.);}`
const PV = "attribute vec4 a;attribute vec4 b;varying vec4 c;uniform vec2 res;void main(){gl_Position=vec4(a.xy/res*2.-1.,0,1);gl_PointSize=a.z;c=b;}"
const PF = "precision mediump float;varying vec4 c;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c.rgb,1.)*c.a*pow(max(0.,1.-d),1.6);}"
function make(canvas, maps) {
  const gl = canvas.getContext("webgl", { alpha: false, antialias: true, preserveDrawingBuffer: location.search.includes("frame") })
  if (!gl) return null
  const uni = {}; let prog, dots, res, quad, buf
  const program = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(x)); gl.attachShader(p, x) } gl.linkProgram(p); return p }
  const NAMES = ["day", "night", "high", "mask"]
  async function setup() {
    prog = program(VERT, FRAG); dots = program(PV, PF); quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); buf = gl.createBuffer()
    for (const n of ["ctr", "rad", "rot", "time", "sea", "ice", "soot", "temp", "light3", "ai3", "off", "aur", "flash", ...NAMES]) uni[n] = gl.getUniformLocation(prog, n)
    res = gl.getUniformLocation(dots, "res")
    await Promise.all(NAMES.map((n, i) => new Promise((ok, no) => { const im = new Image(); im.onload = () => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, im); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.REPEAT], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); ok() }; im.onerror = no; im.src = maps[n] })))
  }
  /** at: { ctr: [x, y], rad, rot, time, sea, ice, soot, temp, light3, ai3, off, aur, flash }. light3 and ai3 are for north, coast and south. points: x, y, size, 0, r, g, b, a and so on */
  function draw(at, points) {
    const W = canvas.width, H = canvas.height
    gl.viewport(0, 0, W, H); gl.disable(gl.BLEND); gl.useProgram(prog); gl.bindBuffer(gl.ARRAY_BUFFER, quad); const a = gl.getAttribLocation(prog, "a"); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0)
    for (const [n, v] of Object.entries(at)) Array.isArray(v) ? gl[`uniform${v.length}f`](uni[n], ...v) : gl.uniform1f(uni[n], v)
    NAMES.forEach((n, i) => gl.uniform1i(uni[n], i)); gl.drawArrays(gl.TRIANGLES, 0, 3)
    if (!points.length) return
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.useProgram(dots); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(points), gl.DYNAMIC_DRAW)
    for (const [n, o] of [["a", 0], ["b", 16]]) { const l = gl.getAttribLocation(dots, n); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 4, gl.FLOAT, false, 32, o) }
    gl.uniform2f(res, W, H); gl.drawArrays(gl.POINTS, 0, points.length / 8)
  }
  return { setup, draw }
}
/** Where a place on the turning globe is on the screen: x and y from -1 to 1. z is below 0 on the far side */
function spot(lat, lon, rot) { const la = lat / 57.2958, lo = lon / 57.2958 - rot, x = Math.cos(la) * Math.sin(lo), y = Math.sin(la), z = Math.cos(la) * Math.cos(lo); return [x, y * cosT - z * sinT, y * sinT + z * cosT] }
return { make, spot, cosT, sinT }
})()
