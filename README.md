# Ghost Army - vertical short, rendered in GitHub Actions

Procedural 3D (Blender `bpy` + Cycles) film for your voice-over: bean-body stick-figure characters
re-skinned per role (GI, general, artists, Germans, radio operator, ghost), outlined 3D sets that are
fully dressed (tents, jeeps, farmhouses, trees, inflatable tanks, sound trucks, Brandenburg Gate /
Capitol when named), one motivated key light per set, a moving camera cut on the spoken words, and
bold word-by-word captions. Everything is code in `src/`; nothing to model by hand.

## Run it
1. Create a repo, upload everything in this zip, push.
2. **Actions -> Render film -> Run workflow.**
   - Tick **stills** first: about 3 minutes, gives a contact sheet (3 frames per shot) so you can judge
     lighting and framing before spending a full render.
   - Then run with **preview** ticked (40% size, 16 samples) for a full-length rough video.
   - Finally run with both unticked for the 1080x1920 render.
3. Download the **final-video** (or **contact-sheet**) artifact.

## Knobs
- `config.json`: fps, resolution, `samples` (72 default), tail, fade.
- Workflow inputs: `chunk_size`, `start_frame`/`end_frame`.
- Local: `python src/render.py --list`, `--check` (no rendering, framing report), `--shot 5`,
  `--only 100,200 --scale 0.4 --samples 16`. Needs Python 3.13 and `pip install -r requirements.txt`.

## Layout
`assets/vo.mp3`, `assets/script.txt` - audio and transcript. `src/align.py` - word timings (Whisper in CI,
energy fallback) -> `assets/timings.json`. `src/shots.py` - the 13 shots. `src/lib/` - rig, props, WW2 set
pieces, materials, outlines, per-frame framing guard. `src/captions.py`, `assemble.sh` - final encode.

## Honest status
**Nothing was rendered here**, so I have not seen a single frame. What was checked:
every shot builds without errors, and a projection test (`--check`) confirms the main actors stay in
frame and out of the caption area, with a per-frame guard that nudges the camera if they drift.
**Not verified:** how the lighting and materials actually look, the Whisper alignment, the Actions
workflow, the final encode. Word timings in `assets/timings.json` come from a fallback heuristic;
the workflow replaces them with Whisper timings. Expect some first-run fixes - use the stills run
to find them. Characters/look are in the spirit of your references, not a pixel match.
