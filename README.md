# THE LAST EMBER

60-second vertical short, **simplified CPU stills edit**. All 19 AI-generated stills and the 25-shot storyboard are here. The edit uses subtle crop movement, synthetic original score and espeak-ng narration. It **does not** implement the full depth, upscale, cinematic VFX, advanced audio chain or word captions in the creative brief. AI image-model licensing is unknown; see `CREDITS.md`.

## Reproduce

On Ubuntu: `sudo apt-get install ffmpeg espeak-ng`, then `python -m pip install numpy Pillow`, `python src/qa.py`, `python src/audio.py`, `python src/render.py`, `python src/report.py`. Output: `outputs/final_short.mp4`, `qa/report.md`.

Edit timings or voice text in `storyboard.json`; edit titles in `src/render.py`. Manual GitHub Actions dispatch is configured in `.github/workflows/render.yml`, but GitHub may require the workflow file on the default branch before dispatch is available. A pull request to main also triggers a render and, for same-repository PRs only, attempts to publish a Release after the limited automated media probe passes. Artifacts and releases are not published when QA fails.
