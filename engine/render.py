"""QUIZ FACTORY - moteur de rendu 3D (OpenGL 3.3 via moderngl, fonctionne sans GPU).
Plateau neon, faisceaux volumetriques, ecrans flottants, presentateur 3D, bloom HDR, UI 3D."""
import numpy as np
import moderngl
from .character import build_parts, pose_to_draws, T, Rx, Ry, Rz, S
from .meshgen import mesh_from_sdf, capsule, smin, ellipsoid, box
from . import ui
from .props import build_props

# ---------------------------------------------------------------- shaders
LIT_VS = """
#version 330
uniform mat4 u_vp; uniform mat4 u_model; uniform float u_bend;
in vec3 in_pos; in vec3 in_nrm; in vec3 in_col; in float in_emi; in float in_spec;
out vec3 v_pos; out vec3 v_nrm; out vec3 v_col; out float v_emi; out float v_spec;
void main(){
  vec3 p = in_pos; p.y += u_bend * p.x * p.x;
  vec4 w = u_model * vec4(p,1.0);
  v_pos = w.xyz; v_nrm = normalize(mat3(u_model) * in_nrm);
  v_col = in_col; v_emi = in_emi; v_spec = in_spec;
  gl_Position = u_vp * w;
}"""
LIT_FS = """
#version 330
uniform vec3 u_cam; uniform vec3 u_key_dir; uniform vec3 u_key_col;
uniform vec3 u_rim1_dir; uniform vec3 u_rim1_col; uniform vec3 u_rim2_dir; uniform vec3 u_rim2_col;
uniform vec3 u_amb_top; uniform vec3 u_amb_bot; uniform float u_emi_gain; uniform float u_flash;
in vec3 v_pos; in vec3 v_nrm; in vec3 v_col; in float v_emi; in float v_spec;
out vec4 frag;
void main(){
  vec3 n = normalize(v_nrm); vec3 v = normalize(u_cam - v_pos);
  if(dot(n,v) < -0.2) n = -n;
  float ndl = dot(n, -u_key_dir);
  float diff = smoothstep(-0.25, 0.55, ndl) * 0.8 + 0.2 * max(ndl, 0.0);
  vec3 amb = mix(u_amb_bot, u_amb_top, n.y*0.5+0.5);
  vec3 col = v_col * (amb + u_key_col * diff);
  float fres = pow(clamp(1.0 - dot(n,v), 0.0, 1.0), 2.6);   // sans borne : valeur negative -> NaN -> rectangle noir apres le flou
  col += fres * (u_rim1_col * max(dot(n,-u_rim1_dir),0.0) + u_rim2_col * max(dot(n,-u_rim2_dir),0.0));
  vec3 h = normalize(-u_key_dir + v);
  col += u_key_col * pow(max(dot(n,h),0.0), 48.0) * v_spec * 0.7;
  col += v_col * v_emi * u_emi_gain;
  col += u_flash * v_col * 0.4;
  if(!(dot(col,col) < 1e6)) col = v_col;
  frag = vec4(col, 1.0);
}"""

FLOOR_VS = """
#version 330
uniform mat4 u_vp; uniform float u_y;
in vec2 in_xz; out vec3 v_pos;
void main(){ v_pos = vec3(in_xz.x, u_y, in_xz.y); gl_Position = u_vp * vec4(v_pos,1.0); }"""
FLOOR_FS = """
#version 330
uniform float u_time; uniform float u_count; uniform vec3 u_count_col; uniform float u_level;
uniform vec3 u_spot_pos[6]; uniform vec3 u_spot_col[6]; uniform vec3 u_host; uniform vec3 u_cam;
uniform float u_pulse; uniform vec3 u_ring_col1; uniform vec3 u_ring_col2; uniform float u_pitch;
in vec3 v_pos; out vec4 frag;
float ring(float r, float r0, float w){ float d=(r-r0)/w; return exp(-d*d); }
void main(){
  float r = length(v_pos.xz); float a = atan(v_pos.z, v_pos.x);
  vec3 col;
  if(u_level > 0.5){
    col = vec3(0.035,0.03,0.09) + vec3(0.03,0.02,0.06)*(1.0 - r/2.4);
    if(u_pitch > 0.5){
      float stripe = step(0.5, fract(v_pos.z*1.6));
      col = mix(vec3(0.05,0.20,0.07), vec3(0.07,0.26,0.09), stripe) * (1.05 - 0.3*r/2.3);
      col += vec3(0.9) * ring(r, 0.95, 0.012) * 1.1;
      col += vec3(0.9) * (1.0 - smoothstep(0.008, 0.016, abs(v_pos.z + 0.0))) * step(1.0, r) * 1.1;
      col += vec3(0.9) * (1.0 - smoothstep(0.03, 0.045, r)) * 1.1;
    }
    // anneaux neon
    float seg = step(0.0, sin(a*12.0 + u_time*1.2));
    col += u_ring_col1 * ring(r, 2.18, 0.022) * 2.6;
    float np_ = 1.0 - u_pitch;
    col += u_ring_col2 * ring(r, 1.45, 0.018) * (1.4 + 1.0*seg) * np_;
    col += u_ring_col1 * ring(r, 0.75, 0.016) * 1.8 * np_;
    col += vec3(1.0,0.5,0.15) * ring(r, 0.4, 0.012) * 1.5 * np_;
    // motifs fleches
    float arrows = step(0.93, fract((a/6.2831)*24.0 - u_time*0.25)) * ring(r, 1.82, 0.05);
    col += u_ring_col2 * arrows * 1.4;
    // anneau du compte a rebours
    float fa = fract(0.25 - a/6.2831);
    float lit = step(fa, u_count) * step(0.001, u_count);
    float ticks = step(0.12, fract(fa*20.0));
    col += u_count_col * ring(r, 1.82, 0.04) * lit * ticks * 3.5;
    col += vec3(1.0) * u_pulse * ring(r, 2.18, 0.08) * 2.0;
  } else {
    col = vec3(0.012,0.01,0.03);
    float g = max(ring(fract(r*1.2),0.5,0.02), 0.0) * 0.0;
    col += vec3(0.08,0.06,0.2) * exp(-max(r-2.4,0.0)*0.6) * 0.5;
    float grid = (1.0-smoothstep(0.0,0.02,abs(fract(v_pos.x*0.8)-0.5)-0.47)) + (1.0-smoothstep(0.0,0.02,abs(fract(v_pos.z*0.8)-0.5)-0.47));
    col += vec3(0.15,0.1,0.35) * grid * 0.12 * exp(-r*0.15);
  }
  // flaques de lumiere des projecteurs
  for(int i=0;i<6;i++){ float d = length(v_pos.xz - u_spot_pos[i].xz); col += u_spot_col[i] * exp(-d*d*2.2) * 0.35; }
  // ombre du presentateur
  float hd = length((v_pos.xz - u_host.xz) * vec2(1.0,1.4));
  col *= mix(0.35, 1.0, smoothstep(0.08, 0.42, hd));
  // reflet brillant (fresnel)
  vec3 v = normalize(u_cam - v_pos);
  col += vec3(0.10,0.06,0.22) * pow(1.0 - abs(v.y), 4.0) * 0.6;
  frag = vec4(col, 1.0);
}"""

BG_VS = """
#version 330
uniform mat4 u_vp; in vec3 in_pos; out vec3 v_pos;
void main(){ v_pos = in_pos; gl_Position = u_vp * vec4(in_pos,1.0); }"""
BG_FS = """
#version 330
uniform float u_time; uniform vec3 u_wall_a; uniform vec3 u_wall_b; uniform float u_flash;
in vec3 v_pos; out vec4 frag;
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
void main(){
  float a = atan(v_pos.x, -v_pos.z); float y = v_pos.y;
  vec3 col = mix(vec3(0.05,0.025,0.12), vec3(0.006,0.004,0.02), smoothstep(0.0, 9.0, y));
  // mur LED : grille de dalles lumineuses
  vec2 uv = vec2(a*6.0, y*1.3);
  vec2 cell = floor(uv); vec2 f = fract(uv);
  float tile = smoothstep(0.0,0.08,f.x)*smoothstep(1.0,0.92,f.x)*smoothstep(0.0,0.1,f.y)*smoothstep(1.0,0.9,f.y);
  float wave = 0.5+0.5*sin(cell.x*0.7 + cell.y*0.9 - u_time*2.0);
  float band = smoothstep(1.2,2.2,y)*smoothstep(6.5,4.5,y);
  vec3 led = mix(u_wall_a, u_wall_b, wave);
  col += led * tile * band * (0.10 + 0.16*hash(cell + floor(u_time*2.0)*0.0)) ;
  // rampe lumineuse (truss)
  float dots = smoothstep(0.35,0.0,length(vec2(fract(a*9.0)-0.5, (y-7.2)*3.0)));
  col += vec3(1.0,0.9,1.0) * dots * 1.6;
  col += vec3(0.5,0.3,1.0) * exp(-abs(y-7.2)*3.0) * 0.08;
  // public en silhouette + petites lumieres
  float crowd = 1.05 + 0.18*sin(a*55.0) + 0.1*sin(a*131.0+1.3) + 0.04*sin(u_time*3.0 + a*80.0);
  if(y < crowd){ col = vec3(0.01,0.006,0.025) + vec3(0.12,0.05,0.2)*smoothstep(crowd-0.6, crowd, y)*0.4;
    vec2 pc = floor(vec2(a*70.0, y*14.0)); float h = hash(pc);
    if(h > 0.985){ col += vec3(1.0,0.85,0.6) * (0.5+0.5*sin(u_time*4.0 + h*50.0)) * 1.2; } }
  // bokeh
  vec2 bc = floor(vec2(a*14.0, y*2.0)); float bh = hash(bc+7.0);
  vec2 bf = fract(vec2(a*14.0, y*2.0)) - vec2(hash(bc+3.0), hash(bc+5.0))*0.6 - 0.2;
  if(bh > 0.8 && y > 1.6) col += mix(u_wall_a,u_wall_b,hash(bc)) * smoothstep(0.18,0.05,length(bf*vec2(1.0,0.5))) * 0.35;
  col += u_flash * vec3(0.3,0.25,0.4);
  frag = vec4(col, 1.0);
}"""

BEAM_VS = """
#version 330
uniform mat4 u_vp; uniform mat4 u_model;
in vec3 in_pos; in vec3 in_nrm; out vec3 v_nrm; out vec3 v_pos; out float v_t;
void main(){ vec4 w = u_model*vec4(in_pos,1.0); v_pos=w.xyz; v_nrm=normalize(mat3(u_model)*in_nrm); v_t = -in_pos.y; gl_Position=u_vp*w; }"""
BEAM_FS = """
#version 330
uniform vec3 u_col; uniform vec3 u_cam; in vec3 v_nrm; in vec3 v_pos; in float v_t; out vec4 frag;
void main(){ vec3 v = normalize(u_cam - v_pos); float f = abs(dot(normalize(v_nrm), v));
  float i = pow(f, 3.0) * (1.0 - smoothstep(0.3, 1.0, v_t)) * smoothstep(0.0, 0.08, v_t) ;
  frag = vec4(u_col * i * 1.1, 1.0); }"""

TEX_VS = """
#version 330
uniform mat4 u_mvp; in vec2 in_uv; out vec2 v_uv;
void main(){ v_uv = in_uv; gl_Position = u_mvp * vec4(in_uv.x-0.5, 0.5-in_uv.y, 0.0, 1.0); }"""
TEX_FS = """
#version 330
uniform sampler2D u_tex; uniform float u_alpha; uniform float u_gain; uniform int u_mode;
uniform float u_prog; uniform vec3 u_col;
in vec2 v_uv; out vec4 frag;
void main(){
  if(u_mode == 1){ // anneau de progression du compte a rebours
    vec2 p = v_uv*2.0-1.0; float r = length(p); float a = fract(0.25 - atan(-p.y,p.x)/6.2831853);
    float ringm = smoothstep(0.02,0.0,abs(r-0.86)-0.07);
    vec3 c = mix(u_col*0.25, u_col*1.6, step(a, u_prog));
    vec4 t = texture(u_tex, v_uv);
    vec3 outc = t.rgb + c*ringm*(1.0-t.a);
    float oa = max(t.a, ringm);
    frag = vec4(outc, oa) * u_alpha; return; }
  vec4 t = texture(u_tex, v_uv);
  frag = vec4(t.rgb*u_gain, t.a) * u_alpha;
}"""

PART_VS = """
#version 330
uniform mat4 u_vp; in vec3 in_pos; in vec3 in_col; out vec3 v_col;
void main(){ v_col=in_col; gl_Position=u_vp*vec4(in_pos,1.0); }"""
PART_FS = """
#version 330
in vec3 v_col; out vec4 frag; void main(){ frag=vec4(v_col,1.0); }"""

QUAD_VS = """
#version 330
in vec2 in_p; out vec2 v_uv; void main(){ v_uv=in_p*0.5+0.5; gl_Position=vec4(in_p,0.0,1.0); }"""
BRIGHT_FS = """
#version 330
uniform sampler2D u_tex; in vec2 v_uv; out vec4 frag;
void main(){ vec3 c = texture(u_tex, v_uv).rgb; if(!(dot(c,c) < 1e6)) c = vec3(0.0); float l = max(c.r,max(c.g,c.b));
  frag = vec4(c * smoothstep(1.05, 2.2, l), 1.0); }"""
BLUR_FS = """
#version 330
uniform sampler2D u_tex; uniform vec2 u_dir; in vec2 v_uv; out vec4 frag;
void main(){ float w[5] = float[](0.227027,0.1945946,0.1216216,0.054054,0.016216);
  vec3 c = texture(u_tex, v_uv).rgb*w[0];
  for(int i=1;i<5;i++){ c += texture(u_tex, v_uv+u_dir*float(i)).rgb*w[i]; c += texture(u_tex, v_uv-u_dir*float(i)).rgb*w[i]; }
  frag = vec4(c,1.0); }"""
COMP_FS = """
#version 330
uniform sampler2D u_scene; uniform sampler2D u_b1; uniform sampler2D u_b2; uniform float u_time;
uniform float u_flash; uniform float u_exposure; in vec2 v_uv; out vec4 frag;
vec3 aces(vec3 x){ return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14),0.0,1.0); }
float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
void main(){
  vec3 c = texture(u_scene, v_uv).rgb; if(!(dot(c,c) < 1e6)) c = vec3(0.0);
  c += texture(u_b1, v_uv).rgb * 0.9 + texture(u_b2, v_uv).rgb * 0.8;
  // brume douce vers le haut
  c += vec3(0.05,0.03,0.11) * smoothstep(0.2, 1.0, v_uv.y) * 0.6;
  c *= u_exposure;
  c = aces(c);
  vec2 d = v_uv - 0.5; c *= 1.0 - dot(d*vec2(1.25,0.85), d*vec2(1.25,0.85))*0.55;
  c = mix(c, vec3(1.0), u_flash*0.65);
  frag = vec4(pow(c, vec3(1.0/1.05)), 1.0);
}"""


def perspective(fovy, aspect, n, f):
    t = 1.0 / np.tan(np.radians(fovy) / 2)
    m = np.zeros((4, 4), np.float32)
    m[0, 0] = t / aspect; m[1, 1] = t; m[2, 2] = (f + n) / (n - f); m[2, 3] = 2 * f * n / (n - f); m[3, 2] = -1
    return m


def look_at(eye, target, up=(0, 1, 0)):
    eye = np.asarray(eye, np.float32); target = np.asarray(target, np.float32)
    f = target - eye; f /= np.linalg.norm(f)
    s = np.cross(f, up); s /= np.linalg.norm(s)
    u = np.cross(s, f)
    m = np.eye(4, dtype=np.float32)
    m[0, :3] = s; m[1, :3] = u; m[2, :3] = -f
    m[:3, 3] = -m[:3, :3] @ eye
    return m


def gl(m):
    return np.ascontiguousarray(m.T, dtype=np.float32).tobytes()


class Renderer:
    def __init__(self, W=1080, H=1920, cache="cache", samples=4):
        self.W, self.H = W, H
        self.ctx = moderngl.create_standalone_context(backend="egl")
        ctx = self.ctx
        self.lit = ctx.program(vertex_shader=LIT_VS, fragment_shader=LIT_FS)
        self.floor_p = ctx.program(vertex_shader=FLOOR_VS, fragment_shader=FLOOR_FS)
        self.bg_p = ctx.program(vertex_shader=BG_VS, fragment_shader=BG_FS)
        self.beam_p = ctx.program(vertex_shader=BEAM_VS, fragment_shader=BEAM_FS)
        self.tex_p = ctx.program(vertex_shader=TEX_VS, fragment_shader=TEX_FS)
        self.part_p = ctx.program(vertex_shader=PART_VS, fragment_shader=PART_FS)
        self.bright_p = ctx.program(vertex_shader=QUAD_VS, fragment_shader=BRIGHT_FS)
        self.blur_p = ctx.program(vertex_shader=QUAD_VS, fragment_shader=BLUR_FS)
        self.comp_p = ctx.program(vertex_shader=QUAD_VS, fragment_shader=COMP_FS)

        # cibles de rendu
        self.ms_col = ctx.renderbuffer((W, H), 4, samples=samples, dtype="f2")
        self.ms_dep = ctx.depth_renderbuffer((W, H), samples=samples)
        self.ms_fbo = ctx.framebuffer([self.ms_col], self.ms_dep)
        self.hdr = ctx.texture((W, H), 4, dtype="f2")
        self.hdr_fbo = ctx.framebuffer([self.hdr])
        self.b = []
        for div in (4, 4, 8, 8):
            t = ctx.texture((W // div, H // div), 4, dtype="f2"); t.repeat_x = t.repeat_y = False
            self.b.append((t, ctx.framebuffer([t])))
        self.out = ctx.texture((W, H), 4)
        self.out_fbo = ctx.framebuffer([self.out])
        self.quad = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], np.float32).tobytes())
        self.qv = {p: ctx.vertex_array(p, [(self.quad, "2f", "in_p")]) for p in (self.bright_p, self.blur_p, self.comp_p)}

        # personnage
        self.parts = {}
        for name, (v, f) in build_parts(cache + "/char").items():
            self.parts[name] = self._lit_vao(v, f)
        # accessoires thematiques
        self.props = {k: self._lit_vao(v, f) for k, (v, f) in build_props(cache + "/props").items()}
        # decor
        self._build_set(cache)
        uvq = np.array([0, 0, 1, 0, 0, 1, 1, 1], np.float32)
        self.uvbuf = ctx.buffer(uvq.tobytes())
        self.tex_vao = ctx.vertex_array(self.tex_p, [(self.uvbuf, "2f", "in_uv")])
        self.textures = {}
        self.part_buf = ctx.buffer(reserve=4 * 6 * 6 * 4000, dynamic=True)
        self.part_vao = ctx.vertex_array(self.part_p, [(self.part_buf, "3f 3f", "in_pos", "in_col")])

    # ------------------------------------------------------------ helpers
    def _lit_vao(self, v, f):
        vb = self.ctx.buffer(v.tobytes()); ib = self.ctx.buffer(f.astype(np.uint32).tobytes())
        return self.ctx.vertex_array(self.lit, [(vb, "3f 3f 3f 1f 1f", "in_pos", "in_nrm", "in_col", "in_emi", "in_spec")], ib)

    def texture(self, key, img):
        if key in self.textures:
            return self.textures[key]
        arr, (w, h) = ui.to_array(img)
        t = self.ctx.texture((w, h), 4, arr.tobytes())
        t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 4
        self.textures[key] = (t, w, h)
        return self.textures[key]

    def _build_set(self, cache):
        ctx = self.ctx
        # sol : disque (plateau surele) + grand sol
        def disc(r, n=160):
            a = np.linspace(0, 2 * np.pi, n + 1)
            pts = [(0, 0)]
            for x in a:
                pts.append((r * np.cos(x), r * np.sin(x)))
            return np.array(pts, np.float32)
        self.floor_in = ctx.vertex_array(self.floor_p, [(ctx.buffer(disc(2.3).tobytes()), "2f", "in_xz")])
        self.floor_out = ctx.vertex_array(self.floor_p, [(ctx.buffer(disc(30, 96).tobytes()), "2f", "in_xz")])
        self.floor_mode = moderngl.TRIANGLE_FAN
        # tranche du plateau : cylindre avec bande neon
        import os
        from .meshgen import mesh_from_sdf as msdf

        def plat_sdf(p):
            r = np.linalg.norm(p[:, [0, 2]], axis=1)
            return np.maximum(r - 2.3, np.abs(p[:, 1] - 0.06) - 0.06)

        def plat_col(p, n):
            N = len(p); col = np.tile(np.array([0.08, 0.06, 0.16], np.float32), (N, 1))
            emi = np.zeros(N, np.float32)
            band = np.abs(p[:, 1] - 0.06) < 0.022
            col[band] = (0.3, 0.8, 1.0); emi[band] = 2.5
            return col, emi, np.full(N, 0.5, np.float32)
        path = os.path.join(cache, "set_plat.npz")
        if not os.path.exists(path):
            v, f = msdf(plat_sdf, (-2.35, -0.02, -2.35), (2.35, 0.14, 2.35), 0.02, plat_col)
            np.savez_compressed(path, v=v, f=f)
        z = np.load(path); self.plat = self._lit_vao(z["v"], z["f"])

        # pupitres neon
        def pod_sdf(p):
            d = capsule(p, (0, 0.0, 0), (0, 0.9, 0), 0.22, 0.16)
            d = smin(d, ellipsoid(p, (0, 0.98, 0.02), (0.30, 0.08, 0.26)), 0.06)
            return d

        def pod_col(p, n):
            N = len(p); col = np.tile(np.array([0.12, 0.09, 0.22], np.float32), (N, 1))
            emi = np.zeros(N, np.float32)
            for yb in (0.25, 0.6):
                band = np.abs(p[:, 1] - yb) < 0.02
                col[band] = (1.0, 0.45, 0.2); emi[band] = 2.4
            top = p[:, 1] > 1.02
            col[top] = (0.4, 0.85, 1.0); emi[top] = 1.4
            return col, emi, np.full(N, 0.6, np.float32)
        path = os.path.join(cache, "set_pod.npz")
        if not os.path.exists(path):
            v, f = msdf(pod_sdf, (-0.35, -0.25, -0.35), (0.35, 1.1, 0.35), 0.012, pod_col)
            np.savez_compressed(path, v=v, f=f)
        z = np.load(path); self.pod = self._lit_vao(z["v"], z["f"])

        # fond cylindrique
        n = 128
        a = np.linspace(-np.pi, np.pi, n + 1)
        R = 13.0
        verts = []
        for i in range(n):
            for (aa, yy) in ((a[i], -1), (a[i + 1], -1), (a[i], 12), (a[i + 1], -1), (a[i + 1], 12), (a[i], 12)):
                verts.append((R * np.sin(aa), yy, -R * np.cos(aa)))
        self.bg = ctx.vertex_array(self.bg_p, [(ctx.buffer(np.array(verts, np.float32).tobytes()), "3f", "in_pos")])

        # cone de faisceau (apex en 0, pointe vers -y, longueur 1, rayon 1)
        m = 48; tri = []
        for i in range(m):
            a0, a1 = 2 * np.pi * i / m, 2 * np.pi * (i + 1) / m
            p0 = (0, 0, 0)
            p1 = (np.cos(a0), -1, np.sin(a0)); p2 = (np.cos(a1), -1, np.sin(a1))
            for p, aa in ((p0, (a0 + a1) / 2), (p1, a0), (p2, a1)):
                nn = np.array([np.cos(aa), 1.0, np.sin(aa)]); nn /= np.linalg.norm(nn)
                tri.append(list(p) + list(nn))
        self.beam = ctx.vertex_array(self.beam_p, [(ctx.buffer(np.array(tri, np.float32).tobytes()), "3f 3f", "in_pos", "in_nrm")])

    # ------------------------------------------------------------ rendu d'une image
    def render(self, F):
        """F : dict decrivant l'image (camera, pose, decor, ui...). Retourne bytes RGB (bas->haut)."""
        ctx = self.ctx
        W, H = self.W, self.H
        cam = F["cam"]
        proj = perspective(cam["fov"], W / H, 0.05, 60.0)
        view = look_at(cam["pos"], cam["target"])
        vp = proj @ view
        t = F["time"]

        self.ms_fbo.use(); ctx.viewport = (0, 0, W, H)
        ctx.clear(0, 0, 0, 1, depth=1.0)
        ctx.enable(moderngl.DEPTH_TEST); ctx.disable(moderngl.BLEND); ctx.disable(moderngl.CULL_FACE)

        desk = F.get("decor")          # plateau peint : le fond cylindrique, le sol et la scène ne sont pas calculés
        # fond
        self.bg_p["u_vp"].write(gl(vp)); self.bg_p["u_time"].value = t
        self.bg_p["u_wall_a"].value = F["wall_a"]; self.bg_p["u_wall_b"].value = F["wall_b"]
        self.bg_p["u_flash"].value = F.get("flash", 0.0)
        ctx.depth_mask = False
        if not desk: self.bg.render()
        ctx.depth_mask = True

        # sol
        fp = self.floor_p
        fp["u_vp"].write(gl(vp)); fp["u_time"].value = t
        fp["u_count"].value = F.get("count", 0.0); fp["u_count_col"].value = F.get("count_col", (1, 0.5, 0.1))
        fp["u_host"].value = tuple(F["host_pos"]); fp["u_cam"].value = tuple(cam["pos"])
        fp["u_pulse"].value = F.get("pulse", 0.0)
        fp["u_ring_col1"].value = F["ring1"]; fp["u_ring_col2"].value = F["ring2"]
        fp["u_pitch"].value = float(F.get("pitch", 0.0))
        sp = np.zeros((6, 3), np.float32); sc = np.zeros((6, 3), np.float32)
        for i, b in enumerate(F["beams"][:6]):
            sp[i] = b["target"]; sc[i] = b["col"]
        fp["u_spot_pos"].write(sp.tobytes()); fp["u_spot_col"].write(sc.tobytes())
        fp["u_level"].value = 0.0; fp["u_y"].value = 0.0
        if not desk: self.floor_out.render(self.floor_mode)
        fp["u_level"].value = 1.0; fp["u_y"].value = 0.121
        if not desk: self.floor_in.render(self.floor_mode)

        # objets eclaires
        L = self.lit
        L["u_vp"].write(gl(vp)); L["u_cam"].value = tuple(cam["pos"])
        L["u_key_dir"].value = tuple(F["key_dir"]); L["u_key_col"].value = F["key_col"]
        L["u_rim1_dir"].value = (0.9, -0.2, 0.4); L["u_rim1_col"].value = F["rim1"]
        L["u_rim2_dir"].value = (-0.9, -0.2, 0.4); L["u_rim2_col"].value = F["rim2"]
        L["u_amb_top"].value = (0.34, 0.30, 0.48); L["u_amb_bot"].value = (0.12, 0.08, 0.2)
        L["u_flash"].value = F.get("flash", 0.0)
        L["u_emi_gain"].value = 1.0; L["u_bend"].value = 0.0
        L["u_model"].write(gl(np.eye(4, dtype=np.float32)))
        if not desk: self.plat.render()
        for pm in F["podiums"]:
            L["u_model"].write(gl(pm)); self.pod.render()
        # presentateur
        L["u_amb_top"].value = (0.40, 0.36, 0.52); L["u_amb_bot"].value = (0.16, 0.11, 0.24)
        L["u_key_col"].value = tuple(np.asarray(F["key_col"]) * 0.8)
        if "draws" in F: L["u_amb_top"].value = (0.45, 0.42, 0.44); L["u_amb_bot"].value = (0.25, 0.20, 0.20)
        if "draws" in F:  # présentateur v2 : contre-jour doux, sans reflets colorés
            for k in ("u_rim1_col", "u_rim2_col"):
                c = np.asarray(F["rim1" if k == "u_rim1_col" else "rim2"], float); L[k].value = tuple((0.18 * c + 0.82 * c.mean() * np.array([1.0, 0.93, 0.86])) * 0.38)
        for name, m, bend in (F["draws"] if "draws" in F else pose_to_draws(F["pose"])):
            L["u_model"].write(gl(m)); L["u_bend"].value = bend
            self.parts[name].render()
        L["u_rim1_col"].value = F["rim1"]; L["u_rim2_col"].value = F["rim2"]
        L["u_bend"].value = 0.0
        L["u_amb_top"].value = (0.36, 0.32, 0.5); L["u_amb_bot"].value = (0.14, 0.1, 0.22)
        for name, m in F.get("props", []):
            L["u_model"].write(gl(m)); self.props[name].render()

        # ecrans flottants (quads textures dans le monde)
        ctx.enable(moderngl.BLEND); ctx.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        ctx.depth_mask = False
        if desk: self.ms_fbo.depth_mask = False      # les calques transparents ne se masquent pas entre eux
        for s in F["screens"]:
            tex, w, h = self.textures[s["tex"]]
            tex.use(0)
            m = T(*s["pos"]) @ Ry(s["yaw"]) @ Rx(s.get("pitch", 0)) @ S(s["w"], s["w"] * h / w, 1)
            self.tex_p["u_mvp"].write(gl(vp @ m)); self.tex_p["u_alpha"].value = s.get("alpha", 1.0)
            self.tex_p["u_gain"].value = s.get("gain", 1.6); self.tex_p["u_mode"].value = 0
            self.tex_vao.render(moderngl.TRIANGLE_STRIP)

        self.ms_fbo.depth_mask = True
        # faisceaux (additifs)
        ctx.blend_func = moderngl.ONE, moderngl.ONE
        self.beam_p["u_vp"].write(gl(vp)); self.beam_p["u_cam"].value = tuple(cam["pos"])
        for b in F["beams"]:
            apex = np.asarray(b["apex"], np.float32); tgt = np.asarray(b["target"], np.float32)
            d = tgt - apex; Lb = np.linalg.norm(d); d /= Lb
            yax = -d; xax = np.cross(yax, (0, 0, 1)); xax /= np.linalg.norm(xax); zax = np.cross(xax, yax)
            m = np.eye(4, dtype=np.float32); m[:3, 0] = xax * b["rad"]; m[:3, 1] = yax * Lb; m[:3, 2] = zax * b["rad"]; m[:3, 3] = apex
            self.beam_p["u_model"].write(gl(m)); self.beam_p["u_col"].value = tuple(b["col"])
            self.beam.render()
        # particules (confettis, etincelles)
        if len(F.get("particles", [])):
            data = F["particles"].astype(np.float32)
            self.part_buf.write(data.tobytes())
            ctx.blend_func = moderngl.ONE, moderngl.ONE
            ctx.depth_mask = True
            ctx.disable(moderngl.BLEND)
            self.part_p["u_vp"].write(gl(vp))
            self.part_vao.render(moderngl.TRIANGLES, vertices=len(data))
        ctx.depth_mask = True

        # resolution MSAA -> HDR
        ctx.copy_framebuffer(self.hdr_fbo, self.ms_fbo)
        ctx.disable(moderngl.DEPTH_TEST); ctx.disable(moderngl.BLEND)
        # bloom
        (b0, f0), (b1, f1), (b2, f2), (b3, f3) = self.b
        f0.use(); ctx.viewport = (0, 0, W // 4, H // 4)
        self.hdr.use(0); self.bright_p["u_tex"].value = 0; self.qv[self.bright_p].render(moderngl.TRIANGLE_STRIP)
        for _ in range(2):
            f1.use(); b0.use(0); self.blur_p["u_tex"].value = 0; self.blur_p["u_dir"].value = (1.6 / (W // 4), 0); self.qv[self.blur_p].render(moderngl.TRIANGLE_STRIP)
            f0.use(); b1.use(0); self.blur_p["u_dir"].value = (0, 1.6 / (H // 4)); self.qv[self.blur_p].render(moderngl.TRIANGLE_STRIP)
        f2.use(); ctx.viewport = (0, 0, W // 8, H // 8)
        b0.use(0); self.blur_p["u_dir"].value = (2.0 / (W // 8), 0); self.qv[self.blur_p].render(moderngl.TRIANGLE_STRIP)
        for _ in range(2):
            f3.use(); b2.use(0); self.blur_p["u_dir"].value = (0, 2.0 / (H // 8)); self.qv[self.blur_p].render(moderngl.TRIANGLE_STRIP)
            f2.use(); b3.use(0); self.blur_p["u_dir"].value = (2.0 / (W // 8), 0); self.qv[self.blur_p].render(moderngl.TRIANGLE_STRIP)
        # composition
        self.out_fbo.use(); ctx.viewport = (0, 0, W, H)
        self.hdr.use(0); b0.use(1); b2.use(2)
        cp = self.comp_p
        cp["u_scene"].value = 0; cp["u_b1"].value = 1; cp["u_b2"].value = 2
        cp["u_flash"].value = F.get("screen_flash", 0.0); cp["u_exposure"].value = F.get("exposure", 1.0)
        self.qv[cp].render(moderngl.TRIANGLE_STRIP)

        # interface 3D par-dessus (camera UI fixe)
        ctx.enable(moderngl.BLEND); ctx.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        uproj = perspective(40.0, W / H, 0.1, 20.0)
        D = 3.0
        hh = D * np.tan(np.radians(20.0)); hw = hh * W / H
        for e in F["ui"]:
            tex, w, h = self.textures[e["tex"]]
            pw = e["w"] * W  # largeur en pixels
            sw = pw / W * 2 * hw
            sh = sw * h / w
            x = (e["cx"] * 2 - 1) * hw; y = (1 - e["cy"] * 2) * hh
            sc = e.get("scale", 1.0)
            m = T(x, y, -D + e.get("z", 0.0)) @ Ry(e.get("ry", 0.0)) @ Rx(e.get("rx", 0.0)) @ Rz(e.get("rz", 0.0)) @ S(sw * sc, sh * sc, 1)
            tex.use(0)
            self.tex_p["u_mvp"].write(gl(uproj @ m))
            self.tex_p["u_alpha"].value = float(e.get("alpha", 1.0))
            self.tex_p["u_gain"].value = float(e.get("gain", 1.0))
            self.tex_p["u_mode"].value = int(e.get("mode", 0))
            self.tex_p["u_prog"].value = float(e.get("prog", 0.0))
            self.tex_p["u_col"].value = tuple(e.get("col", (1.0, 0.6, 0.2)))
            self.tex_vao.render(moderngl.TRIANGLE_STRIP)
        ctx.disable(moderngl.BLEND)
        return self.out_fbo.read(components=3)
