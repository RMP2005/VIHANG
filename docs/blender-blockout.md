# Western Ghats habitat blockout

The Blender blockout sets the camera and scale for a broadleaf woodland edge. The stream runs from the foreground toward the background. The bend opens onto a dry, leaf-litter clearing. A low branch projects over the bank. Three viewport markers reserve the clearing for the Indian Peafowl walk, the branch for the Common Kingfisher takeoff, and the space over the corridor for the Asian Green Bee-eater's short foraging flight.

The setting is fictional. The broadleaf canopy, stream and bank vegetation follow habitat references for moist broadleaf and riparian forests in the Western Ghats. The kingfisher staging follows its use of streams in open and wooded areas. [IISc Western Ghats habitat reference](https://wgbis.ces.iisc.ac.in/energy/water/paper/WG_Biodiversity_Hotspot/images/article/article_pdf.pdf#page=7), [Western Ghats ecosystem profile](https://www.cepf.net/sites/default/files/western-ghats-ecosystem-profile-english.pdf#page=9), [Common Kingfisher habitat](https://singaporebirds.com/species/common-kingfisher).

## Reproduce locally

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python blender/build_habitat_blockout.py
```

The script builds original terrain, water, trees, leaf meshes, stones and lighting. There are no imported or generated third-party media assets. Blender 5.2.3 rendered the 1200 × 690 composition, and the MCP add-on read the generated .blend in the live GUI. The `.blend` and still are stored locally in `blender/renders/`.

## Browser habitat preview

The observatory links to `/habitat`, a standalone landing page with the Blender still, an entry to bird identification and an opt-in WebGL preview. The 73,936-byte WebP loads first. The 3,240,652-byte mesh-compressed GLB and its renderer load when the visitor opens the preview. The stream, clearing and canopy controls switch between fixed camera viewpoints. The still remains available without WebGL. The preview has no automatic camera motion.

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python blender/export_habitat_preview.py
```

The committed web assets are generated from the original Blender habitat. The editable `.blend`, backup and full still remain local. The bird markers reserve the action locations. Anatomical models, species-specific motion and production habitat materials remain the next Blender work. [React Three Fiber canvas and fallbacks](https://r3f.docs.pmnd.rs/api/canvas), [Cornell Lab design reference](https://www.birds.cornell.edu/home/).
