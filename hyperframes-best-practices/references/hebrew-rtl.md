# Hebrew and RTL

HyperFrames handles most of the HTML-to-video pipeline for English out of the box. Hebrew adds four concerns: font loading, text direction, animation mirroring, and the missing Hebrew TTS.

## Fonts

**Declare the Hebrew family with a Google Fonts `<link>` in `<head>`, naming the weights you use.**

```html
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;800&display=swap" />
```

Of the 18 pre-bundled families, 17 have no Hebrew (inter, roboto, montserrat, outfit, nunito, oswald, league-gothic, archivo-black, space-mono, ibm-plex-mono, jetbrains-mono, eb-garamond, playfair-display, source-code-pro, noto-sans-jp, lato, poppins). The 18th, Open Sans, does: its Hebrew subset is fetched at build time, and it passes lint undeclared. Every other Hebrew family goes through the Google Fonts path in `packages/core/src/fonts/deterministicFonts.ts`. Two ways in, checked on HyperFrames 0.10.63 with a 1080x1920 Hebrew composition (face counts measured on 0.8.138):

| What you write | Lint / `check` | Render |
|---|---|---|
| `font-family: 'Heebo'` only | **Error** `font_family_without_font_face`, so `check` exits 1. The layout, motion and contrast passes still run (on 0.8.138 the error skipped them) | A local render still fetches Heebo (9 faces) and embeds it. In distributed renders the fetch is fail-closed: if Google is unreachable the render errors |
| A Google Fonts `<link>` (or `@import`) for the family | Clean | The compiler fetches exactly the linked weights (2 faces for `wght@400;800`), caches the WOFF2s under `~/.cache/hyperframes/fonts/heebo/`, and injects deterministic base64 `@font-face` rules that win over the stylesheet |

Either way the compiler fetches the font from Google at build time (`render` compiles first, so a cold cache needs network); the `<link>` adds no further dependency, because the deterministic faces win over the stylesheet. It is simply the declaration the compiler and the linter both read.

**One declaration covers the project.** From 0.8.222 on, a font declared in the root `index.html` counts for its sub-compositions. Measured on 0.10.63: a sub-composition with no font declaration of its own was lint-clean and rendered in Heebo from the root `<link>`. On an older CLI, or for a scene file you render on its own, add an `@import` at the top of the `<style>` inside its `<template>`:

```html
<template>
  <style>
    @import url("https://fonts.googleapis.com/css2?family=Heebo:wght@400;800&display=swap");
    #root { position: absolute; inset: 0; font-family: "Heebo", sans-serif; }
  </style>
  ...
</template>
```

A licensed non-Google Hebrew face needs your own `@font-face` pointing at a file in the project.

### Hebrew Google Fonts that work

All resolve through the Google Fonts path once declared:

| Family | Character | When to reach for it |
|---|---|---|
| Heebo | Modern sans, widest weight range (100-900) | Default body + display in 2020s Israeli brand videos |
| Rubik | Geometric rounded sans | Product, fintech, startup copy |
| Assistant | Clean contemporary sans | Utility UI, dashboards, technical content |
| Alef | Condensed, high contrast | Editorial headlines, Hebrew-first publications |
| Frank Ruhl Libre | Modernized traditional serif | Long-form, editorial, prestige |
| Noto Sans Hebrew | Neutral pan-Unicode sans | Mixed-script, accessibility fallback |

First compile fetches the WOFF2s; subsequent runs hit the local cache.

### Weight contrast

Hebrew display letterforms carry less visual weight than equivalent Latin glyphs at the same `font-weight`. Where the upstream typography rules call for 300 vs 900 weight contrast, Hebrew benefits from 400 vs 900. Very light Hebrew (100-200) breaks up at video sizes, avoid it for anything smaller than a headline.

## Direction

Set `dir="rtl"` on the composition root div and on Hebrew text containers, and keep `lang="he"` on `<html>`. `dir` on `<html>` itself is safe from 0.8.168 on (upstream removed the lint error `html_dir_attribute_breaks_render` and guards it with a render test; our 0.10.63 render was correct). Before that it could render a black MP4 while previewing fine, so the root div is the placement that works on every version. A sub-composition (loaded via `data-composition-src`) has its `<template>` contents cloned into the host DOM, so it inherits the host's direction in the full render; put `dir="rtl"` on its own root anyway, because a standalone render or snapshot of that file has no RTL ancestor.

```html
<div data-composition-id="hero" data-width="1920" data-height="1080" dir="rtl">
  <div class="scene-content">
    <h1 class="title">כותרת בעברית</h1>
    <p class="subtitle">תת-כותרת מסבירה</p>
  </div>
  <style>
    .scene-content {
      display: flex;
      flex-direction: column;
      justify-content: center;
      width: 100%;
      height: 100%;
      padding: 120px 160px;
      gap: 24px;
      box-sizing: border-box;
      font-family: 'Heebo', sans-serif;
    }
    .title { font-size: 120px; font-weight: 900; }
    .subtitle { font-size: 42px; font-weight: 400; }
  </style>
</div>
```

Apply `dir="rtl"` to each Hebrew text element when the composition also carries English runs, don't rely on the container.

**Word rows: the direction goes on the row.** When each word is its own `inline-block` or flex item (captions, karaoke, word-by-word titles), the row's direction sets the word order. `dir="rtl"` on the spans alone does not. Measured on 0.10.63 with three words in a row that had no RTL ancestor:

| How the words got there | `check` | Render |
|---|---|---|
| Written in the HTML | Warning `rtl_word_row_missing_dir` (0.10.33+), so only `--strict` fails | Reversed |
| Injected by a script | Passes, even with `--strict` | Reversed ("יפה עולם שלום" for "שלום עולם יפה") |
| Either way, `dir="rtl"` on the row or the root | Passes | Correct |

The injected case is how captions are normally built, and nothing automatic catches it. Snapshot a moment when a whole group is visible and read it: `npx hyperframes snapshot --at 2.5`.

## GSAP x-axis mirroring

GSAP tweens do not auto-mirror for RTL. A title animated with `gsap.from('.title', { x: -80, opacity: 0 })` enters from the left in both LTR and RTL layouts. For Hebrew, flip the sign so the entrance matches reading direction:

```js
// Latin (LTR): title enters from left
tl.from('.title', { x: -80, opacity: 0, duration: 0.6, ease: 'power3.out' }, 0);

// Hebrew (RTL): title enters from right
tl.from('.title-he', { x: 80, opacity: 0, duration: 0.6, ease: 'power3.out' }, 0);
```

Same rule for `xPercent`, `translateX` in keyframes, and wipe transitions. Exits mirror too: a Latin title that exits to the right with `x: 40` exits to the left for Hebrew with `x: -40`.

**Directional transitions.** The catalog's push, slide and cover transitions are written in landscape pixels (`x: 1920`, `y: 1080`). In a 1080x1920 Reel those literals are wrong: `x: 1920` overshoots and a vertical push from `y: 1080` starts the incoming scene already on screen. Rewrite them with `xPercent` / `yPercent` (100 or -100). For Hebrew, a horizontal push follows reading direction: the incoming scene enters from the left (`xPercent: -100` to 0) while the outgoing one leaves to the right, the mirror of the LTR template. This is a reading-direction convention, not an upstream rule; pick one direction and keep it for the whole video.

Rotation, scale, and y-axis tweens are direction-agnostic, leave them alone.

## Captions

Always pass `--language he`. With it, the CLI swaps an English-only `.en` model for its multilingual twin before downloading (`initialModelForLanguage`, so `--model small.en --language he` actually runs `small`), and `--engine auto` falls back to Whisper because Parakeet's language list has no Hebrew. Without `--language`, the default model `small.en` forces English and a Hebrew file comes back as English text.

```bash
# Default Hebrew caption pipeline (small is weak on Hebrew word boundaries)
npx hyperframes transcribe narration-he.wav --model medium --language he

# Noisy audio or a music bed
npx hyperframes transcribe narration-he.wav --model large-v3 --language he

# Scaffolding a new portrait project straight from the voiceover
npx hyperframes init promo --resolution portrait --audio narration-he.wav --language he --model medium
```

`--to srt` or `--to vtt` also writes a caption sidecar for the platform upload. `--engine heygen` is a paid cloud option; Hebrew quality there is not something we have tested.

**Hebrew transcript QA before you inline it.** Whisper's Hebrew word boundaries feed every per-word effect directly, and upstream's fragment repair (`mergeFragments` in `packages/cli/src/whisper/normalize.ts`) only knows Latin patterns. If you have the script the voiceover was read from, diff the transcript words against it and fix spelling while keeping each word's `start`/`end`; check that prefix letters (ו, ה, ב, ל, מ, ש, כ) are not split off as separate words; and look for zero- or near-zero-duration words, which flash in karaoke captions.

`transcribe` writes `transcript.json`. The caption composition must carry that data inline as `var TRANSCRIPT = [...]`: a caption composition that `fetch()`es the file is a lint error (`caption_transcript_not_inline`). Mark the caption element `data-track-kind="captions"`; lint flags caption-like rows without it (`caption_track_kind_missing`).

**Reels safe zones.** These findings never change the exit code, `--strict` included, so read the output and get to zero `outside_safe_zone` lines. `check` compares text with the areas TikTok, Instagram Reels and YouTube Shorts leave clear and warns `outside_safe_zone` (all three by default on a 9:16 frame; narrow it with `--safe-zone tiktok`, `reels` or `shorts`). On 1080x1920 the area clear in all three is:

| Edge | Keep text inside |
|---|---|
| Top and bottom | y 288 to y 1248, so a caption's bottom edge is at least 672px from the bottom of the frame |
| Left | x 120 |
| Right | x 888, and only x 780 below y 840, where TikTok's action rail widens |

Hebrew anchors to the right, so it meets that rail first: with an even 160px padding, right-aligned Hebrew was flagged on TikTok and Shorts. Pad the right (inline-start) side by about 300px and the left by 120px. An entrance from the right (`x: 80`) can cross the line mid-tween, so leave room for it or start closer. Mark text that belongs outside, such as a texture word, with `data-layout-allow-safe-zone`. Upstream took the numbers from the platforms' vertical-ad guides on 2026-10-13, and the apps do change.

`--caption-zone` is a different gate: it keeps the OTHER text out of a band you reserve for captions. Content inside `[data-composition-id="captions"]`, `.caption-layer` or `#caption-stage` is exempt. The band below is an example that covers y 1056 to 1248:

```bash
npx hyperframes check --strict --caption-zone "x0=0;y0=.55;x1=1;y1=.65;severity=error;seek=.05,.15,.25,.35,.45,.55,.65,.75,.85,.95"
```

The `seek` list (fractions of the duration) matters: by default the band is checked only at the last frame (`seek=1`). On a 30-second composition (0.8.138) a headline visible from 1s to 4s inside the band passed without `seek` and failed with it. Add the midpoint of any short-lived element the spacing would miss, and mark an intentional lower-third with `data-layout-allow-caption-zone`.

For caption rendering, put `dir="rtl"` on the row that holds the word spans (see Direction above) and make the highlight grow from the right. Use the highlight markup and CSS from `css-patterns.md` section 1 with the origin flipped:

```html
<div class="caption" dir="rtl">
  <span class="caption-word">שלום</span>
  <span class="mh-highlight-wrap caption-word">
    <span class="mh-highlight-bar" id="hl-1"></span>
    <span class="mh-highlight-text">עולם</span>
  </span>
</div>
```

```js
// The bar grows from the right edge toward the left, the way Hebrew is read
tl.fromTo("#hl-1", { scaleX: 0, transformOrigin: "right center" }, { scaleX: 1, duration: 0.3, ease: "power2.out" }, 0.6);
```

**Registry caption components are left-to-right.** After `npx hyperframes add caption-highlight` (or any `caption-*`), the words you paste come out in reverse and `check --strict` says nothing. Set `dir="rtl"` on the component's root, replace its Latin font and font link with a Hebrew one, change `transform-origin` from left to right, and drop letter spacing. Skip `caption-camera-follow` for Hebrew: its script places each word from left to right, so `dir` cannot reorder it. Most of the others are built for 1920x1080, so for a Reel also set the canvas and `data-width` / `data-height` to 1080x1920, fit the text to 660px instead of 1620px, and move the caption group up and centre it between x 120 and x 780, the clear area described above (it sits centred on the frame at `bottom: 140px`, under the platform buttons). Then read a snapshot.

**Start from `init`, then localize it.** The scaffold comes with `lang="en"`, no `dir`, a generic font and tight title tracking. Set `lang="he"`, put `dir="rtl"` on the root div, link the Hebrew font and set `--font-display: "Heebo", sans-serif` (the title reads that variable, so the link alone changes nothing), and set `letter-spacing: 0`.

Word-level timestamps produce better Hebrew captions than phrase-level SRT/VTT, per-word animation effects (karaoke, slam, scatter) depend on accurate word boundaries.

## Voiceover

The built-in `npx hyperframes tts` command is local-only (no provider argument) and uses Kokoro-82M, which does not support Hebrew. `npx hyperframes doctor` checks only the local Kokoro dependencies, so it cannot tell you which cloud voice the media-use engine would pick. It also always exits 0; gate scripts on the `.ok` field of `doctor --json`. Kokoro's 9 phonemizer locales encode in the voice-ID first letter: `a`=American English, `b`=British English, `e`=Spanish, `f`=French, `h`=Hindi, `i`=Italian, `j`=Japanese, `p`=Brazilian Portuguese, `z`=Mandarin.

Two routes for Hebrew voiceover:

1. **The upstream media-use audio engine with Gemini.** Upstream added Gemini TTS on 2026-09-24 as an explicit provider (it is not in the automatic HeyGen, ElevenLabs, Kokoro order). Google's Gemini speech-generation language table lists Hebrew for both `gemini-3.8-flash-tts` and `gemini-3.8-flash-lite-tts`. Per upstream, Gemini infers the spoken language from the text and `lang` selects the transcription language for the word timings it writes to `audio_meta.json`. It needs `GEMINI_API_KEY` or `GOOGLE_API_KEY` (or a service account), and the upstream media-use skill installed (`npx hyperframes skills update`). Don't use the automatic order for Hebrew: the engine's ElevenLabs path is fixed to `eleven_multilingual_v2`, whose language list has no Hebrew.

   ```json
   {
     "provider": "gemini",
     "tts_model": "gemini-3.8-flash-tts",
     "voice": "Kore",
     "lang": "he",
     "lines": [{ "id": "intro", "text": "שלום, היום נראה איך זה עובד." }],
     "bgm": { "mode": "none" }
   }
   ```

   ```bash
   node <media-use skill folder>/audio/scripts/audio.mjs --request ./audio_request.json --hyperframes . --out ./audio_meta.json --only tts
   ```

   We have not listened to the Hebrew output, so have a Hebrew speaker check it, and compare the word timings with the audio.
2. **Any external service**, with the file imported as a normal `<audio>` clip:

| Provider | Hebrew support | Notes |
|---|---|---|
| ElevenLabs | Eleven v3 and v4 list Hebrew; `eleven_multilingual_v2` does not | Pick the model explicitly |
| OpenAI TTS | Hebrew is listed, but `tts-1`, `tts-1-hd` and `gpt-4o-mini-tts` shut down on January 6, 2027 | Don't start a new project on them |
| Google Cloud TTS | `he-IL` Standard and WaveNet voices | Check the voice list for current names |

After generating the file, place it in the composition like any other audio asset:

```html
<audio
  id="narration-he"
  data-start="0"
  data-duration="30"
  data-track-index="2"
  src="assets/narration-he.wav"
  data-volume="1"
></audio>
```

Then run `hyperframes transcribe` against the generated file to produce word-level timestamps for captions.

## Hebrew and English cuts from one composition

To ship a Hebrew and an English version of the same video, declare the swappable text as composition variables (`data-composition-variables` on `<html>`, bound with `data-var-text`) and render each cut with `render --variables` or `--variables-file`; see upstream `docs/concepts/variables.mdx`. Direction does not swap by itself: set `dir` on the text containers for each locale, and mirror the GSAP `x` values as described above. Duration does not swap either: a script or `--variables` cannot change the root `data-duration`, and there is no `--duration` flag. If the two narrations differ in length, edit the root `data-duration` before each render or keep one `index.html` per language.

## Bidirectional text

Hebrew copy frequently mixes in Latin-script brand names, URLs, product names, and numbers. Without isolation, the Unicode bidi algorithm reorders runs and can place punctuation on the wrong side of the Latin token.

Wrap Latin runs with `<bdi>` or apply `unicode-bidi: isolate; direction: ltr` via CSS (`isolate` alone inherits RTL and moves a trailing symbol: "C++" shows as "++C"):

```html
<!-- Hebrew paragraph with an English brand name -->
<p dir="rtl">הצטרפו ל־<bdi>HyperFrames</bdi> עכשיו.</p>

<!-- Hebrew with mixed URL -->
<p dir="rtl">הקוד בכתובת <bdi>github.com/heygen-com/hyperframes</bdi>.</p>
```

```css
/* CSS alternative if you can't modify the markup */
.brand { unicode-bidi: isolate; direction: ltr; }
```

Rendered on 0.10.63 in a `dir="rtl"` paragraph, with and without `<bdi>`:

| Text | Without a wrapper |
|---|---|
| `2025`, `15%`, `₪199`, `10-20`, `03-1234567` | Correct, no wrapper needed |
| `199 ₪` | Correct. Don't wrap it: `<bdi>` moves the shekel sign to the wrong side |
| `-20%`, `*1234`, `+972-50-1234567` | The leading sign moves to the wrong end. Wrap: `<bdi>*1234</bdi>` |
| `10–20` (en dash) | Reads 20 to 10. Wrap it, or use a hyphen |
| `C++`, `Pro+` | The plus signs move to the front. Wrap it |

**Nikud.** Text with vowel points (children's and education videos) needs more line height, about 1.5 or higher, or the points touch the line below. Check it on a snapshot.

**Line-breaking.** Hebrew does not hyphenate. Set `max-width` so a long headline wraps at word boundaries, which the browser already does for Hebrew (`word-break: keep-all` changes CJK breaking, not Hebrew). Never force breaks with `<br>`; for a deliberate one-word-per-line title, give each word its own element.

**Punctuation mirroring.** Parentheses, brackets and quotes are mirrored characters: `(` displays as `)` in an RTL run. Keep the text in a proper `dir="rtl"` container and let the browser mirror them; never hand-swap `(` and `)`. When a parenthetical holds LTR content (a brand, a URL, a number), wrap only that inner content in `<bdi>`.

## Quick checklist

Before rendering a Hebrew composition:

1. Root `<div data-composition-id>` has `dir="rtl"`, and a snapshot of every word-by-word row reads in the right order.
2. The Hebrew family is declared with a Google Fonts `<link>` (or `@import`) and `npx hyperframes lint` shows no `font_family_without_font_face`.
3. GSAP entrance x-values are positive (entering from the right) for Hebrew elements.
4. Mixed-script runs use `<bdi>`, or `unicode-bidi: isolate` with `direction: ltr`.
5. Audio narration file exists; it was generated externally (not via `hyperframes tts`).
6. Transcribe command passed `--language he` (and a multilingual `--model`, `medium` or larger), and the caption composition holds the transcript inline as `var TRANSCRIPT = [...]`.
7. Caption rows have `dir="rtl"`, all text sits inside the 9:16 safe area, and any marker-sweep animation runs right-to-left.
