# Flight landing

The home page opens with the original VIHANG wing mark and wordmark, then reveals Asian Green Bee-eaters in flight above a Western Ghats-inspired skyline. The central **Explore the model** link opens the observatory. The woodland scene is available from the landing footer as a separate habitat illustration. Prior journal and survey links continue to resolve.

The foreground birds use a Blender mesh and wing rig modeled against photographs of Asian Green Bee-eaters in flight and taking off. The export includes independent shoulder and wrist tracks for both wings. The flight photograph is projected onto the continuous body mesh and cambered wings, supplying the visible feather detail. The takeoff photograph is packed in the local editable Blender file as reference only. React Three Fiber and Three.js play staggered paths with wingbeat bursts, glides, banking and pointer parallax.

OpenAI ImageGen produced the sky plate. A slow masked cloud layer drifts above the fixed ridgeline in the animated view. The still uses a masked real photograph against the same sky and remains visible when reduced motion is requested or WebGL is unavailable. The sky and web assets are separate from the classroom training data and field observations.

- Hari K Patibanda, *A Green Bee-Eater in Flight*. Converted to WebP, masked for the still and projected onto the Blender wing mesh. [Source photograph](https://commons.wikimedia.org/wiki/File:A_Green_Bee-Eater_in_Flight_(51635792452).jpg) · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)
- Dhruvaraj S, *Green Bee-eater, Merops orientalis takeoff*. Used as a local Blender pose reference. [Source photograph](https://commons.wikimedia.org/wiki/File:Green_Bee-eater,_Merops_orientalis_takeoff.jpg) · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)

To regenerate the animated GLB in the project on macOS:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python blender/build_bee_eater_flight.py
```

The script also saves an editable Blender file under `blender/renders/`. The available browser model depicts the Asian Green Bee-eater. The peafowl and kingfisher animations in the wider habitat brief remain separate production work.
