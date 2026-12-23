---
name: generate-local-art
description: Make game art on the owner's own computer with ComfyUI, free per picture — concept paintings, portraits, pixel-art sprites and props — using the model that fits their graphics card, then clean it onto the game's palette and canvas. Use only when ComfyUI is the chosen tool, because the owner asks for it, the game's style guide names it, or lock-the-look's art-tools.md led here. For any other request for art, start at that page. Its pixel-art cleanup also works on pictures from other tools. A project's documents may still call it comfyui-art, which this replaces.
---

# Generate local art

Local image generation with ComfyUI. Everything is driven by scripts in this skill's `scripts/`
folder — call them with the absolute path of this skill:

- `comfy.py` — `hardware`, `status`, `start`, `free`, `txt2img`, `img2img` (crop, scale, denoise).
  Talks to ComfyUI's HTTP API. Do not drive the ComfyUI web page by clicking: its Run button opens
  a menu, and typed text lands in the node search, which cost several retries in the session this
  skill came from.
- `profiles.py` — the model profiles `comfy.py` can run. A profile is one complete setup: model
  files, the nodes that load them, sampler settings and its prompting notes.
- `pixel_post.py` — `key` (background removal), `report` (palette usage and a letter grid),
  `remap` (colour fixes by meaning), `holes`, `sheet` (review sheets), `frames`, `anim`.

The project's own palette tool (e.g. `pixelforge`) does the palette snap; this skill does not
replace it.

## 0. One-time setup (the user's machine)

ComfyUI is a free app that runs open image models on the user's own computer: images stay private
and cost nothing per picture, but it needs a capable graphics card and roughly 15 GB of downloads.
Say that in those words before asking anyone to install it, and only when `lock-the-look`'s
[art-tools.md](../lock-the-look/art-tools.md) led here.

- ComfyUI **portable** installed; `COMFYUI_ROOT` set to its folder (the one holding
  `python_embeded/` and `ComfyUI/`). `COMFYUI_URL` defaults to `http://127.0.0.1:8188`.
- The model files of **one profile**, chosen for this machine. Run `comfy.py hardware` first: it
  reads the graphics card and system RAM and lists the profiles that fit, best first, with which
  of their files are in place.

| Profile | Video memory | What it is | Prompting notes |
|---|---|---|---|
| `zimage-bf16` (untested) | 16 GB or more | The same model as `zimage-int8` at full precision, `z_image_turbo_bf16.safetensors` (12.3 GB, `diffusion_models`), with the same text encoder and VAE; about 17 GB to download | `references/prompting.md` |
| `zimage-int8` (default, tested) | 12 GB or more | Z-Image Turbo int8 (`z_image_turbo_int8_convrot.safetensors` in `diffusion_models`), `qwen_3_4b_fp8_mixed.safetensors` (`text_encoders`), `ae.safetensors` (`vae`); about 12 GB to download | `references/prompting.md` |
| `zimage-gguf` (untested) | 6–11 GB | The same model as a GGUF build, Q5_K_M (or Q4_K_M on 6 GB), plus a Qwen3-4B GGUF text encoder and the same `ae.safetensors`; needs the ComfyUI-GGUF custom nodes; about 8 GB | `references/prompting.md` |
| `sdxl-fast` (untested) | 4 GB or more | An SDXL checkpoint suited to the art direction, plus the DMD2 4-step LoRA; about 7 GB | `references/prompting-sdxl.md` |

Suggest the first profile `hardware` lists, say in one line why (the card, its memory), and say
plainly when a profile is untested: the first round with it is also a test of the profile. Below
4 GB, or with no NVIDIA card, suggest another image source instead (the same page); ComfyUI
does run on AMD cards and Apple chips, but no profile here has been tried there.

`profiles.py` gives each profile's download source. The list is kept current by the SDLC's
maintainers: a profile never changes once released, newer ones are added beside it, and an old one
marked `superseded_by` is no longer suggested but keeps working for projects that use it.

**A model that isn't a profile.** If the user asks for one, check its family. A different file of
a profile's family (another SDXL checkpoint, another Z-Image build) works through `--ckpt`,
`--unet`, `--clip` and `--vae`; record the exact files in the style guide next to the profile
name. A family `comfy.py` can't build a graph for isn't supported here: say so, and suggest asking
the SDLC's maintainers for a profile. Never edit this skill's scripts from inside a project; the
installed plugin is replaced on every update.

If anything is missing, list what's missing with its source and size, and ask the user before
downloading anything (`lock-the-look`'s `scripts/art_tools.py` lists the missing model files).
For an untested profile, find the current files on Hugging Face and give their exact names and
sizes before asking.
If the user doesn't want a local install, go back to that page. With the user away, never install.

## 1. Who picks

The user does, every round, unless they said to go on without them or are clearly away. Then a critic
picks instead: read `references/critic.md`.

## 2. Start-up

```bash
python <skill>/scripts/comfy.py status   # UP with free VRAM, or DOWN
python <skill>/scripts/comfy.py start    # only if DOWN; ~25 s, detached, log in COMFYUI_ROOT
```

- **Use the project's profile.** The style guide (`docs/art/art-direction.md`) names the profile
  its frames were made with; pass it as `--profile` on every `txt2img` and `img2img`. With no
  style guide yet, use the profile §0 chose. If this machine can't run the project's profile, say
  so and stop rather than switching: a different model draws a different look, so changing
  profile is a style-guide change (`lock-the-look` §5).
- `start` passes unknown flags on to ComfyUI: `--cuda-device N` when `hardware` says the largest
  card isn't the first, `--fp32-vae` on cards that return black images.
- The default profile needs ~11 GB of video memory. `status` splits usage
  into what ComfyUI itself holds (its models stay loaded between jobs — that is fine) and what
  other apps use. Only if **other apps** hold several GB (browsers, Electron apps, games) is there
  a problem: generation spills into system RAM and slows down. Tell the user which kinds of apps
  to close rather than killing anything.
- `comfy.py free` unloads the models when you're done, if the user needs the card back.
- If `start` fails, read the last lines of `comfy_server.log` in the ComfyUI folder.

## 3. The game's art rules come first

A project's own skill about art wins over this file. Otherwise `docs/art/` has them: the chosen frames are image references for every new asset, and the guide's
prompt opening starts every prompt. Put the palette's intent, its reserved colours, the canvas and the
tone into the prompt as concrete colours, light and materials. Look at finished assets of the same kind,
since the new one sits next to them. Where the palette tool's config and the prose disagree, follow the
config and say so. With no art rules at all, ask for the size and the palette, or with the user
away, make concepts without them and say so.

## 4. Where files go

Work outside the project, in `$COMFYUI_WORK/<project>/<asset>/` (default `~/comfyui-work`; call it
`$W`), one subfolder per round, with the prompt text saved beside its images so any result can
be reproduced.

**Never write generated art into the project** unless the user approves a specific result for
it. Then the project's own rules apply (branch, naming, lint), including any rule the project
sets about generated art.

## 5. Pick the route for the asset

| Asset | Route (details in `references/process.md`) |
|---|---|
| Character portrait / bust | concept painting rounds (last one on a flat backdrop) → img2img close-up if needed → pixel repaint → clean → meaning fixes |
| A set of states of one character | finish one state, derive the rest from it by low-denoise img2img (`process.md` §8) |
| Character sprite / sprite sheet | txt2img pixel sprite at 1024 → clean → meaning fixes → hand edits for extra poses → `frames`/`anim` |
| Prop, event marker, token | txt2img at an integer multiple of the canvas, subject size stated → clean |
| Style exploration | several style directions × 4 seeds → clean each → one board + an in-context composite |
| Icons / UI marks under ~32×32 | don't generate — have a code-writing agent place the pixels |
| Opaque backdrops | generate at an exact multiple, downscale by nearest, snap without keying |

Before writing prompts, read the profile's prompting notes (§0's table): `references/prompting.md`
for the Z-Image profiles, whose table of "wrote X, got Y" is the difference between one round and
four, or `references/prompting-sdxl.md` for `sdxl-fast`.

## 6. Each round

Usually four seeds on one review sheet (`pixel_post.py sheet`, with `--actual` once it's pixel art).
Send it, say in a few lines what worked, what missed and what you'd change, and let them pick (or the critic, §1). Change
one or two things a round, and say which.

## 7. Done means

`lock-the-look` §5 has what holds for every asset, whatever made it. Here also:

- the palette tool's lint passes, with its dry-run remap read before writing;
- colours are right by **meaning**, not only on the palette (`references/process.md` §5), and a colour
  kept for one job is linted to the assets that may use it;
- the user has seen it, or has the unattended report (`references/critic.md`), with what a human artist
  would still touch up.

## Troubleshooting

- `no ... file matching` or `has no ... node` from `comfy.py` — the profile's files or custom
  nodes aren't installed; `comfy.py hardware` lists what each fitting profile still needs.
- `rejected:` from `comfy.py` — ComfyUI refused the graph; its message names the node and input.
- All-black or mush output — width/height below 512, VRAM exhausted (`free`, close apps), or a
  card that overflows in half precision (GTX 16-series): restart with `comfy.py start --fp32-vae`.
- The model ignores the background colour — regenerate; see `prompting.md`, "Backgrounds".
- A pixel-art LoRA for Z-Image exists in `models/loras`; it was tested and rejected (finer, not chunkier
  pixels; anime drift). Only use it if the user asks.
