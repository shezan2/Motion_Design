// Ozen chrome: the logo as a blade-cut metal object, shaded live in WebGL2.
// Geometry comes from chrome-data.js (signed distance fields baked by ../tools_sdf.py), so edges stay sharp at any zoom.
// Every part is addressed in icon.png units, the same space as LOGO.O. ZEN is mapped into it.
const CHROME = (() => {
  const META = { O: { y: 0, w: 1188, h: 960, box: [52, 109, 448, 429], s: 3 }, D: { y: 960, w: 684, h: 252, box: [194.5, 72.2, 308.5, 114.2], s: 6 }, Z: { y: 1212, w: 1616, h: 568, box: [226, -10, 1034, 274], s: 2 } };
  const LK = 1.278, LX = 62.5, LY = 82;
  const VS = `#version 300 es
  in vec2 a; uniform vec4 box; uniform vec4 xf; uniform vec4 ps; uniform vec2 piv; uniform vec3 grp; uniform vec2 tilt; uniform float z; uniform vec4 view; uniform vec2 res; out vec2 q; out vec3 wp;
  mat3 R(){ float a=tilt.x,b=tilt.y; return mat3(cos(b),0.,-sin(b), 0.,1.,0., sin(b),0.,cos(b))*mat3(1.,0.,0., 0.,cos(a),sin(a), 0.,-sin(a),cos(a)); }
  void main(){ q=mix(box.xy,box.zw,a); vec2 p=(q-piv)*ps.xy; p=mat2(cos(ps.z),sin(ps.z),-sin(ps.z),cos(ps.z))*p+xf.xy; vec3 v=R()*vec3(p-grp.xy,z); float f=2600./(2600.-v.z); v.xy=v.xy*f+grp.xy; wp=v;
    vec2 s=v.xy*res+view.xy; gl_Position=vec4(s.x*2.-1.,1.-s.y*2.,0.,1.); }`;
  const FS = `#version 300 es
  precision highp float; precision highp sampler2D; in vec2 q; in vec3 wp; out vec4 o;
  uniform sampler2D tx; uniform vec4 box; uniform vec4 rect; uniform vec4 ps; uniform vec2 tilt; uniform float gain, side, turn, dark, expo, alpha, warm; uniform vec4 lamp; uniform vec2 eye; uniform float lift, soft; uniform int one;
  float T(ivec2 i){ i=clamp(i,ivec2(rect.xy),ivec2(rect.xy+rect.zw)-1); return texelFetch(tx,i,0).r; }
  vec3 S(vec2 p){ // quadratic B-spline: value and gradient, both smooth
    vec2 t=rect.xy+(p-box.xy)/(box.zw-box.xy)*rect.zw; vec2 b=floor(t); vec2 f=t-b-.5; vec2 w0=.5*(.5-f)*(.5-f),w1=.75-f*f,w2=.5*(.5+f)*(.5+f),g0=f-.5,g1=-2.*f,g2=f+.5; float v=0.;vec2 g=vec2(0);
    for(int j=-1;j<2;j++){float wy=j<0?w0.y:j<1?w1.y:w2.y,gy=j<0?g0.y:j<1?g1.y:g2.y; for(int i=-1;i<2;i++){float wx=i<0?w0.x:i<1?w1.x:w2.x,gx=i<0?g0.x:i<1?g1.x:g2.x; float d=T(ivec2(b)+ivec2(i,j)); v+=d*wx*wy; g+=d*vec2(gx*wy,wx*gy);}}
    return vec3(v,g*rect.zw/(box.zw-box.xy))*gain; }
  float bx(float x,float a,float b,float s){ return smoothstep(a-s,a+s,x)-smoothstep(b-s,b+s,x); }
  float studio(vec3 r){ // hard-edged strip lights in a black room; y up
    float c=cos(turn),s=sin(turn); r.xy=mat2(c,s,-s,c)*r.xy; float v=.018+.05*smoothstep(-.2,.9,r.y);
    v+=1.7*bx(r.y+.22*r.x,.30,.60,.010)*smoothstep(-1.,.35,r.x+.6);
    v+=.95*bx(r.y+.22*r.x,.665,.70,.006);
    v+=1.25*bx(r.x-.30*r.y,-.86,-.55,.010)*smoothstep(-.75,.1,r.y+.35);
    v+=.42*bx(r.x+.12*r.y,.40,.92,.014)*bx(r.y,-.75,.12,.05);
    v+=1.1*bx(r.y-.15*r.x,-.60,-.555,.006);
    v+=.9*smoothstep(-.05,-.75,r.z);
    v+=soft*smoothstep(-.55,.75,r.y+.75*r.x);
    return v; }
  vec3 shade(vec2 p,out float cov,float px){
    vec3 s=S(p); float d=s.x; cov=smoothstep(-px,px,d); vec2 g=s.yz; float L=length(g)/gain; if(L<.95){ float tx1=(box.z-box.x)/rect.z; vec2 e=g/max(length(g),1e-4); for(float k=1.2;k<3.;k+=1.2){ vec2 h=S(p-e*tx1*k).yz; if(length(h)/gain>L){ g=h; L=length(h)/gain; } } } g=g/max(length(g),1e-3);
    float D=d; float sl=D<2.6?1.45:mix(.20,.66,smoothstep(3.4,30.,D)); float e1=smoothstep(2.6-px,2.6+px,D),e2=smoothstep(3.4-px,3.4+px,D); sl=mix(mix(1.45,.02,e1),mix(.20,.66,smoothstep(3.4,30.,D)),e2);
    vec2 n2=-g*sl; float c=cos(ps.z),k=sin(ps.z); n2=vec2(c*n2.x-k*n2.y,k*n2.x+c*n2.y); vec3 n=normalize(vec3(n2,1.));
    if(side>.5){ n=normalize(vec3(-g,.12)); }
    float a=tilt.x,b=tilt.y; n=mat3(cos(b),0.,-sin(b), 0.,1.,0., sin(b),0.,cos(b))*mat3(1.,0.,0., 0.,cos(a),sin(a), 0.,-sin(a),cos(a))*n;
    vec3 v=normalize(vec3((eye-wp.xy)/1500.,1.)); vec3 r=reflect(-v,n); r.y=-r.y; vec3 nn=vec3(n.x,-n.y,n.z);
    vec3 off=vec3(nn.xy*.045,0.); vec3 col=vec3(studio(normalize(r-off)),studio(r),studio(normalize(r+off)));
    float up=r.y; vec3 fill=vec3(.03,.10,.62)*smoothstep(.25,-.85,up)*.55+vec3(.95,.50,.16)*bx(up+.3*r.x,-.42,-.12,.16)*.30; col+=fill;
    float fr=pow(1.-max(dot(n,v),0.),4.); col+=fr*vec3(.25,.34,.6);
    if(side>.5) col*=.42; col+=lift*vec3(.62,.68,.80);
    if(dark>0.){ vec2 dl=(p-lamp.xy)/lamp.z; float I=exp(-dot(dl,dl)*1.1); vec3 tint=mix(vec3(.42,.62,1.25),vec3(1.3,.80,.42),warm); vec3 dk=col*tint*I*lamp.w*1.5+mix(vec3(.004,.012,.05),vec3(.05,.018,.006),warm)*(.35+2.2*I)*lamp.w; col=mix(col,dk,dark); }
    return 1.-exp(-col*expo*1.55); }
  void main(){ vec2 q0=rect.xy+(q-box.xy)/(box.zw-box.xy)*rect.zw; float d0=T(ivec2(q0)); if(d0<-2.5||side>.5&&d0*gain>5.) discard;   // the walls only show as a thin band at the outline
     float px=.5*length(vec2(dFdx(q.x),dFdy(q.x))+0.)+.5*length(vec2(dFdx(q.y),dFdy(q.y))); px=max(px*.5,1e-4); vec2 dx=dFdx(q)*.25,dy=dFdy(q)*.25; vec3 c=vec3(0);float A=0.; if(side>.5||one==1){ float cv; vec3 s=shade(q,cv,side>.5?px*2.:px*1.4); o=vec4(s*cv,cv)*alpha; return; }
    for(int i=0;i<4;i++){ vec2 j=vec2((i&1)==0?-1.:1.,i<2?-1.:1.); float cv; vec3 s=shade(q+dx*j.x*1.+dy*j.y*1.,cv,px); c+=s*cv; A+=cv; } o=vec4(c,A)*.25*alpha; }`;
  let gl, pr, tex, U = {}, ready = false, cv;
  const unpack = async () => {
    const { w, h, z } = CHROME_DATA, bin = Uint8Array.from(atob(z), c => c.charCodeAt(0)), b = new Uint8Array(await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), n = w * h, f = new Float32Array(n);
    for (let y = 0, i = 0; y < h; y++) for (let x = 0, d = 0, v = 0; x < w; x++, i++) { d = (d + (b[i] << 8) + b[n + i]) & 65535; v = (v + d) & 65535; f[i] = v / 65535 * 64 - 4 }
    return { width: w, height: h, f };
  };
  const init = t => {
    const f = t.f;
    cv = document.createElement('canvas'); gl = cv.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, preserveDrawingBuffer: true }); if (!gl) return; cv.addEventListener('webglcontextlost', () => { ready = false });
    const sh = (k, s) => { const o = gl.createShader(k); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); return o };
    pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(pr)); gl.useProgram(pr);
    const n = gl.getProgramParameter(pr, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(pr, i).name; U[a] = gl.getUniformLocation(pr, a) }
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); const V = [], C = 8;                                  // only cells that hold metal are drawn; walls only need the cells along the outline
    for (const k in META) {
      const m = META[k], gain = k === 'Z' ? LK : 1, put = [[], []];
      for (let y = 0; y < m.h; y += C) for (let x = 0; x < m.w; x += C) {
        let lo = 99, hi = -99; for (let j = -1; j <= C; j++) for (let i = -1; i <= C; i++) { const v = f[(m.y + Math.min(m.h - 1, Math.max(0, y + j))) * t.width + Math.min(m.w - 1, Math.max(0, x + i))]; if (v < lo) lo = v; if (v > hi) hi = v }
        if (hi < -1.2) continue; const a = x / m.w, b = y / m.h, c = Math.min(1, (x + C) / m.w), d = Math.min(1, (y + C) / m.h), q = [a, b, c, b, a, d, a, d, c, b, c, d];
        put[0].push(...q); if (lo * gain < 5) put[1].push(...q);
      }
      m.at = put.map(q => { const r = [V.length / 2, q.length / 2]; for (const v of q) V.push(v); return r });
    }
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(V), gl.STATIC_DRAW); const l = gl.getAttribLocation(pr, 'a'); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
    tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R32F, t.width, t.height, 0, gl.RED, gl.FLOAT, f); for (const p of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, p, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); ready = true;
  };
  const fine = { on: false, x: 0, y: 0, z: 0 };     // set by the film renderer, which averages many jittered passes a frame
  const load = unpack().then(init).catch(e => console.warn('chrome off:', e));
  /* parts: [{s:'O'|'D'|'Z', x, y, m, sx, sy, r, pivot:[px,py]}] with x,y in the canvas's current units.
     o: {pivot:[x,y] tilt centre, tilt:[x,y], depth, turn, dark, warm, lamp:[x,y,radius,power] (dark: only the lamp lights the metal), lift (even glow), soft (broad front light, for small sizes), expo, alpha} */
  const draw = (c, parts, o = {}) => {
    const W = c.canvas.width, H = c.canvas.height, M = c.getTransform(), k = M.a;
    if (!ready) return false;
    if (cv.width < W || cv.height < H) { cv.width = Math.max(cv.width, W); cv.height = Math.max(cv.height, H) }
    gl.viewport(0, cv.height - H, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform4f(U.view, (M.e + fine.x) / W, (M.f + fine.y) / H, 1, 0); gl.uniform1i(U.one, fine.on ? 1 : 0); const g = o.pivot || [0, 0], t = o.tilt || [0, 0];
    gl.uniform2f(U.tilt, ...t); gl.uniform3f(U.grp, g[0], g[1], 0); gl.uniform2f(U.eye, ...(o.eye || g)); gl.uniform1f(U.turn, o.turn || 0); gl.uniform1f(U.dark, o.dark || 0); gl.uniform1f(U.warm, o.warm || 0); gl.uniform1f(U.expo, o.expo ?? 1); gl.uniform1f(U.alpha, 1); gl.uniform1f(U.lift, o.lift || 0); gl.uniform1f(U.soft, o.soft || 0); gl.uniform4f(U.lamp, ...(o.lamp || [250, 268, 100, 1]));
    gl.uniform2f(U.res, k / W, k / H);
    const one = (p, z, side) => {
      const m = META[p.s], Zs = p.s === 'Z', b = Zs ? [m.box[0] * LK + LX, m.box[1] * LK + LY, m.box[2] * LK + LX, m.box[3] * LK + LY] : m.box;
      gl.uniform4f(U.box, ...b); gl.uniform4f(U.rect, 0, m.y, m.w, m.h); gl.uniform1f(U.gain, Zs ? LK : 1); gl.uniform2f(U.piv, ...(p.pivot || [250, 268])); gl.uniform4f(U.ps, p.m * (p.sx ?? 1), p.m * (p.sy ?? 1), p.r || 0, 0); gl.uniform4f(U.xf, p.x, p.y, 0, 0); gl.uniform1f(U.z, z); gl.uniform1f(U.side, side);
      gl.drawArrays(gl.TRIANGLES, ...m.at[side]);
    };
    const dep = o.depth || 0, N = dep ? Math.min(fine.on ? 10 : 20, Math.max(5, Math.ceil(dep * k * (Math.abs(t[0]) + Math.abs(t[1])) * 1.2))) : 0;
    for (let i = 0; i < N; i++) for (const p of parts) one(p, -dep + dep * (i + fine.z) / N, 1);
    for (const p of parts) one(p, 0, 0);
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha *= o.alpha ?? 1; c.drawImage(cv, 0, 0, W, H, 0, 0, W, H); c.restore(); return true;
  };
  return { load, draw, fine, get ready() { return ready } };
})();
