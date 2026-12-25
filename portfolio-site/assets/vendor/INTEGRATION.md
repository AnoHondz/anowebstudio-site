# Portfolio homepage motion and portrait

The portfolio source generator is still `tools/build_portfolio.py`. Run `python tools/build_portfolio.py` from the repository root to refresh the static site. All five portfolio pages share an updated design; the business site is unchanged.

- GSAP 3.13.0: locally pinned npm distribution, standard no-charge license, source https://github.com/greensock/GSAP and terms https://gsap.com/standard-license/. The unchanged package metadata and README are included beside the vendor script. Only a short, subtle entrance plays, with a reduced-motion opt-out and no dependency for content visibility.
- Three.js r180 (npm 0.180.0): MIT, source https://github.com/mrdoob/three.js/tree/r180 and license alongside the vendor modules. Loads only after the visitor chooses the 3D workflow. Static text and diagram remain usable without WebGL; no external CDN or model API required.
- Portrait: user-authorized background-cleared image, compressed to 911 x 1417 transparent WebP. The original submitted pictures and intermediate source are deliberately excluded from version control.
- The existing site's project evidence, case-study interactions, resume, logo and canonical domain are retained. ScorPred repository visibility and test inventory labels were corrected. The 3D workflow is illustrative, not recorded model execution.
