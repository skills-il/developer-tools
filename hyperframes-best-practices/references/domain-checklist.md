# Domain checklist: Hebrew/RTL adaptation layer over HyperFrames

**Scope.** This skill is an adaptation layer, not a fork. It sits over
`heygen-com/hyperframes` (anchored at `018e93a9`, release **v0.10.63**, 2026-12-22; previous cycle `d94708e`, v0.8.138) and its job is (a) to carry
the parts of the upstream contract an agent will get wrong if it improvises, and (b) to supply the
Hebrew/RTL knowledge upstream **does not have at all**.

That second half is not a figure of speech. An exhaustive grep of the upstream tree
(`docs/`, `packages/*/src`, `skills/`, `registry/`) returns:

| Term | Real hits upstream |
|---|---|
| `hebrew` | 2 passing mentions in docs (`cli.mdx`, `lint-rules.mdx`) and the tests of the word-row lint rule; no guidance |
| `bidi` | 2, in terminal and share text sanitizing, unrelated to video |
| `rtl` | the `rtl_word_row_missing_dir` lint rule and the `html-dir-rtl` render test; a `ltr\|rtl` sweep-direction *variable* in `registry/blocks/weight-wave`; 2 Studio comments |
| `i18n` | 0 conceptual hits |
| Hebrew font in `CANONICAL_FONTS` | 1 of 18: Open Sans, whose Hebrew subset is fetched at build time |

So every Hebrew item below is load-bearing: upstream has a lint rule but no guide to fall back on.

Category: `developer-tools`. Hosts declared: `claude-code, cursor, windsurf, github-copilot,
opencode, codex, chatgpt, claude-ai, claude-desktop, manus`.

---

## 1. Must cover (core)

An item is "Must" when omitting it causes a **wrong decision, a lint error, or a silently broken
render**.

### 1.1 Upstream contract

| # | Item | Upstream source that makes it core |
|---|---|---|
| M1 | **A row of separately wrapped Hebrew words needs `dir="rtl"` on the row or an ancestor.** On the spans alone the words render in reverse. Lint catches only words written in the HTML; script-injected rows pass `check --strict` (measured on 0.10.63), so a snapshot must be read. `dir` on `<html>` is safe from 0.8.168 on; before that it could render a black MP4. | lint `rtl_word_row_missing_dir` (`packages/lint/src/rules/joinedScripts.ts`); render test `packages/producer/tests/html-dir-rtl` |
| M2 | Composition anatomy: root `data-composition-id` + `data-width`/`data-height`; `data-start` is what makes an element a clip; visibility window is half-open `[start, start+duration)`. | `docs/reference/html-schema.mdx` |
| M3 | `class="clip"` on visible timed elements, a convention the runtime ignores but the scaffold's shared `.clip { position:absolute; inset:0 }` rule depends on for a full-frame scene box, and lint warns without it. Omit on `<video>`/`<audio>`. | `docs/reference/html-schema.mdx`; lint code `timed_element_missing_clip_class` |
| M4 | `data-track-index` is a Studio display lane only; the render never reads it, and neither it nor legacy `data-layer` constrains timing or z-order. | `docs/reference/html-schema.mdx`; lint `deprecated_data_layer` |
| M5 | GSAP timeline contract: one `gsap.timeline({paused:true})` per composition, registered at `window.__timelines[compositionId]`, never `tl.play()`, duration from `data-duration`. | `skills/hyperframes/references/format.md`; lint `gsap_timeline_registered_before_async_build` |
| M6 | Determinism ban list: `Date.now()`, `performance.now()`, unseeded `Math.random()`, `requestAnimationFrame`, render-time network fetches for required assets, hover/scroll/pointer state. | `skills/hyperframes/references/format.md`; lint `non_deterministic_code`, `requestanimationframe_in_composition`, `base64_media_prohibited` |
| M7 | **Finite repeats computed with `Math.floor`, not `Math.ceil`**: `repeat: Math.max(0, Math.floor(total / cycle) - 1)`. `Math.ceil(x) - 1` overshoots the composition duration and is itself a lint finding. | `packages/lint/src/rules/gsap.ts`, rule `gsap_repeat_ceil_overshoot`, fixHint spells out floor; and `gsap_infinite_repeat` for `repeat: -1` |
| M8 | Standalone `index.html` must NOT wrap the composition in `<template>`; only `data-composition-src` sub-compositions do. | lint `standalone_composition_wrapped_in_template` |
| M9 | Media: silent footage and b-roll are `muted playsinline`; footage whose own sound you want keeps it with `data-has-audio="true"`; voiceover, music and replacement audio are separate `<audio>` elements, each with an `id`. Never nest a timed video inside another timed plain element; the framework owns playback. | `skills/hyperframes/references/format.md`; lint `video_missing_muted`, `media_missing_id` |
| M10 | Root duration source: `data-duration` is read **once at compile time** and cannot be changed by script or `--variables`. There is no `--duration` render flag. Required outright for Three.js / infinite-CSS / no-animation-signal roots. | `packages/cli/src/commands/render/plan.ts`; lint `root_composition_missing_duration_source` |
| M11 | Host toolchain: **Node >= 22.19**, FFmpeg on PATH, and a **Puppeteer-managed `chrome-headless-shell`** that the CLI auto-downloads into its cache. Everything the skill instructs is a shell command. | `packages/cli/package.json`, `packages/producer/package.json` (`engines`), `packages/cli/src/browser/manager.ts` (`PUPPETEER_CACHE_DIR`) |
| M12 | `check` is the gate (`lint` + runtime + layout + motion + WCAG contrast in one browser session, `--samples` default **9**), `--strict` to gate warnings; `validate`, `inspect` and `layout` remain only as compatibility aliases. | `packages/cli/src/commands/check.ts`; `skills/hyperframes-cli/SKILL.md` |
| M13 | `render` output surface: `--format mp4\|webm\|mov\|gif\|png-sequence\|hls`, `--resolution` presets (`portrait` 1080x1920, `landscape` 1920x1080, `square`, 4k variants; aspect must match the composition), `--quality draft\|looks\|delivery` (default `looks`, CRF 16), `--crf` XOR `--video-bitrate`, `--fps` resolving explicit → root `data-fps` → **default 30**, `--strict` / `--strict-all` to block on lint. | `packages/cli/src/commands/render.ts` |
| M14 | Font resolution: 18 bundled families embed with no declaration. Any other family must be declared (Google Fonts `<link>`/`@import`, or an own `@font-face`), or lint raises `font_family_without_font_face` at severity error. A declared Google family is fetched at build time (exactly the linked weights) and injected as deterministic base64 `@font-face` rules, cached at `~/.cache/hyperframes/fonts/<slug>/<hash>.woff2`. An undeclared real Google family still embeds on a local render (measured), but upstream documents that implicit path as fail-closed in distributed renders. | `packages/core/src/fonts/deterministicFonts.ts`; `packages/lint/src/rules/fonts.ts`; `docs/deploy/migrating-to-hyperframes-lambda.mdx`; upstream commit `918e39e78` (embed the linked Google font) |

### 1.2 Hebrew / RTL

| # | Item | Source that makes it core |
|---|---|---|
| M15 | **Hebrew glyph coverage is a hard font-selection constraint.** Of the 18 canonical fonts only Open Sans has a Hebrew subset. Any font-picking guidance in this skill must filter on the Google Fonts `hebrew` subset, not the `latin` subset, or the composition renders tofu/fallback. | `packages/core/src/fonts/deterministicFonts.ts` (`CANONICAL_FONTS`); Google Fonts metadata `subsets[]` at `https://fonts.google.com/metadata/fonts` |
| M16 | Per-subset `unicode-range` is preserved and the disk cache is keyed by subset (`cachedWoff2Path`). A Google family with a Hebrew subset gets that subset fetched and injected, which is why a declared `<link>` for Heebo renders Hebrew glyphs. | `packages/core/src/fonts/deterministicFonts.ts` |
| M17 | Scoping direction: `dir="rtl"` on the composition root `<div>`, on text containers and on word rows. A sub-composition's `<template>` contents are cloned into the host DOM, so it inherits the host direction; it still needs `dir="rtl"` on its own root for a standalone render or snapshot. | M1; `docs/concepts/compositions.mdx` |
| M18 | GSAP `x`/`xPercent`/`translateX` do not mirror for RTL. Hebrew entrances use positive `x` (from the right); exits mirror too. Applies equally to wipe/push transitions and to caption sweeps. | No upstream mirroring exists, `registry/blocks/weight-wave`'s `ltr\|rtl` variable is the only direction switch in the tree, and it reverses a sweep index, not text |
| M19 | Bidi isolation for mixed runs: `<bdi>` / `unicode-bidi: isolate; direction: ltr` around Latin brand names and URLs, a leading sign or star (`-20%`, `*1234`, `+972`), an en-dash range and `C++`. `15%`, `₪199`, `10-20` and bare integers need no wrapper, and `199 ₪` must not get one (rendered on 0.10.63). Mirrored characters (`()[]""`) must be left to the browser, never hand-swapped. | UAX #9 (Unicode Bidirectional Algorithm), rules X5a-c and BD16; MDN `unicode-bidi`. Upstream contributes nothing (2 comment hits) |
| M20 | Hebrew captions: always pass `--language he`. The default model is `small.en`; without `--language` the CLI forces English. With a non-English `--language` the CLI swaps any `.en` model for its multilingual twin before download, and `--engine auto` falls back to Whisper because Parakeet's language list has no `he`. Word-level timestamps land in `transcript.json`, which a caption composition must embed inline as `var TRANSCRIPT = [...]` (a `fetch()` is the lint error `caption_transcript_not_inline`). | `packages/cli/src/whisper/manager.ts`; `packages/cli/src/whisper/transcribe.ts`; `packages/cli/src/whisper/parakeet.ts`; `packages/lint/src/rules/captions.ts` |
| M21 | **No Hebrew voice in the CLI's own TTS.** `hyperframes tts` is local-only Kokoro-82M with no provider argument; 9 phonemizer locales, none Hebrew. Hebrew narration comes from the media-use audio engine with Gemini (explicit `"provider": "gemini"`, added upstream 2026-09-24; Google lists Hebrew for its 3.8 TTS models) or from any external service imported as an `<audio>` clip. `doctor` checks only the Kokoro deps and cannot show which cloud provider the engine would pick. | `packages/cli/src/commands/tts.ts`; `packages/cli/src/tts/manager.ts`; `skills/media-use/audio/references/tts.md`; `packages/cli/src/commands/doctor.ts`; ai.google.dev/gemini-api/docs/speech-generation |
| M22 | Hebrew has no hyphenation and no case. Line-breaking must be word-boundary-only via `max-width`; `<br>` is banned by the layout rules; and any rule phrased as "ALL CAPS", `.toUpperCase()`, or small-caps is a **no-op** on Hebrew and must not be presented as a Hebrew emphasis mechanism. | Unicode: Hebrew block U+05D0-U+05EA is caseless (no `Lu`/`Ll` pairs); `skills/hyperframes/references/format.md` bans `<br>` |
| M23 | Host-executability statement. Every gate in this skill (`check`, `render`, `transcribe`, `normalize-audio`, `node scripts/*.mjs`) is a shell invocation against a local Node 22.19 + FFmpeg + Chromium install. On `chatgpt`, `claude-ai`, `claude-desktop`, and `manus` there is no shell, so the skill's happy path terminates at "author the HTML" and every verification step is unreachable. This must be stated, not implied. | M11's toolchain requirements + the declared `supported_agents` list in `metadata.json` |
| M24 | **A lint error fails `check`, but the other passes still run** (from 0.9.20 at the latest; 0.8.138 skipped them). Only `root_missing_composition_id` skips the browser session. | measured on 0.10.63; `packages/cli/src/utils/checkPipeline.ts` (`leavesNothingToLoad`) |
| M25 | Asset paths are root-relative everywhere, sub-compositions included; a `../` path that leaves the project is the lint error `invalid_parent_traversal_in_asset_path`. `crossorigin` on `<video>`/`<audio>` is the lint error `media_crossorigin_breaks_preview`. A timed `<video>` needs `muted` or `data-has-audio="true"` (`video_missing_muted`). | `packages/lint/src/rules/composition.ts`; `packages/lint/src/rules/media.ts`; `skills/hyperframes/references/format.md` |
| M26 | Portrait scaffolding: `init --resolution portrait` sets html, body, viewport and root together; editing only `data-width`/`data-height` leaves a 1920x1080 body that clips the frame, and lint only warns (`root_dimensions_mismatch`). Directional transitions written in landscape pixels must use `xPercent`/`yPercent` in portrait. | `packages/cli/src/commands/init.ts`; `packages/lint/src/rules/core.ts` |
| M27 | A font declared in the root `index.html` counts for its sub-compositions from 0.8.222 on (measured on 0.10.63: lint-clean, rendered in Heebo). Older CLIs, or a scene file rendered alone, need an `@import` inside the `<template>` `<style>`. | commit `bf4717893` (#6827) |
| M29 | 9:16 safe area: text inside y 288-1248, x 120-888, and x 120-780 below y 840. Hebrew anchors right, so it meets the action rail first. Never fails `--strict`: read the output. | `packages/core/src/safeAreas.ts`; `check --safe-zone` |
| M30 | Frame 0 is the social thumbnail: the hook is already on screen, the one exception to "every element animates in". Craft findings never fail `--strict`. | craft warning `first_frame_empty` |
| M31 | Host id, scene root id and `window.__timelines` key are the same; `fromTo`, not `from`, inside a sub-composition. | `skills/hyperframes/references/format.md` |
| M28 | Half-open visibility window `[start, start+duration)`: final tweens must end slightly before `data-duration`. Determinism lint errors also cover `new Date()`, `performance.now()`, `gsap.utils.random()` and `requestAnimationFrame`. | `docs/reference/html-schema.mdx`; `packages/lint/src/rules/core.ts`; `packages/lint/src/rules/composition.ts` |

---

## 2. Should cover (advanced)

| # | Item | Source |
|---|---|---|
| S1 | Text measurement: `window.__hyperframes.fitTextFontSize(text, {maxWidth, baseFontSize, minFontSize, fontWeight, fontFamily, step})` returns `{fontSize, fits}`. For Hebrew the `fontFamily` passed **must be the Hebrew face actually rendering**, or the measurement is taken against Latin metrics and the fit is wrong. | `skills/hyperframes/references/format.md` |
| S2 | Registry: `npx hyperframes add <name>` installs blocks (`compositions/<name>.html`) and components (`compositions/components/<name>.html`); `npx hyperframes catalog` (with `--type`, `--tag`, `--json`) discovers them. **Names and tags are English, so search in English even for a Hebrew video.** | `registry/registry.json` (213 blocks, 239 components, 9 examples at v0.10.63); `packages/cli/src/commands/{add,catalog}.ts` |
| S3 | Preview + Studio: `npx hyperframes preview` (`--port 3002`, `--background`, `--status`, `--stop`) serves the Studio editor. Upstream's CLI workflow expects a preview URL handed to the user before render. | `packages/cli/src/commands/preview.ts`; `docs/studio/index.mdx` |
| S4 | Non-GSAP seek-safe runtimes (CSS keyframes, WAAPI, Anime.js, Lottie, Three.js, TypeGPU) and their per-runtime duration inference; Three.js is not inferable and forces `data-duration`. | `skills/hyperframes/references/runtimes.md`; `skills/hyperframes/references/format.md` |
| S5 | Shader transitions are declared in **JS**, `init({bgColor, accentColor, scenes, transitions, timeline})` from `@hyperframes/shader-transitions`, not by an attribute or component. 14 shaders in the registry; graceful non-WebGL fallback. | `packages/shader-transitions/src/`; `docs/packages/shader-transitions.mdx` |
| S6 | Audio mixing: group only the voice clips (`data-audio-group`), then generate the bed's carve with Studio or upstream `skills/media-use/audio/scripts/carve.mjs`; a hand-written `data-fx-carve` is never read at playback, only the `data-fx-chain` / `data-automation` it writes play. Fallback: a `data-automation` volume lane on the bed. `normalize-audio --target <element-id> --lufs <LUFS> --write` (`--lufs` default -16). | `skills/media-use/references/mixing.md`; `packages/cli/src/commands/normalize-audio.ts` |
| S7 | Remaining clip attributes an author will meet: `data-media-start`, `data-volume` (max 3.98 ≈ +12 dB), `data-playback-rate` (0.1-10; a `rate` lane in `data-automation` overrides it), `data-hidden`, `data-has-audio`, `data-no-timeline`, and the layout escape hatches `data-layout-allow-overflow` / `-ignore` / `-bleed` / `-allow-caption-zone`. | `docs/reference/html-schema.mdx` |
| S8 | Composition variables: `data-composition-variables` on `<html>`, `data-variable-values` / `data-var-src` / `data-var-text` on sub-composition hosts; `render --variables` / `--variables-file` / `--strict-variables` / `--batch`. Relevant for HE/EN dual-cut renders from one composition. | `docs/concepts/data-attributes.mdx`; `packages/cli/src/commands/render.ts` |
| S9 | Caption gates: `check --caption-zone "x0=..;y0=..;x1=..;y1=..;severity=error;seek=.."` raises `caption_zone_collision` for NON-caption text in the band (content under `[data-composition-id="captions"]`, `.caption-layer`, `#caption-stage` is exempt) and checks only the last frame unless `seek` lists more; `data-layout-allow-caption-zone` exempts intentional lower-thirds; `data-track-kind="captions"` marks the caption track (`caption_track_kind_missing`). Captions' own clearance from platform UI is covered by `--safe-zone` (M29). | `packages/cli/src/commands/check.ts`; `packages/cli/src/commands/layout-audit.browser.js`; `packages/cli/src/utils/checkPipeline.ts`; `packages/lint/src/rules/structure.ts` |
| S10 | Hebrew typographic detail at video scale: negative tracking is hostile to Hebrew (no ascender/descender rhythm to absorb it; `ר`/`ד`, `ב`/`כ`, `ה`/`ח` collide); weights 100-200 disintegrate at caption sizes; nikud, when present, needs extra `line-height` or it clips against the line above. | Typographic property of the Hebrew script; no upstream guidance exists (see §1 grep table) |
| S11 | Custom/local Hebrew fonts (a licensed foundry face, e.g. for brand work) are supported by authoring your own `@font-face` with a local or hosted file, `@font-face`-scoped declarations are deliberately skipped by the font normalizer, plus `fontLocalize.ts` for publishable bundles. | `packages/core/src/fonts/deterministicFonts.ts` (`isFontFaceDeclaration`); `packages/cli/src/fontLocalize.ts` |
| S12 | `hyperframes doctor --json` **always exits 0**, gate on the `.ok` field in the payload, not the exit code. | `packages/cli/src/commands/doctor.ts` |
| S13 | Distributed / hosted rendering: `hyperframes lambda` (`packages/aws-lambda`, Step Functions + CDK), `hyperframes cloudrun` (`packages/gcp-cloud-run`, Workflows + Terraform), `hyperframes cloud` (HeyGen-hosted). `--docker` for byte-deterministic renders. | `docs/deploy/{overview,aws-lambda,gcp-cloud-run,cloud}.mdx` |
| S14 | Caption placement for portrait Hebrew social: bottom-band positioning, one group visible at a time, a deterministic `tl.set` kill at `group.end`, and `overflow: visible` so scaled emphasis words are not clipped. | `skills/hyperframes/references/captions.md`; `packages/lint/src/rules/captions.ts` |

---

S4 (non-GSAP runtimes) and S13 (distributed rendering) stay checklist-only as of 2026-12-23: neither is needed for a single Hebrew Reel, and the upstream adapters and `packages/aws-lambda` / `packages/gcp-cloud-run` docs are the authority. S8 is covered for the Hebrew/English dual cut in references/hebrew-rtl.md. Distributed renders matter for fonts only in that the implicit Google-font fetch is fail-closed there (M14), and declaring the family (M27) keeps the weights explicit.

## 3. Out of scope (explicit)

Named so a reviewer does not score their absence as a gap.

| Item | Why out |
|---|---|
| Remotion / any React-based video | The skill's own description routes there to `remotion-best-practices`. Upstream `skills/remotion-to-hyperframes/` is a one-way migration aid, not this skill's job |
| FFmpeg-level editing, libass/`subtitles=` burn-in, SRT/ASS styling | HyperFrames has **no** burn-in path; captions are DOM elements composited by the normal render. Belongs to `video-use-best-practices` |
| Talking-head recut, matte occlusion, 35-identity caption catalog | Separate upstream territory: `skills/hyperframes/references/captions.md` and the registry `caption-*` components |
| Sourcing media (BGM, SFX, stock, logos, background removal) | `skills/media-use/` (141 files), the "Agent Media OS" |
| Authoring new registry blocks/components upstream | `skills/hyperframes-registry/`; contributing upstream is not an adaptation-layer concern |
| Arabic, Persian, Urdu RTL | Hebrew has no cursive joining and no contextual shaping; Arabic-script shaping is a materially different problem and claiming coverage would be worse than declining it |
| Hebrew NLP (nikud restoration, morphological analysis, ktiv male normalization) | Text-preparation concern upstream of the composition; not video |
| Lambda/Cloud Run infrastructure provisioning | `packages/aws-lambda`, `packages/gcp-cloud-run` ship their own CDK/Terraform and docs |
| Kokoro voice tuning beyond "it has no Hebrew" | Once M21 establishes Hebrew is absent, Kokoro voice/speed selection is an English-narration concern |

---

## 4. Authoritative sources

**Upstream repo**, `github.com/heygen-com/hyperframes` @ `018e93a9`, release **v0.10.63**.

| What | Path |
|---|---|
| Composition + `data-*` contract | `docs/reference/html-schema.mdx` |
| Determinism, duration contract, layout rules | `skills/hyperframes/references/format.md` |
| RTL word-row rule | `packages/lint/src/rules/joinedScripts.ts` (`rtl_word_row_missing_dir`, severity `warning`) |
| Repeat-count rule | `packages/lint/src/rules/gsap.ts` (`gsap_repeat_ceil_overshoot`) |
| All lint codes | `packages/lint/src/rules/{core,composition,media,gsap,fonts,captions,adapters,slideshow,textures}.ts` |
| Font resolution + embedding + subset cache | `packages/core/src/fonts/deterministicFonts.ts` (moved from `packages/producer/src/services/` in `b3d2b82fe`, 2026-10-05) |
| Canonical font bytes | `packages/core/src/fonts/fontData.generated.ts` |
| CLI command registry | `packages/cli/src/cli.ts` |
| Render flags + resolution presets | `packages/cli/src/commands/render.ts`, `render/plan.ts`, `utils/renderArgs.ts` |
| `check` flags | `packages/cli/src/commands/check.ts` |
| Transcript / word-timestamp schema | `packages/cli/src/whisper/normalize.ts` |
| Animation adapters + CSS transition families | `skills/hyperframes/references/motion.md` |
| Shader transitions API | `packages/shader-transitions/src/` |
| Audio attributes | `docs/reference/audio-effects.mdx` |
| Registry + config schema | `registry/registry.json`, `docs/schema/hyperframes.json` |
| HTML schema reference | `docs/reference/html-schema.mdx` |
| Node / browser requirements | `packages/cli/package.json`, `packages/producer/package.json` (`engines`), `packages/cli/src/browser/manager.ts` |

**External (nothing upstream covers these):**

| What | Source |
|---|---|
| Bidirectional algorithm, isolates, mirroring | UAX #9, `https://www.unicode.org/reports/tr9/` |
| `<bdi>`, `unicode-bidi`, `dir` | MDN, `https://developer.mozilla.org/en-US/docs/Web/CSS/unicode-bidi` |
| Hebrew-subset font availability | `https://fonts.google.com/?subset=hebrew` and the machine-readable `https://fonts.google.com/metadata/fonts` (`subsets[]` contains `"hebrew"`) |
| Hebrew block is caseless | Unicode Character Database, `UnicodeData.txt`, U+05D0-U+05EA general category `Lo` |
| WCAG 2.1 contrast thresholds (4.5:1 / 3:1) | `https://www.w3.org/TR/WCAG21/#contrast-minimum` |
| External Hebrew TTS voices | ElevenLabs Eleven v3 / v4 (not `eleven_multilingual_v2`); Google Cloud `he-IL-Wavenet-*` / `he-IL-Standard-*` (OpenAI's `tts-1` family shuts down on January 6, 2027) |
