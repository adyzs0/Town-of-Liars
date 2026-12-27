# 🎬 Youness and the Town of Liars

*A 3D animated short film where every lie makes your nose grow.*

Youness orders a bowl of noodles in a town where every lie adds exactly five centimetres to the nose of the person telling it. The film is written, modelled, animated, voiced and rendered with free tools only.

## ✨ Features
- **Nine scenes** — about seven minutes, with dialogue, sound effects and music
- **Noses that keep score** — exactly 5 cm per lie, up to Johnny's 4 metres
- **Everything from code** — characters, town, animation and sound are built by the scripts in this repository
- **Rendering on GitHub** — every scene renders on its own computer at the same time

## 🚀 Rendering the film
1. Open **Actions → Render film → Run workflow**.
2. Wait for the scenes to finish.
3. Download each `clip_…` file at the bottom of the run page.

To render one scene on your own computer:

```
pip install -r requirements.txt
python scripts/render_one.py 1
```

## ⚠ Limitations
- Rendering uses the processor only and takes hours on a normal computer
- The noodle-bowl scene inside Scene 1 is rendered separately and is not part of this workflow

## 📋 Requirements
- Python 3.13
- ffmpeg

<p align="center"><b>Youness and the Town of Liars — made with Blender</b></p>
