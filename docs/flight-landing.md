# Flight landing

The home page opens with the original VIHANG wing mark and wordmark, then reveals Asian Green Bee-eaters in flight above a Western Ghats-inspired skyline. The central **Explore the model** link opens the observatory. The woodland scene is available from the landing footer as a separate habitat illustration. Prior journal and survey links continue to resolve.

The foreground birds use an original Blender mesh and wing rig. The Blender export includes independent shoulder and wrist tracks for both wings. React Three Fiber and Three.js play those tracks together and move the flock through staggered flight paths. Pointer movement changes depth-weighted parallax, and the user can pause or resume flight. The proportions and colors are species-inspired digital illustrations. [Species reference](https://tfrienglish.icfre.gov.in/bulletin_board/bulletin176.pdf#page=17).

OpenAI ImageGen produced the sky and still images. The first prompt requested a wide pale sky with misted Western Ghats ridges and Asian Green Bee-eaters at the outer edges. The second removed the two birds and distant flock while preserving the same sky and framing. Neither image is field evidence or part of the training data. The photographic still loads first and remains visible when reduced motion is requested or WebGL is unavailable. The original wing mark, Blender glTF and two WebP backgrounds are committed project assets.

To regenerate the animated GLB in the project on macOS:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python blender/build_bee_eater_flight.py
```

The script also saves an editable Blender file under `blender/renders/`. The available browser model depicts the Asian Green Bee-eater. The peafowl and kingfisher animations in the wider habitat brief remain separate production work.
