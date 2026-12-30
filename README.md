# Open Case

Name every part of a computer. A 3D desktop PC (74 parts) and a 3D laptop (49 parts) you can take apart in the browser: explore them, practice, then test yourself by typing the names.

## Run it

Plain web page, no build step. Serve the folder, because browsers won't load the models straight from disk:

```sh
python3 -m http.server 8792
```

Then open http://localhost:8792, or http://localhost:8792/?device=laptop for the laptop.

## Files

| File | What it is |
|---|---|
| `index.html`, `style.css`, `app.js` | The page and the 3D viewer |
| `devices.js` | What differs between desktop and laptop: files, wording, camera angles |
| `quiz.js` | Answer checking, typo tolerance, rounds and scoring |
| `desktop.json`, `laptop.json` | Names, other names, what each part does, what goes wrong |
| `model/pc.glb`, `model/laptop.glb` | The models |
| `tools/kit.py`, `tools/build_pc.py`, `tools/build_laptop.py`, `tools/build.sh` | Build the models in Blender 5 |
| `tests/` | `node --test "tests/*.test.mjs"` |

Best scores stay in your browser, separately for each computer. Nothing is sent anywhere.

## The models

Both are made-up computers, not real products, and every part is modeled in the `tools/` scripts. They are simplified for learning. The laptop is drawn thicker than a real one, and its chips face up so you can see them from above.

## Credits

[three.js](https://threejs.org) (MIT), [Urbanist](https://fonts.google.com/specimen/Urbanist) and [DM Mono](https://fonts.google.com/specimen/DM+Mono) (OFL). Licenses are in `vendor/`. Idea from the anatomy quizzes by [@samplesize_1](https://samplesize1.com/tools). No code or models from there are used.
