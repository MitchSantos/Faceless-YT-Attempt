"""Design candidate character voices with ElevenLabs Voice Design and build a sampler per character.

  python3 tools/animation/design_voices.py            # all characters
  python3 tools/animation/design_voices.py pip moss   # some

Writes assets/voice_design/<who>_<n>.mp3, candidates.json (generated_voice_ids), and renders/voices_<who>.mp3
(candidates A, B, C separated by a ding). Pick one, then save it with save_voice() so it becomes permanent.
"""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/voice_design"
API = "https://api.elevenlabs.io/v1"
HDR = {"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy-injected"), "Content-Type": "application/json"}   # the network proxy injects the real key

BRIEFS = {
    "pip": ("Brazilian Portuguese cartoon character voice: a hyper-energetic young guy who sounds like a teenage cartoon hero, "
            "fast and loud, overconfident, playful, slightly nasal, São Paulo accent, clean studio recording",
            "Moss! Olha meu pet novo! O nome dele é Bop, e ele é super calmo. Confia em mim, mano, eu tenho um plano perfeito!"),
    "moss": ("Brazilian Portuguese cartoon character voice: a deadpan, sleepy, dry young guy, low energy, almost monotone, "
             "speaks slowly in very short sentences, subtle sarcasm, slightly raspy, Rio de Janeiro accent, clean studio recording",
             "É um Popper. ... Super calmo. ... Eu avisei. Eu sempre aviso. Ninguém escuta. Tá bom. Eu vou tirar um cochilo agora. Me acorda quando explodir."),
    "lumi": ("Brazilian Portuguese cartoon character voice: a petite adult woman with a bright, high, bubbly animated voice, "
             "cheeky and stubborn, blunt, speaks fast and clear, comedic timing, clean studio recording",
             "Pip, isso não vai dar certo. Eu tô falando! Ninguém me escuta porque eu sou pequena, mas eu tenho razão!"),
    "bento": ("Brazilian Portuguese cartoon character voice: a pompous, self-important middle-aged shopkeeper who thinks he is the mayor, "
              "booming theatrical speeches that deflate into tired sighs, comic, warm, a bit nasal, clean studio recording",
              "Atenção, cidadãos de Cubópolis! Como prefeito, digo, como comerciante muito importante: nova regra! Proibido estourar na praça! ... Ai. Regra cancelada."),
    "glitch": ("Brazilian Portuguese cartoon villain voice: calm, very polite, slightly synthetic and robotic, soft-spoken and precise, "
               "unsettling but friendly enough for kids, never shouting, clean studio recording",
               "Olá, Pip. Eu só quero ajudar. Uma cidade perfeita é uma cidade silenciosa. Sem cores. Sem barulho. Perfeita."),
}


def post(path: str, body: dict) -> dict:
    req = urllib.request.Request(f"{API}{path}", data=json.dumps(body).encode(), headers=HDR, method="POST")
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read())


def design(who: str) -> list[dict]:
    desc, text = BRIEFS[who]
    d = post("/text-to-voice/design", {"voice_description": desc, "model_id": "eleven_ttv_v3", "text": text, "guidance_scale": 5})
    out = []
    for n, p in enumerate(d["previews"]):
        f = OUT / f"{who}_{'ABC'[n]}.mp3"
        f.write_bytes(base64.b64decode(p["audio_base_64"]))
        out.append({"label": "ABC"[n], "generated_voice_id": p["generated_voice_id"], "file": str(f.relative_to(ROOT))})
    return out


def sampler(who: str, cands: list[dict]) -> Path:
    ding = ROOT / "assets/sfx/ding.wav"
    parts = []
    for c in cands:
        parts += [str(ROOT / c["file"]), str(ding)]
    out = ROOT / f"renders/voices_{who}.mp3"
    out.parent.mkdir(exist_ok=True)
    inputs = sum((["-i", p] for p in parts), [])
    filt = "".join(f"[{i}:a]aresample=44100,aformat=channel_layouts=mono[a{i}];" for i in range(len(parts)))
    filt += "".join(f"[a{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", filt, "-map", "[o]", "-b:a", "128k", str(out)], check=True)
    return out


def save_voice(who: str, generated_voice_id: str) -> str:
    """Make a chosen preview permanent in the account; returns the voice_id for series/voices.json."""
    d = post("/text-to-voice", {"voice_name": f"cubopolis-{who}", "voice_description": BRIEFS[who][0],
                                "generated_voice_id": generated_voice_id})
    return d["voice_id"]


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    who_list = sys.argv[1:] or list(BRIEFS)
    cj = OUT / "candidates.json"
    allc = json.loads(cj.read_text()) if cj.exists() else {}
    for who in who_list:
        allc[who] = design(who)
        cj.write_text(json.dumps(allc, indent=1, ensure_ascii=False))
        print(sampler(who, allc[who]))
