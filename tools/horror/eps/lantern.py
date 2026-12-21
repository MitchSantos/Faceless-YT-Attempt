"""Nightmare Minutes EP01: The Fourth Lantern. An original folklore-style story; no gore.
Story card: he walks home over a shrine path at night. Rule: never walk past a lantern that isn't lit. The fourth one is
dark and a woman in white stands past it. He obeys and turns back... and the third lantern has gone dark too."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import nstage  # noqa: E402

EP = dict(
    slug="lantern", look="cine", seed=5, torii=0.0, black_from="end-0.9",
    vo=dict(
        text=("If you ever reach a lantern that isn't lit... don't walk past it.\n"
              "That was my grandmother's one rule about the mountain path.\n"
              "Every night, the stone lanterns are burning. And nobody in the village will tell you who lights them.\n"
              "Last night I missed the last bus. So I took the path home.\n"
              "One lantern... Two... Three...\n"
              "The fourth one was dark.\n"
              "And just past it, a woman in white was standing on the path. With her head down.\n"
              "I didn't run. I did what my grandmother said. I turned around, and started back.\n"
              "And that's when I saw it.\n"
              "The third lantern... had gone dark too."),
        beats=["If you", "That was", "Every night", "Last night", "One lantern", "The fourth", "And just past",
               "I didn't run", "And that's when", "The third"],
        marks={"nobody": "nobody", "took": "took the path", "one": "One lantern", "two": "Two", "three": "Three",
               "dark": "dark.", "woman": "a woman", "head": "head down", "turned": "turned around",
               "saw": "saw it", "third": "third lantern", "gone": "gone dark"}),
    sound=dict(hush="m:dark-0.15", booms=["m:dark", "m:woman"], heart=("m:head", "m:gone-0.6"),
               silence=("m:gone-0.3", "m:gone+0.95"), sting="m:gone+0.95"),
    # stone lanterns up the right side of the path; the fourth is already out, the third goes out at the end
    lanterns=[dict(x=1.45, y=5.0), dict(x=1.45, y=11.0), dict(x=1.45, y=17.0, out="m:turned+0.3"),
              dict(x=1.45, y=23.0, out=-1.0), ],
    # (time, (x, y, z, yaw)): past the fourth lantern; then, once he has turned, at the third
    figure=[(0, (0.3, 26.5, 0.12, 0)), ("b1", None), ("m:dark-0.2", (0.3, 26.5, 0.12, 0)),
            ("m:turned+1.0", None), ("m:gone-0.3", (0.55, 16.2, 0.12, 180))],
    camera=[
        # the hook: the dead lantern, and somebody past it
        (0, (0.0, 18.9, 1.55), 9, -4, 30), ("b1", (0.0, 19.7, 1.55), 9, -3, 32),
        # grandmother's rule: the lit lanterns, low through the grass; then one flame
        ("b1", (-0.7, 1.2, 0.75), 11, 5, 26, "cut"), ("b2", (-0.6, 2.0, 0.85), 11, 4, 28),
        ("b2", (0.15, 8.9, 1.35), 32, -1, 34, "cut"), ("b3", (0.25, 9.2, 1.35), 32, -1, 38),
        # the gate, and in
        ("b3", (0.2, -5.6, 1.6), 0, 6, 24, "cut"), ("m:took", (0.2, -4.8, 1.6), 0, 5, 24), ("b4-0.1", (0.2, -2.2, 1.6), 0, 1, 24),
        # one, two, three
        ("b4-0.1", (0.0, 2.2, 1.6), 9, -4, 26, "cut"), ("b5-0.1", (0.0, 15.6, 1.6), 9, -4, 26),
        # the fourth
        ("b5-0.1", (0.0, 18.6, 1.6), 16, -6, 30, "cut"), ("b6", (0.0, 19.2, 1.6), 16, -5, 32),
        ("m:woman+0.5", (0.05, 19.3, 1.6), 2, -4, 36), ("b7", (0.1, 20.2, 1.6), 2, -4, 50),
        # turn around
        ("m:turned-0.2", (0.1, 20.0, 1.6), 3, -4, 40), ("m:turned+1.0", (0.0, 20.6, 1.6), 172, -7, 26),
        ("b8", (0.0, 20.1, 1.6), 168, -5, 26), ("m:gone-0.3", (0.0, 19.9, 1.6), 164, -4, 27),
        ("end", (0.0, 19.7, 1.6), 168, -3, 30)],
    torch=[(0, 1.0), ("b1", 0.0), ("b3", 1.0), ("m:head+0.2", "flicker"), ("m:head+0.8", 1.0), ("m:gone-0.55", "flicker"),
           ("m:gone-0.3", 0.0), ("m:gone+0.55", "flicker"), ("m:gone+0.95", 1.0)],
)

if __name__ == "__main__":
    nstage.main(EP)
