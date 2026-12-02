# QC Report — Phase 4 Test Images (male v3, female v3)

**Method:** AI-generated bare-wrist model plates (vidIQ → GPT Image 2.6, 12 credits each) + **original watch pixels** from `03_Product_Cutouts/IMG_5609_hero_cutout.png`, composited with `10_Video_Keyframes/scripts/composite_watch.py`. The watch was **not** generated or redrawn by AI.
`QC_dial_identity_comparison.png` columns, left → right: original IMG_5609 · male v3 · female v3. (The column labels didn't render because the font is missing in this environment.)

| Check | Male v3 | Female v3 | Notes |
|---|---|---|---|
| Case geometry | ✅ | ✅ | Original pixels, scaled evenly (no stretch) |
| Dial / numerals / moon window / subdials | ✅ | ✅ | Pixel-identical to the source; no "9", same as the real watch |
| Brand marking | ✅ | ✅ | Original wordmark kept, not replaced |
| Crown direction | ✅ | ✅ | Crown toward hand (frame-right), left wrist |
| Mirroring | ✅ none | ✅ none | |
| Bracelet orientation | ✅ | ✅ | Runs across the wrist (around circumference), not along forearm |
| Bracelet wraps behind wrist | ✅ | ✅ | Outer rows foreshortened and darkened, clipped to wrist silhouette |
| Scale | ✅ | ✅ | Case ≈ 0.58 × wrist width (male), ≈ 0.70 (female, slimmer wrist); matches the ~0.55 ratio on your own wrist |
| Floating / intersection | ✅ | ✅ | Contact AO + cast shadow; no clipping into skin/clothes |
| Wrist anatomy | ✅ | ✅ | 5 fingers, natural knuckles, no deformation |
| Lighting realism | ⚠️ | ⚠️ | Watch highlights come from the original warm indoor light, not the plate's top key light. Reads well at full frame but is visible at 100% |
| Sharpness match | ⚠️ | ⚠️ | Watch is slightly softer than the AI plate because the source photo has limited resolution |
| Bracelet extension | ⚠️ | ⚠️ | The 4–6 outermost link rows are repeated copies of a real link row; they're foreshortened, so the repetition is hard to spot |
| Left-flank edge | ⚠️ | ⚠️ | A faint skin fringe remains on the 9 o'clock flank of the cutout. Fix it by hand before final deliverables |

**Verdict:** both pass product-accuracy and anatomy checks and are approved as *test* images. They are not yet final campaign quality because of the ⚠️ lighting and resolution items.

## Hard limit found: source resolution
In the supplied photos the watch case is only ~340 px tall (the photos are 1450×2576 phone frames with the watch filling ~15%). That is enough for lifestyle composites at about 2K, but **not** for:
- 3000 px+ eCommerce shots
- extreme macros of the dial, crown and bracelet
- caseback shots (no caseback photo exists)

Upscaling these crops and calling them 4K or macro would break the brief, so I won't do it. **Fix:** a 10-minute reshoot (spec in `../README.md`).
