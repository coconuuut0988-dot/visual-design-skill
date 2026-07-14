---
name: visual-design-skill
description: Generate DiDi driver-side visual assets from local brand rules and templates. Use when creating or reviewing DiDi driver app banners, driver center banners, life page banners, owner circle banners, tribe banners, splash screens, launch screens, or other DiDi resource-position images that must follow the bundled visual specifications.
---

# Visual Design Skill

Use this skill to create or review DiDi driver-side banner and splash assets from the bundled local specifications.

## Required Workflow

1. Read `rules/brand-rules.md` first for global brand, font, color, output, and checklist rules.
2. Read `rules/workflow-index.md` to map the user's requested scene to the correct reference file.
3. Read only the relevant file under `reference/` for the requested scene.
4. Use bundled assets when needed:
   - `fonts/` for local DiDi vitality font files.
   - `logos/` for logo assets.
   - `images/` for provided example or bottom-logo images.
5. Generate final files into `/Users/coco/Desktop/DIDI资源位/outputs/` unless the user gives another output path.
6. Before final delivery, check the output against the checklist in `rules/brand-rules.md`.

## Scene Routing

- Driver center banner: read `reference/banner.md`.
- Life page banner: read `reference/banner.md`.
- Owner circle banner: read `reference/banner-owners.md`.
- Driver tribe banner: read `reference/banner-tribe.md`.
- Splash version 1 / standard / Hanyi QiHei: read `reference/splash-v1.md`.
- Splash version 2 / vitality / DiDi vitality font: read the matching `reference/splash-v2-spec-A.md`, `reference/splash-v2-spec-B.md`, or `reference/splash-v2-spec-C.md` according to requested size.

## Hard Rules

- Do not invent dimensions, fonts, colors, logo placement, CTA behavior, or file-size limits when a reference file specifies them.
- Do not load every reference file by default; use progressive disclosure and load only the relevant scene spec.
- Keep generated visuals consistent with the bundled examples and brand rules rather than generic ad-poster styling.
- If required fonts or assets are missing from the paths in the references, report the missing dependency before producing a final asset.
