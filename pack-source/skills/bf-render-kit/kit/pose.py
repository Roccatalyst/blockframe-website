"""Two people touching: poses where one holds the other."""
from acts import *
def cradle(sc, t, Mm, big='Max', small='Pip', c=(.05, 2.26, -1.16), a=(.88, .46, .05), f=(.12, .40, -.90), pit=.80, yaw=.42, exM='determined', exL='happy', say=None, sayL=None, hl=(-.05, .10, -.45), hm=(.10, .04, .10), neck=(1.22, 3.98, -.42), rest=(.75, 2.35, -1.95), legs=.16, off=(0, 0, 0), **k):
    """small person lies in the arms of the big one"""
    a = nz(a); f = np.asarray(f, float); f = nz(f - a * np.dot(f, a)); ft = np.array(c, float) + off - a * 2.22; ML = Mm @ frame(ft, a, f); W = lambda p: (Mm @ np.append(p, 1))[:3]
    per(sc, big, Mm, exM, t=t, say=say, la=(pit, -.06, -yaw), ra=(pit, -.06, yaw), head=hm, tor=(-.05, 0, 0), **k)
    per(sc, small, ML, exL, t=t, say=sayL, aimL=W(neck), aimR=W(rest), ll=(legs + .05 * sin(t * 3), 0, 0), rl=(legs * .4 + .05 * sin(t * 3 + 1), 0, 0), head=hl, foot=True, idle=.6); return ML
