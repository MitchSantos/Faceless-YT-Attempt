# Os Girassóis, episode 1: "Meio-dia" / "Noon"

Model: Kling 4.5 Preview, Draft mode, 9:16. The app takes one start frame per shot: use `docs/survival/episodes/ep01_frames/shotN_start.jpg`
(shot 4 starts from the last frame of shot 3). Caio is candidate B (`docs/survival/caio/`). The city is never named and shows no readable signs, flags
or landmarks, so the same video works in any language. Nobody speaks on camera: the story is narration.

Character line (paste into every prompt): "Caio, a strong athletic 24-year-old man with short dark curly hair
and light stubble, olive green bomber jacket open over a white T-shirt, dark jeans, plain grey courier backpack."
Style line (paste at the end of every prompt): "Realistic, cinematic, 35mm film look, natural light, handheld
camera, muted colours. No text, no logos, no blood."

| # | Seconds | Start from | Prompt |
|---|---|---|---|
| 1 | 5 | reference | High wide shot of a packed city square at noon under harsh sun, a fountain in the middle, a flower stall with sunflowers at the edge. Caio walks through the crowd toward the camera, checking his phone. Slow push-in. |
| 2 | 5 | reference (new scene) | Medium shot by the fountain. A man in an office shirt stops walking, slowly tilts his face up to the sun and holds completely still, eyes wide open, not blinking. People pass around him without noticing. Static camera. |
| 3 | 6 | reference (new scene) | Wide shot of the square. One after another, dozens of people stop and turn their faces up to the sun, until the whole crowd stands frozen, faces up. Caio, in the middle, is the only one moving; he turns around slowly, confused. Slow orbit. |
| 4 | 7 | last frame of 3 | All the frozen faces snap toward Caio at once. One man sprints at him. Caio turns and runs; the camera follows him handheld through the crowd, past the flower stall with sunflowers. |
| 5 | 8 | start frame (new scene) | From inside the metro station at the bottom of the stairs: Caio runs down the stairs toward the camera, looking back over his shoulder. Behind him the ceiling lights go out one by one, from the top down, until the stairway is dark. He reaches the bottom, stops, bends over to catch his breath. Static camera. |
| 6 | 8 | reference (new scene) | From the dark at the bottom of the stairs, looking up: a crowd of figures stands motionless on the steps, exactly at the line where the sunlight ends, faces lit, none stepping into the shadow. Caio's dark silhouette in the foreground, looking up at them. Very slow push-in. |

Total about 39 s, plus a 2 s hold on the last image. Shots 3 and 4 are chained (last frame); the rest are cuts.

Narration, English (85 words): "At noon, the square was full. At 12:01, a man by the fountain turned his face
up to the sun and did not look away. Then a woman. Then forty people. Caio was halfway across when the first
one ran at him. He did not fight. He ran: past the flower stall, down the metro stairs, as the lights below
went out one by one. He stopped in the dark, out of breath. Behind him, on the stairs, they stood in the
last strip of sunlight. They stopped where the light stopped. He would spend the night working out why."

Narração, português: "Ao meio-dia, a praça estava cheia. Às 12:01, um homem perto da fonte virou o rosto
para o sol e não desviou mais. Depois uma mulher. Depois quarenta pessoas. Caio estava no meio da praça
quando o primeiro correu na direção dele. Ele não lutou. Correu: passou pela banca de flores, desceu a
escada do metrô, enquanto as luzes lá embaixo se apagavam uma a uma. Parou no escuro, sem fôlego. Atrás
dele, na escada, eles ficaram na última faixa de sol. Pararam onde a luz parava. Ele ia passar a noite
tentando entender por quê."

Planted detail: the sunflowers at the stall (shots 1 and 4). Open end: why did they stop?

## Log
- Dec 19: shot 1 generated twice in Kling 4.5 Draft (480x848, 24 fps, 5 s, with sound). Take A (old-town square,
  ends on Caio looking up into the camera) is chosen as the real Caio: `docs/survival/caio/caio_kling_ref.jpg`.
  The two takes show two different men from the same description, so words alone do not hold the face.
- Downloads carry an "AI" badge and a "KlingAI 4.5 Preview" watermark: need the watermark-free download.
- Plan change: shot 3 starts from the last frame of take A (he looks up, camera pulls back, everyone has stopped).
