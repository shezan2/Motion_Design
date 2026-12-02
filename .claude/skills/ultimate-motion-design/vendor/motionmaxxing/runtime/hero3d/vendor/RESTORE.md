# Restore the three.js and opentype.js builds before running hero3d

Removed from this bundle (2.5 MB) to keep the skill under the 30 MB upload limit. The patched `addons/` and the licences are
still here. Before running `runtime/hero3d`, copy the exact versions it was built against into this folder (ask the user
before installing):

```bash
npm i --no-save three@0.186.0 opentype.js@1.3.4        # in a scratch folder, not inside the skill
cp node_modules/three/build/three.core.js node_modules/three/build/three.module.js <this folder>/
cp node_modules/opentype.js/dist/opentype.module.js <this folder>/
```
Or take them from the original repository at the commit in `../../../SOURCE.md`.
