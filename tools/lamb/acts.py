"""The little stage directions every Little Lamb episode uses: put somebody there, cut to a place, nod, hop."""
ZERO = dict(kneel=0.0, lean=0.0, lie=0.0, arms="down", head=(0, 0, 0), joy=0.0, sad=0.0, eyes=0.0, proud=0.0, wave=0.0, walk=None)


def arm(d, ch):
    """`arms` sets both; a single armL or armR wins over it."""
    a = ch.get("arms", d.pop("arms", "down"))
    q = dict(d, **ch)
    q.pop("arms", None)
    return dict(q, armL=ch.get("armL", a), armR=ch.get("armR", a))


def who(t, n, x, y, face=0.0, s=0.92, **ch):
    return [(t, n, arm(dict(ZERO, x=x, y=y, z=0.0, s=s, face=face), ch), 0.04)]


def thing(t, n, x, y, rz=0.0, s=1.0, z=0.0, **ch):
    return [(t, n, {**dict(vis=1.0, x=x, y=y, z=z, rz=rz, rx=0.0, ry=0.0, s=s, sz=1.0, hold=None), **ch}, 0.04)]


def held(t, n, hand, x=0.0, y=-0.03, z=0.0, s=1.0, **ch):
    """In somebody's hand ("ruth.R"), or worn ("ruth.robe")."""
    return thing(t, n, x, y, ch.pop("rz", 0.0), s, z, hold=hand, **ch)


def pip(t, x, y, face=0.0, s=0.62, **ch):
    return [(t, "pip", dict(dict(s=s, x=x, y=y, z=0.0, face=face, look=0.0), **ch), 0.04)]


def shake(t, n, k=6, a=0.30, dt=0.13):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(0.03, 0, a if i % 2 == 0 else -a)), dt) for i in range(k)] + [(f"{t}+{dt * k:.2f}", n, dict(head=(0, 0, 0)), dt)]


def nod(t, n, k=6, a=0.20, dt=0.12):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(a if i % 2 == 0 else -0.05, 0, 0)), dt) for i in range(k)]


def hop(t, n, k=4, h=0.10, dt=0.16, z=0.0):
    return [(f"{t}+{dt * i:.2f}", n, dict(z=z + (h if i % 2 == 0 else 0.0)), dt) for i in range(2 * k)]


def run(t, n, x0, y0, x1, y1, d, h=0.10, dt=0.17):
    """From one spot to the other in d seconds, bouncing."""
    return [(t, n, dict(x=x0, y=y0), 0.04), (f"{t}+0.05", n, dict(x=x1, y=y1), d)] + [(f"{t}+{0.06 + dt * i:.2f}", n, dict(z=h if i % 2 == 0 else 0.0), dt) for i in range(2 * int(d / dt / 2) + 2)]


def each_of(names, fn):
    return [k for i, n in enumerate(names) for k in fn(i, n)]


def places(SETS, WHO, THINGS):
    """place(t, "home", "tom", things=("bed",)): cut there; everybody and everything that is not named goes."""
    every = {n for v in SETS.values() for n in v} | set(THINGS)

    def place(t, where, *people, things=()):
        up = set(SETS[where]) | set(things)
        assert not (up - every) and not (set(people) - set(WHO)), (up - every, set(people) - set(WHO))
        return [(t, n, dict(vis=1.0 if n in up else 0.0), 0.04) for n in sorted(every)] + [(t, n, dict(s=0.0), 0.04) for n in WHO if n not in people]
    return place
