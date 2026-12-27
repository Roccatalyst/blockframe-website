// Small Embree path tracer for the blocky cartoon look: hard key light, one light bounce, dry detailed surfaces.
#include "embree4/rtcore.h"
#include <cmath>
#include <vector>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <omp.h>
#include <xmmintrin.h>
#include <pmmintrin.h>
typedef float f;
struct V { f x, y, z; };
static inline V v3(f a, f b, f c) { return {a, b, c}; }
static inline V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static inline V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static inline V operator*(V a, f k) { return {a.x * k, a.y * k, a.z * k}; }
static inline V operator*(V a, V b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
static inline f dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static inline V nrm(V a) { f l = dot(a, a); return a * (1.f / sqrtf(l + 1e-20f)); }
static inline V mix(V a, V b, f t) { return a * (1 - t) + b * t; }
static inline f clamp(f x, f a, f b) { return x < a ? a : x > b ? b : x; }
static inline f sstep(f a, f b, f x) { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
static inline f fr(f x) { return x - floorf(x); }
struct Mesh { int nv, nf; std::vector<V> N; std::vector<f> cv, uv; std::vector<uint32_t> F; RTCScene sc = nullptr; RTCGeometry g = nullptr; V* vb = nullptr; };
struct Lv { int w, h; std::vector<uint8_t> d; };
struct Tex { int w, h; std::vector<uint8_t> d; V avg; std::vector<Lv> m; };
struct Det { int n; std::vector<std::vector<f>> m; };
struct Inst { int mesh, kind, tex, flags; f M[12]; f col[3], col2[3], ts[3], seed, par[4]; };
enum { FACE = 1, UVTEX = 2, PLANAR = 4, NOSHADOW = 8, NOCAM = 16, ALPHA = 32, NOGI = 64 };
struct Frame { V o, r, u, d; f tanx, tany; int nl; f li[8][16]; V amb0, amb1, amb2, fill, bounce; V fogc; f fogk, fogy, fogh; f shaft[16]; f expo, sat; f pad[6]; };
static RTCDevice dev; static std::vector<Mesh*> ME; static std::vector<Tex> TX; static std::vector<Det> DE; static f MT[64][16]; static f LUT[256];
extern "C" {
void rt_init() { _MM_SET_FLUSH_ZERO_MODE(_MM_FLUSH_ZERO_ON); _MM_SET_DENORMALS_ZERO_MODE(_MM_DENORMALS_ZERO_ON); dev = rtcNewDevice("threads=2"); for (int i = 0; i < 256; i++) { f c = i / 255.f; LUT[i] = c <= .04045f ? c / 12.92f : powf((c + .055f) / 1.055f, 2.4f); } }
int rt_mesh(const f* v, int nv, const uint32_t* F, int nf, const f* N, const f* cv, const f* uv) {
    Mesh* m = new Mesh; m->nv = nv; m->nf = nf; m->N.assign((V*)N, (V*)N + nv); m->F.assign(F, F + nf * 3); if (cv) m->cv.assign(cv, cv + nv); if (uv) m->uv.assign(uv, uv + nv * 2);
    m->g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE); m->vb = (V*)rtcSetNewGeometryBuffer(m->g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, 12, nv + 1); memcpy(m->vb, v, nv * 12);
    void* ib = rtcSetNewGeometryBuffer(m->g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, 12, nf); memcpy(ib, F, nf * 12); rtcCommitGeometry(m->g); m->sc = rtcNewScene(dev); rtcAttachGeometry(m->sc, m->g); rtcCommitScene(m->sc); ME.push_back(m); return ME.size() - 1; }
void rt_upd(int id, const f* v, const f* N) { Mesh* m = ME[id]; memcpy(m->vb, v, m->nv * 12); m->N.assign((V*)N, (V*)N + m->nv); rtcUpdateGeometryBuffer(m->g, RTC_BUFFER_TYPE_VERTEX, 0); rtcCommitGeometry(m->g); rtcCommitScene(m->sc); }
static void setavg(Tex& t) { double a[3] = {0, 0, 0}; long n = 0; for (int i = 0; i < t.w * t.h; i += 7) { for (int k = 0; k < 3; k++) a[k] += LUT[t.d[i * 4 + k]]; n++; } t.avg = v3(a[0] / n, a[1] / n, a[2] / n); }
int rt_tex(const uint8_t* p, int w, int h) { Tex t; t.w = w; t.h = h; t.d.assign(p, p + w * h * 4); setavg(t); const uint8_t* a = p; int cw = w, ch = h; auto G = [](f x) { return x <= .0031308f ? 12.92f * x : 1.055f * powf(x, 1 / 2.4f) - .055f; };
    while (cw > 8 && ch > 8) { Lv l; l.w = cw / 2; l.h = ch / 2; l.d.resize(l.w * l.h * 4); for (int y = 0; y < l.h; y++) for (int x = 0; x < l.w; x++) { const uint8_t *q[4] = {a + (2 * y * cw + 2 * x) * 4, a + (2 * y * cw + 2 * x + 1) * 4, a + ((2 * y + 1) * cw + 2 * x) * 4, a + ((2 * y + 1) * cw + 2 * x + 1) * 4}; for (int c = 0; c < 3; c++) { f v = 0; for (int k = 0; k < 4; k++) v += LUT[q[k][c]]; l.d[(y * l.w + x) * 4 + c] = (uint8_t)(G(v * .25f) * 255 + .5f); } l.d[(y * l.w + x) * 4 + 3] = (q[0][3] + q[1][3] + q[2][3] + q[3][3]) / 4; } t.m.push_back(l); a = t.m.back().d.data(); cw = l.w; ch = l.h; }
    TX.push_back(t); return TX.size() - 1; }
void rt_utex(int id, const uint8_t* p) { Tex& t = TX[id]; memcpy(t.d.data(), p, t.w * t.h * 4); }
int rt_det(const f* p, int n) { Det d; d.n = n; d.m.push_back(std::vector<f>(p, p + n * n * 4)); int k = n; while (k > 1) { int h = k / 2; auto& a = d.m.back(); std::vector<f> b(h * h * 4); for (int y = 0; y < h; y++) for (int x = 0; x < h; x++) for (int c = 0; c < 4; c++) b[(y * h + x) * 4 + c] = .25f * (a[(2 * y * k + 2 * x) * 4 + c] + a[(2 * y * k + 2 * x + 1) * 4 + c] + a[((2 * y + 1) * k + 2 * x) * 4 + c] + a[((2 * y + 1) * k + 2 * x + 1) * 4 + c]); d.m.push_back(b); k = h; } DE.push_back(d); return DE.size() - 1; }
void rt_mat(int k, const f* p) { memcpy(MT[k], p, 64); }
}
static inline uint32_t hs(uint32_t x) { x ^= x >> 16; x *= 0x7feb352dU; x ^= x >> 15; x *= 0x846ca68bU; x ^= x >> 16; return x; }
static inline f h3(int x, int y, int z) { return (hs((uint32_t)x * 73856093u ^ (uint32_t)y * 19349663u ^ (uint32_t)z * 83492791u) & 0xffffff) * (1.f / 16777216.f); }
static inline f vn(V p) { int x = (int)floorf(p.x), y = (int)floorf(p.y), z = (int)floorf(p.z); f a = p.x - x, b = p.y - y, c = p.z - z; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c);
    f q0 = h3(x, y, z) * (1 - a) + h3(x + 1, y, z) * a, q1 = h3(x, y + 1, z) * (1 - a) + h3(x + 1, y + 1, z) * a, q2 = h3(x, y, z + 1) * (1 - a) + h3(x + 1, y, z + 1) * a, q3 = h3(x, y + 1, z + 1) * (1 - a) + h3(x + 1, y + 1, z + 1) * a;
    return (q0 * (1 - b) + q1 * b) * (1 - c) + (q2 * (1 - b) + q3 * b) * c; }
static inline f fbm(V p) { return vn(p) * .54f + vn(p * 2.13f + v3(7.1f, 3.3f, 9.7f)) * .29f + vn(p * 4.61f + v3(1.7f, 8.2f, 2.9f)) * .17f; }
static inline void det(const Det& D, f u, f v, f lod, f* o) {
    int L = (int)clamp(lod + .5f, 0, D.m.size() - 1); int n = D.n >> L; const f* a = D.m[L].data(); f x = fr(u) * n - .5f, y = fr(v) * n - .5f; int xi = (int)floorf(x), yi = (int)floorf(y); f fx = x - xi, fy = y - yi; int x0 = (xi + n) % n, x1 = (xi + 1) % n, y0 = (yi + n) % n, y1 = (yi + 1) % n;
    const f *p0 = a + (y0 * n + x0) * 4, *p1 = a + (y0 * n + x1) * 4, *p2 = a + (y1 * n + x0) * 4, *p3 = a + (y1 * n + x1) * 4; for (int c = 0; c < 4; c++) o[c] = (p0[c] * (1 - fx) + p1[c] * fx) * (1 - fy) + (p2[c] * (1 - fx) + p3[c] * fx) * fy; }
static inline void tex(const Tex& T0, f u, f v, bool wrap, f* o, f lod = -9) {
    int Lq = T0.m.empty() ? 0 : (int)clamp(floorf(lod + .5f), 0, T0.m.size()); struct { int w, h; const uint8_t* d; } T; if (Lq <= 0) T = {T0.w, T0.h, T0.d.data()}; else T = {T0.m[Lq - 1].w, T0.m[Lq - 1].h, T0.m[Lq - 1].d.data()};
    f x = (wrap ? fr(u) : clamp(u, 0, 1)) * T.w - .5f, y = (wrap ? fr(v) : clamp(v, 0, 1)) * T.h - .5f; int xi = (int)floorf(x), yi = (int)floorf(y); f fx = x - xi, fy = y - yi; auto W = [&](int i, int n) { return wrap ? (i % n + n) % n : i < 0 ? 0 : i >= n ? n - 1 : i; }; int x0 = W(xi, T.w), x1 = W(xi + 1, T.w), y0 = W(yi, T.h), y1 = W(yi + 1, T.h);
    const uint8_t *p0 = &T.d[(y0 * T.w + x0) * 4], *p1 = &T.d[(y0 * T.w + x1) * 4], *p2 = &T.d[(y1 * T.w + x0) * 4], *p3 = &T.d[(y1 * T.w + x1) * 4]; for (int c = 0; c < 3; c++) o[c] = (LUT[p0[c]] * (1 - fx) + LUT[p1[c]] * fx) * (1 - fy) + (LUT[p2[c]] * (1 - fx) + LUT[p3[c]] * fx) * fy; o[3] = ((p0[3] * (1 - fx) + p1[3] * fx) * (1 - fy) + (p2[3] * (1 - fx) + p3[3] * fx) * fy) / 255.f; }
struct IX { f IT[9]; V avg; f emi; };
struct Hit { V p, n, ng, po, no; f u, v, cv, t, ud; int id; bool has; };
struct Surf { V base, n, emi; f spec, gloss, metal; f a; };
struct Ctx { const Inst* I; IX* X; RTCScene top; const Frame* F; f pix; };
static inline bool trace(const Ctx& C, V o, V d, f tmax, unsigned mask, bool coh, Hit& h) {
    alignas(16) RTCRayHit r; r.ray.org_x = o.x; r.ray.org_y = o.y; r.ray.org_z = o.z; r.ray.dir_x = d.x; r.ray.dir_y = d.y; r.ray.dir_z = d.z; r.ray.tnear = 1e-4f; r.ray.tfar = tmax; r.ray.mask = mask; r.ray.flags = 0; r.ray.time = 0; r.hit.geomID = RTC_INVALID_GEOMETRY_ID; r.hit.instID[0] = RTC_INVALID_GEOMETRY_ID;
    RTCIntersectArguments a; rtcInitIntersectArguments(&a); a.flags = coh ? RTC_RAY_QUERY_FLAG_COHERENT : RTC_RAY_QUERY_FLAG_INCOHERENT; rtcIntersect1(C.top, &r, &a); if (r.hit.geomID == RTC_INVALID_GEOMETRY_ID) return false;
    h.id = r.hit.instID[0]; h.t = r.ray.tfar; h.p = o + d * h.t; const Mesh& m = *ME[C.I[h.id].mesh]; const uint32_t* q = &m.F[r.hit.primID * 3]; f u = r.hit.u, v = r.hit.v, w = 1 - u - v; h.no = m.N[q[0]] * w + m.N[q[1]] * u + m.N[q[2]] * v; h.po = m.vb[q[0]] * w + m.vb[q[1]] * u + m.vb[q[2]] * v; h.cv = m.cv.empty() ? 0 : m.cv[q[0]] * w + m.cv[q[1]] * u + m.cv[q[2]] * v; h.has = !m.uv.empty(); if (h.has) { h.u = m.uv[q[0] * 2] * w + m.uv[q[1] * 2] * u + m.uv[q[2] * 2] * v; h.v = m.uv[q[0] * 2 + 1] * w + m.uv[q[1] * 2 + 1] * u + m.uv[q[2] * 2 + 1] * v; if (C.I[h.id].flags & UVTEX) { const f* W = C.I[h.id].M; V a = m.vb[q[1]] - m.vb[q[0]], b = m.vb[q[2]] - m.vb[q[0]]; auto tw = [&](V k) { return v3(W[0] * k.x + W[1] * k.y + W[2] * k.z, W[4] * k.x + W[5] * k.y + W[6] * k.z, W[8] * k.x + W[9] * k.y + W[10] * k.z); }; V cr = cross(tw(a), tw(b)); f ar = sqrtf(dot(cr, cr)) + 1e-12f; f u1 = m.uv[q[1] * 2] - m.uv[q[0] * 2], v1 = m.uv[q[1] * 2 + 1] - m.uv[q[0] * 2 + 1], u2_ = m.uv[q[2] * 2] - m.uv[q[0] * 2], v2 = m.uv[q[2] * 2 + 1] - m.uv[q[0] * 2 + 1]; h.ud = sqrtf(fabsf(u1 * v2 - u2_ * v1) / ar); } else h.ud = 0; } else h.u = h.v = h.ud = 0;
    const f* T = C.X[h.id].IT; auto tn = [&](V n) { return nrm(v3(T[0] * n.x + T[1] * n.y + T[2] * n.z, T[3] * n.x + T[4] * n.y + T[5] * n.z, T[6] * n.x + T[7] * n.y + T[8] * n.z)); }; h.n = tn(h.no); h.ng = tn(v3(r.hit.Ng_x, r.hit.Ng_y, r.hit.Ng_z)); if (dot(h.ng, d) > 0) h.ng = h.ng * -1.f; if (dot(h.n, h.ng) < 0) { h.n = h.n * -1.f; } return true; }
static inline bool occl(const Ctx& C, V o, V d, f tmax) { alignas(16) RTCRay r; r.org_x = o.x; r.org_y = o.y; r.org_z = o.z; r.dir_x = d.x; r.dir_y = d.y; r.dir_z = d.z; r.tnear = 1e-3f; r.tfar = tmax; r.mask = 2; r.flags = 0; r.time = 0; rtcOccluded1(C.top, &r); return r.tfar < 0; }
static inline V env(const Frame& F, V d) { return d.y > 0 ? mix(F.amb1, F.amb0, powf(d.y, .6f)) : mix(F.amb1, F.amb2, powf(-d.y, .5f)); }
static inline f gobo(const f* S, V p, f hk = 1.f) {  // light that falls through the gaps between ceiling boards
    V l = v3(S[2], S[3], S[4]); f k = (S[1] - p.y) / l.y; if (k < 0) return 1; f qx = p.x + l.x * k, qz = p.z + l.z * k; f z = qz / S[5]; int i = (int)floorf(z); f a = fabsf(z - i - .5f) * S[5], soft = .05f + .012f * k; f hole = 0; if (S[11] > 0) { f kk = (S[1] - 15.f) / l.y, hx = qx - l.x * kk, hz = qz - l.z * kk, r = sqrtf(hx * hx + hz * hz); hole = 1 - sstep(S[11] * .86f, S[11] * 1.10f, r); if (hole >= 1) return S[15] * hk; } f g = 1 - sstep(S[6] - soft, S[6] + soft, a); if (g <= 0) return hole * S[15] * hk; f run = vn(v3(qx * S[12], i * 5.7f, .5f)); return std::max(hole * S[15] * hk, g * sstep(.42f, .56f, run) * (h3(i, 3, 9) > .25f ? 1.f : .0f)); }
static void shade(const Ctx& C, const Hit& h, V rd, Surf& s) {
    const Inst& I = C.I[h.id]; const f* M = MT[I.kind]; V P = h.po * v3(I.ts[0], I.ts[1], I.ts[2]); V c = v3(I.col[0], I.col[1], I.col[2]); V n = h.n; s.a = 1; f ax = fabsf(h.no.x), ay = fabsf(h.no.y), az = fabsf(h.no.z); f u, v; V tu, tv; const f* W = I.M;
    bool uvm = M[12] > .5f && h.has; if (uvm) { u = h.u; v = h.v; tu = v3(0, 1, 0); tv = nrm(cross(n, tu)); tu = cross(tv, n); }
    else if (ay >= ax && ay >= az) { u = P.x; v = P.z; tu = v3(W[0], W[4], W[8]); tv = v3(W[2], W[6], W[10]); } else if (ax >= az) { u = P.z; v = P.y; tu = v3(W[2], W[6], W[10]); tv = v3(W[1], W[5], W[9]); } else { u = P.x; v = P.y; tu = v3(W[0], W[4], W[8]); tv = v3(W[1], W[5], W[9]); }
    int pat = (int)I.par[1]; V c2 = v3(I.col2[0], I.col2[1], I.col2[2]);
    if (pat == 1) { f a = h.u; f w = fr(a * I.par[2] + I.seed * .37f); f k = a < .13f || a > .80f && a < .90f || a > .955f ? 1.f : (w < .42f && a > .2f ? 1.f : 0.f); c = mix(c, c2, k); }
    else if (pat == 2) { f k = I.par[2]; f a = fr(u * k), b = fr(v * k); f w = (a < .46f ? .5f : 0) + (b < .46f ? .5f : 0); c = mix(c, c2, w * .85f); if (fabsf(a - .75f) < .035f || fabsf(b - .75f) < .035f) c = mix(c, v3(.75f, .12f, .10f), .7f); }
    else if (pat == 3) { f k = I.par[2]; f row = floorf(v * k); f a = fr(u * k + .5f * fmodf(fabsf(row), 2.f)) - .5f, b = fr(v * k) - .5f; if (a * a + b * b < .055f) c = c2; }
    else if (pat == 4) { f k = I.par[2]; if (((int)floorf(u * k) + (int)floorf(v * k)) & 1) c = c2; }
    else if (pat == 5) { if (fr(P.y * I.par[2] + I.par[3]) < .5f) c = c2; }
    f ft = h.t * C.pix / clamp(fabsf(dot(h.n, rd)), .30f, 1.f); if (I.tex >= 0) { f o[4]; const Tex& T = TX[I.tex];
        if (I.flags & FACE) { if (h.no.z < -.12f) { tex(T, h.po.x / 1.06f + .5f, .52f - h.po.y / 1.06f, false, o); c = mix(c, v3(o[0], o[1], o[2]), o[3]); } }
        else if (I.flags & UVTEX) { tex(T, h.u * (I.par[2] ? I.par[2] : 1), h.v * (I.par[3] ? I.par[3] : 1), I.par[2] != 0, o, log2f(ft * h.ud * sqrtf((f)T.w * T.h) * (I.par[2] ? sqrtf(I.par[2] * I.par[3]) : 1) + 1e-9f)); s.a = o[3]; c = c * v3(o[0], o[1], o[2]); }
        else if (I.flags & PLANAR) { tex(T, u * I.par[2], -v * I.par[3], true, o, log2f(ft * I.par[2] * T.w + 1e-9f)); c = mix(c, v3(o[0], o[1], o[2]), o[3]); } }
    f lod = -10; if (M[0] >= 0) { const Det& D = DE[(int)M[0]]; f ts = uvm ? 1.f : 1.f; f foot = h.t * C.pix / clamp(fabsf(dot(h.n, rd)), .15f, 1.f); lod = log2f(foot * M[1] * D.n * ts + 1e-9f); f o[4]; f sd = I.seed; det(D, u * M[1] + sd * .618f, v * M[2] + sd * .271f, lod, o); c = c * (1 + M[3] * (o[0] - .5f) * 2); if (M[4] > 0) { n = nrm(n - (nrm(tu) * o[1] + nrm(tv) * o[2]) * M[4]); if (dot(n, rd) > -.02f) n = h.n; } }
    if (M[5] > 0) { f g = fbm(P * M[6] + v3(I.seed * 3.1f, I.seed * 1.7f, I.seed * 5.3f)); c = c * (1 - M[5] * .5f + M[5] * (g - .5f) * 2.6f + M[5] * .35f); }
    c = c * clamp(1 + M[7] * h.cv, .25f, 1.6f); s.base = v3(clamp(c.x, 0, .95f), clamp(c.y, 0, .95f), clamp(c.z, 0, .95f)); s.n = n; s.emi = c * I.par[0]; s.spec = M[8]; s.gloss = M[9]; s.metal = M[10]; }
static inline V lights(const Ctx& C, V p, V ng, V n, V rd, const uint32_t* rnd, f spec, f gloss, V& sp, bool cheap) {
    const Frame& F = *C.F; V E = v3(0, 0, 0); int best = -1; f bl = 0; V be, bd; f bt = 0;
    for (int i = 0; i < F.nl; i++) { const f* L = F.li[i]; V d; f t, k; V col = v3(L[4], L[5], L[6]); f j1 = ((rnd[i & 3] >> 3) & 1023) / 1023.f - .5f, j2 = ((rnd[i & 3] >> 13) & 1023) / 1023.f - .5f, j3 = ((rnd[(i + 1) & 3] >> 5) & 1023) / 1023.f - .5f;
        if (L[0] == 1) { d = nrm(v3(L[1], L[2], L[3]) + v3(j1, j2, j3) * (2 * L[7])); t = 1e4f; k = 1; } else { V q = v3(L[1], L[2], L[3]) + v3(j1, j2, j3) * (2 * L[7]) - p; f d2 = dot(q, q); t = sqrtf(d2); d = q * (1 / t); k = 1 / (d2 + L[12]); if (L[0] == 2) k *= sstep(L[11], L[13], -dot(d, v3(L[8], L[9], L[10]))); }
        f nl = dot(n, d); if (nl <= 0 || dot(ng, d) <= 0 || k <= 0) continue; if (L[14] > 0) { k *= gobo(F.shaft, p); if (k <= 1e-4f) continue; } V e = col * (k * nl); f lum = e.x + e.y + e.z; if (lum < .010f) continue;
        if (cheap) { if (lum > bl) { if (best >= 0) E = E + be * .4f; best = i; bl = lum; be = e; bd = d; bt = t; } else E = E + e * .4f; continue; }
        if (L[15] == 0 && occl(C, p + ng * .004f, d, t - .02f)) continue; E = E + e; if (spec > 0) { V hv = nrm(d - rd); f sn = clamp(dot(n, hv), 0, 1); sp = sp + col * (k * spec * powf(sn, gloss) * sstep(0, .2f, nl)); } }
    if (cheap && best >= 0) { if (F.li[best][15] != 0 || !occl(C, p + ng * .004f, bd, bt - .02f)) E = E + be; } return E; }
extern "C" void rt_render(const Inst* I, int n, const Frame* F, int W, int H, int spp, uint8_t* out, f* depth) {
    std::vector<IX> X(n); RTCScene top = rtcNewScene(dev); rtcSetSceneBuildQuality(top, RTC_BUILD_QUALITY_MEDIUM);
    for (int i = 0; i < n; i++) { const f* M = I[i].M; f a = M[0], b = M[1], c = M[2], d = M[4], e = M[5], g = M[6], h = M[8], k = M[9], l = M[10]; f D = a * (e * l - g * k) - b * (d * l - g * h) + c * (d * k - e * h); f q = fabsf(D) > 1e-20f ? 1 / D : 0; f* T = X[i].IT; T[0] = (e * l - g * k) * q; T[1] = (g * h - d * l) * q; T[2] = (d * k - e * h) * q; T[3] = (c * k - b * l) * q; T[4] = (a * l - c * h) * q; T[5] = (b * h - a * k) * q; T[6] = (b * g - c * e) * q; T[7] = (c * d - a * g) * q; T[8] = (a * e - b * d) * q;
        V col = v3(I[i].col[0], I[i].col[1], I[i].col[2]); if ((int)I[i].par[1]) col = mix(col, v3(I[i].col2[0], I[i].col2[1], I[i].col2[2]), .4f); if (I[i].tex >= 0 && !(I[i].flags & FACE)) col = (I[i].flags & UVTEX) ? col * TX[I[i].tex].avg : TX[I[i].tex].avg; X[i].avg = col; X[i].emi = I[i].par[0]; if (q == 0) continue;
        RTCGeometry G = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_INSTANCE); rtcSetGeometryInstancedScene(G, ME[I[i].mesh]->sc); rtcSetGeometryTransform(G, 0, RTC_FORMAT_FLOAT3X4_ROW_MAJOR, M); unsigned mk = ((I[i].flags & NOCAM) ? 0 : 1) | ((I[i].flags & NOSHADOW) ? 0 : 2) | ((I[i].flags & NOGI) ? 0 : 4); rtcSetGeometryMask(G, mk); rtcCommitGeometry(G); rtcAttachGeometryByID(top, G, i); rtcReleaseGeometry(G); }
    rtcCommitScene(top); Ctx C{I, X.data(), top, F, 2 * F->tany / H};
    std::vector<V> D(W * H), A(W * H), Q(W * H), Nn(W * H), Pp(W * H), Gn(W * H); std::vector<f> Z(W * H), Lm(W * H); std::vector<int> Id(W * H); std::vector<uint8_t> E(W * H, 0); const f* S = F->shaft; static const f JX[4] = {.125f, .625f, .375f, .875f}, JY[4] = {.375f, .125f, .875f, .625f};
    struct Sm { V col, al, n, p, gn; f z; int id; };
    auto sample = [&](int x, int y, f jx, f jy, uint32_t seed, Sm& o_) { f px = ((x + jx) / W * 2 - 1) * F->tanx, py = (1 - (y + jy) / H * 2) * F->tany; V d = nrm(F->d + F->r * px + F->u * py), o = F->o; Hit h; Surf q; bool ok = false; f base_t = 0; uint32_t rn[4]; rn[0] = hs(seed + (uint32_t)F->pad[0] * 2654435761u); for (int k = 1; k < 4; k++) rn[k] = hs(rn[k - 1] + 0x85ebca6bu);
        for (int k = 0; k < 5; k++) { ok = trace(C, o, d, 1e4f, 1, true, h); if (!ok) break; h.t += base_t; shade(C, h, d, q); if ((I[h.id].flags & ALPHA) && q.a < .5f) { base_t = h.t; o = h.p + d * .003f; ok = false; continue; } break; }
        V col, al = v3(0, 0, 0); f t = ok ? h.t : 400.f; o_.id = ok ? h.id : -1; o_.n = ok ? h.n : d * -1.f; o_.p = h.p; o_.gn = ok ? h.ng : d * -1.f; o_.z = t;
        if (!ok) col = env(*F, d); else { V sp = v3(0, 0, 0); V e = lights(C, h.p, h.ng, q.n, d, rn, q.spec, q.gloss, sp, false); f fk = .35f + .65f * clamp(-dot(q.n, d), 0, 1); al = q.base; col = q.base * (e + F->fill * fk) + sp + q.emi; if (q.metal > 0) { V rf = d - q.n * (2 * dot(d, q.n)); col = col + q.base * env(*F, rf) * (q.metal * 1.6f); } }
        f fog = 0; if (F->fogk > 0) { f mid = ok ? .5f * (F->o.y + h.p.y) : F->o.y + d.y * 60; fog = clamp(1 - expf(-t * F->fogk * expf(-(mid - F->fogy) * F->fogh)), 0, 1); }
        V add = F->fogc * fog;
        o_.col = col * (1 - fog) + add; o_.al = al * (1 - fog); };
#pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < H; y++) { _MM_SET_FLUSH_ZERO_MODE(_MM_FLUSH_ZERO_ON); for (int x = 0; x < W; x++) { Sm m; int i = y * W + x; sample(x, y, .5f, .5f, x + y * 7919u, m); D[i] = m.col; A[i] = m.al; Nn[i] = m.n; Pp[i] = m.p; Gn[i] = m.gn; Z[i] = m.z; Id[i] = m.id; V c = (m.col + m.al * .22f) * F->expo; f l = .25f * c.x + .6f * c.y + .15f * c.z; Lm[i] = powf(l / (l + .35f), .6f); } }
    // where neighbours differ in object, angle or brightness: take more samples there
#pragma omp parallel for schedule(static)
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { int i = y * W + x; bool e = false; for (int k = 0; k < 4 && !e; k++) { int xx = x + (k == 0) - (k == 1), yy = y + (k == 2) - (k == 3); if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue; int j = yy * W + xx; e = Id[i] != Id[j] || dot(Nn[i], Nn[j]) < .90f || fabsf(Lm[i] - Lm[j]) > .045f; } E[i] = e; }
#pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < H; y++) { _MM_SET_FLUSH_ZERO_MODE(_MM_FLUSH_ZERO_ON); for (int x = 0; x < W; x++) { int i = y * W + x; if (!E[i]) continue; V d = D[i] * .5f, a = A[i] * .5f; f w = .5f; for (int s = 0; s < spp; s++) { Sm m; sample(x, y, JX[s & 3], JY[s & 3], x + y * 7919u + (s + 1) * 0x9E3779B9u, m); f k = 1.f / (1 + .25f * (m.col.x + m.col.y + m.col.z)); d = d + m.col * k; a = a + m.al * k; w += k; } D[i] = d * (1 / w); A[i] = a * (1 / w); } }
    // one bounce of light, at half size, then cleaned
    int w2 = (W + 1) / 2, h2 = (H + 1) / 2; std::vector<V> G(w2 * h2), B(w2 * h2), n2(w2 * h2); std::vector<f> z2(w2 * h2);
#pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < h2; y++) { _MM_SET_FLUSH_ZERO_MODE(_MM_FLUSH_ZERO_ON); for (int x = 0; x < w2; x++) { int i = std::min(H - 1, y * 2) * W + std::min(W - 1, x * 2), o = y * w2 + x; n2[o] = Nn[i]; z2[o] = Z[i]; if (Id[i] < 0) { G[o] = v3(0, 0, 0); continue; } V n = Nn[i], ng = Gn[i], p = Pp[i]; uint32_t r0 = hs(x + y * 7919u + 77u + (uint32_t)F->pad[0] * 40503u); V acc = v3(0, 0, 0); const int GS = F->pad[1] > 0 ? (int)F->pad[1] : 2; V tt = nrm(fabsf(n.x) > .6f ? cross(n, v3(0, 1, 0)) : cross(n, v3(1, 0, 0))), bb = cross(n, tt);
        for (int s = 0; s < GS; s++) { f a1 = fr((r0 & 0xffff) / 65536.f + (s + .5f) / GS), a2 = fr((r0 >> 16) / 65536.f + s * .61803f); f rr = sqrtf(a1), th = 6.2831853f * a2; V gd = nrm(tt * (rr * cosf(th)) + bb * (rr * sinf(th)) + n * sqrtf(1 - a1)); Hit g; V gi; uint32_t rn[4] = {hs(r0 + s), hs(r0 + s + 9), hs(r0 + s + 19), hs(r0 + s + 29)};
            if (dot(gd, ng) <= 0) gi = F->bounce; else if (!trace(C, p + ng * .004f, gd, 1e4f, 4, false, g)) gi = env(*F, gd); else { V sp2 = v3(0, 0, 0); V e2 = lights(C, g.p, g.ng, g.n, gd, rn, 0, 1, sp2, true) + F->bounce; const V& av = X[g.id].avg; gi = av * e2 + av * X[g.id].emi; } gi = v3(std::min(gi.x, 3.f), std::min(gi.y, 3.f), std::min(gi.z, 3.f)); acc = acc + gi; } G[o] = acc * (1.f / GS); } }
    rtcReleaseScene(top); static const f K[3] = {.375f, .25f, .0625f};
    for (int it = 0; it < 5; it++) { int st = 1 << it;
#pragma omp parallel for schedule(static)
        for (int y = 0; y < h2; y++) for (int x = 0; x < w2; x++) { int i = y * w2 + x; V s = v3(0, 0, 0); f w = 0; f z = z2[i]; V nn = n2[i]; f iz = 1.f / (z * .008f * st + .02f);
            for (int dy = -2; dy <= 2; dy++) { int yy = y + dy * st; if (yy < 0 || yy >= h2) continue; for (int dx = -2; dx <= 2; dx++) { int xx = x + dx * st; if (xx < 0 || xx >= w2) continue; int j = yy * w2 + xx; f dn = dot(nn, n2[j]); if (dn < .5f) continue; dn *= dn; dn *= dn; dn *= dn; f dz = fabsf(z2[j] - z) * iz; f k = K[abs(dx)] * K[abs(dy)] * dn / (1 + dz * dz); s = s + G[j] * k; w += k; } } B[i] = w > 0 ? s * (1 / w) : G[i]; }
        std::swap(B, G); }
#pragma omp parallel for schedule(static)
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { int i = y * W + x; f fx = x * .5f, fy = y * .5f; int x0 = (int)fx, y0 = (int)fy; fx -= x0; fy -= y0; V s = v3(0, 0, 0); f w = 1e-6f; for (int k = 0; k < 4; k++) { int xx = std::min(w2 - 1, x0 + (k & 1)), yy = std::min(h2 - 1, y0 + (k >> 1)), j = yy * w2 + xx; f dn = std::max(0.f, dot(Nn[i], n2[j])); dn *= dn; dn *= dn; f dz = fabsf(z2[j] - Z[i]) / (Z[i] * .012f + .02f); f q = ((k & 1) ? fx : 1 - fx) * ((k >> 1) ? fy : 1 - fy) + .02f; q *= (dn + .002f) / (1 + dz * dz); s = s + G[j] * q; w += q; } Q[i] = s * (1 / w); }
    std::vector<f> SH; if (S[0] > 0) { std::vector<f> s1(w2 * h2), s2(w2 * h2);   // light beams: half size, then smoothed along equal depth
#pragma omp parallel for schedule(dynamic, 4)
        for (int y = 0; y < h2; y++) for (int x = 0; x < w2; x++) { f px = ((x * 2 + 1.f) / W * 2 - 1) * F->tanx, py = (1 - (y * 2 + 1.f) / H * 2) * F->tany; V d = nrm(F->d + F->r * px + F->u * py); f t = z2[y * w2 + x], tm = std::min(t, S[13]); int ns = (int)S[14]; f dt = tm / ns, j = fr(52.9829189f * fr(.06711056f * (x + 5.588238f * F->pad[0]) + .00583715f * (y + 5.588238f * F->pad[0]))); f acc = 0; for (int k = 0; k < ns; k++) { V p = F->o + d * ((k + j) * dt); if (p.y < S[1]) acc += gobo(S, p, .20f) * expf(-(k + j) * dt * .012f); } f ph = .55f + .45f * powf(clamp(dot(d, v3(S[2], S[3], S[4])) * .5f + .5f, 0, 1), 2.f); s1[y * w2 + x] = acc * dt * S[7] * ph; }
        for (int it = 0; it < 4; it++) { int st = 1 << it;
#pragma omp parallel for schedule(static)
            for (int y = 0; y < h2; y++) for (int x = 0; x < w2; x++) { f z = std::min(z2[y * w2 + x], S[13]), iz = 1.f / (z * .10f + .5f), q = 0, w = 0; for (int dy = -1; dy <= 1; dy++) { int yy = y + dy * st; if (yy < 0 || yy >= h2) continue; for (int dx = -1; dx <= 1; dx++) { int xx = x + dx * st; if (xx < 0 || xx >= w2) continue; f dz = (std::min(z2[yy * w2 + xx], S[13]) - z) * iz; f k = (dx ? .5f : 1.f) * (dy ? .5f : 1.f) / (1 + dz * dz * 4); q += s1[yy * w2 + xx] * k; w += k; } } s2[y * w2 + x] = q / w; }
            std::swap(s1, s2); }
        SH.swap(s1); }
#pragma omp parallel for schedule(static)
    for (int i = 0; i < W * H; i++) { V c = D[i] + A[i] * Q[i]; if (S[0] > 0) { int x = i % W, y = i / W; f fx = std::max(0.f, x * .5f - .25f), fy = std::max(0.f, y * .5f - .25f); int x0 = (int)fx, y0 = (int)fy, x1 = std::min(w2 - 1, x0 + 1), y1 = std::min(h2 - 1, y0 + 1); fx -= x0; fy -= y0; f zz = std::min(Z[i], S[13]), sm = 0, sw = 1e-6f; int xs[2] = {x0, x1}, ys[2] = {y0, y1}; for (int k = 0; k < 4; k++) { int j = ys[k >> 1] * w2 + xs[k & 1]; f dz = (std::min(z2[j], S[13]) - zz) / (zz * .05f + .2f); f w = (((k & 1) ? fx : 1 - fx) * ((k >> 1) ? fy : 1 - fy) + .01f) / (1 + dz * dz); sm += SH[j] * w; sw += w; } c = c + v3(S[8], S[9], S[10]) * (sm / sw); } c = c * F->expo; auto T = [](f x) { x = x < 0 ? 0 : x; return clamp((x * (2.51f * x + .03f)) / (x * (2.43f * x + .59f) + .14f), 0, 1); }; f lm = .2126f * c.x + .7152f * c.y + .0722f * c.z; c = mix(v3(lm, lm, lm), c, F->sat); c = v3(T(c.x), T(c.y), T(c.z)); auto G = [](f x) { return x <= .0031308f ? 12.92f * x : 1.055f * powf(x, 1 / 2.4f) - .055f; }; out[i * 3] = (uint8_t)(G(c.z) * 255 + .5f); out[i * 3 + 1] = (uint8_t)(G(c.y) * 255 + .5f); out[i * 3 + 2] = (uint8_t)(G(c.x) * 255 + .5f); if (depth) depth[i] = Z[i]; }
}
