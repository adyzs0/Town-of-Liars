# 🎬 Youness and the Town of Liars

*In this town, every lie grows your nose by exactly 5 cm.*

A 3D animated short film of about seven minutes. Youness arrives in a town where nobody can hide a lie, and where one man's nose is already four metres long. The film is written, modelled, animated, voiced, scored and rendered with free tools only.

## ✨ Features

- **Nine scenes** — 105 shots with dialogue, lip movement, sound effects and music
- **Noses that keep score** — every lie adds exactly 0.05 m, measured on the models
- **Everything from code** — characters, town, movement, effects and music are built by the scripts
- **Editable in Blender** — every scene is an ordinary `.blend` file with its cameras, lights and animation
- **Safe to interrupt** — rendering continues where it stopped
- **Replaceable voices** — put your own recording in `audio/film_dialogue` under the same file name

## ⌨️ Controls

| Command (run inside `scripts`) | What it does |
|---|---|
| `python3 render_one.py 4` | Builds and renders one scene, here scene 4 |
| `python3 make_film.py --rebuild` | Builds and renders the noodle-bowl scene |
| `python3 moviecomp.py film` | Joins all finished scenes into the MP4 |
| `python3 noseqc.py` | Measures the nose lengths |
| `python3 cutqc.py` | Looks for wrong pictures around cuts |
| `python3 shotlist.py` | Writes the shot list |

Scene names: `1 2 3 4 5a 5b 5c 5d 6a 6b 7a 7b 8 9`, plus the noodle bowl, which belongs to Scene 1.

## 🎨 Opening a scene in Blender

1. Install Blender 5.3 or newer.
2. Unzip the scene packages and open any `.blend` file.
3. Press **Numpad 0** to look through the camera and **Space** to play.

The voices and sounds are not inside the `.blend` files. They are added when the scene is joined.

## 🚀 Rendering the film

**On your own computer**

1. Install Python 3.13 and FFmpeg.
2. Run `pip install -r requirements.txt`.
3. In `scripts`, run `render_one.py` for each scene, `make_film.py --rebuild` for the noodle bowl, `moviecomp.py scene preview`, and then `moviecomp.py film`.

**On GitHub**

1. Open **Actions → Render film → Run workflow**.
2. When the scenes are finished, download each `clip_…` file from the run page into `renders`. The noodle-bowl clip is not part of this workflow; it comes with the project package.
3. In `scripts`, run `python3 moviecomp.py film`.

## 🎛️ Rendering configuration

| Setting | Value |
|---|---|
| Engine | Cycles, processor only |
| Picture | 960 x 540, 30 frames per second |
| Denoiser | OpenImageDenoise |
| Method | Each background is drawn once per shot, the characters are drawn on top |

The quality settings are in `scripts/render_config.py`.

## ⚠️ Limitations

- The picture is 960 x 540, not 1080p. Full HD needs about four times the rendering time.
- Rendering takes hours: the longest scene needs about two hours on a GitHub computer.
- The voices are computer-generated.

## 📋 Requirements

- Blender 5.3 or newer to edit the scenes
- Python 3.13 and FFmpeg to render the film
- 8 GB of memory

## 🎵 Credits and licences

- **Voices** — made with Kokoro-82M (Apache 2.0)
- **Sound effects and music** — made from scratch in `audio.py` and `moviesound.py`
- **Models, hair, clothes, sets and textures** — made from scratch, no downloaded assets
- **Tools** — Blender (GPL), Python, FFmpeg

<p align="center"><b>Youness and the Town of Liars — made with Blender. No noses were harmed.</b></p>
