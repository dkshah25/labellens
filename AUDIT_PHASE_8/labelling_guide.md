# Improved Labelling Guide: Fabric Patches (One-Page)

## Quick Decision Sequence
1. **Check for a dark hole** (very dark, ragged edge, table showing through) $\rightarrow$ `hole`.
2. **Check for a thin dark vertical line** (broken warp thread) $\rightarrow$ `broken_end`.
3. **Check for a short bright horizontal streak** (thick weft lump) $\rightarrow$ `slub`.
4. **Check for a soft, fading darker area** (oil/grease/dirt, distinct from smooth lighting gradient) $\rightarrow$ `stain`.
5. **Otherwise** (clean weave, even with gentle side-to-side lighting gradient) $\rightarrow$ `ok`.

## Class Definitions & Dataset Examples
| Class | Operational Rule | Clear Example | Difficult Boundary Example | Common Confusion |
| --- | --- | --- | --- | --- |
| `ok` | Clean weave; gentle lighting gradient is normal. | `patch_0002` | `patch_0005` (faint shading) | `stain` |
| `hole` | Small, very dark, ragged opening showing dark table. | `patch_0314` | `patch_0203` (near edge) | `broken_end` |
| `stain` | Soft darker region with fading edges; any visible stain counts. | `patch_0302` | `patch_0027` (very faint) | `ok` |
| `broken_end` | Thin dark **vertical** line across most of the patch. | `patch_0307` | `patch_0004` (faint line) | `hole` / `ok` |
| `slub` | Short, bright **horizontal** streak in weft yarn. | `patch_0301` | `patch_0008` (short streak) | `broken_end` / `stain` |
