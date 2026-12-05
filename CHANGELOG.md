# Changelog

All notable changes are recorded here. Versions follow [semantic versioning](https://semver.org/): MAJOR for changes that alter the data or method, MINOR for new features, PATCH for fixes. The version lives in `VERSION` and is shown on the page.

## 0.5.1

- Added the first word groups (hand_1–hand_5, head_1–head_3; 8 groups, 18 forms) to `data/word_groups.json`, embedded in the page at build time.

## 0.5.0

- New collapsible section "3. Concept Slots" listing each word group and its member words.
- Clicking a slot's name adds it to both graphs, or removes it if it is already there.
- Sections renumbered: 4 Display options, 5 Reigns, 6 Dynasties.

## 0.4.0

- Word groups: merge grammatical variants into one entry. Groups are created on the page, counted as one word in both graphs, and can be exported to and imported from JSON (`data/word_groups.json`, embedded at build time).
- Groups are stored as (gloss, transliteration) pairs so they survive data rebuilds.
- Sections renumbered: 2 Word groups, 3 Display options, 4 Reigns, 5 Dynasties.

## 0.3.0

- Dynasty columns now include the texts dated to each dynasty's kings. Each reign is mapped to its dynasty in `REIGN_DYNASTY` (scripts/prepare_data.py).
- Added a 24e column (Tefnakht).
- Two-dynasty interval columns still contain only texts dated to the interval.

## 0.2.0

- Display option: percentages can be computed over all tokens in the period (default) or over the combined occurrences of the selected words only, so the selected words sum to 100% in each column.
- Display option: mirror the word selection between the reign and dynasty graphs (selections are merged when switched on).
- Options section added; sections renumbered.

## 0.1.0

- First public version.
- Word frequency by period for reigns (46 slots) and dynasties (13 slots: single dynasties and two-dynasty intervals in the order 17e, 17e–18e, 18e, …).
- Words are (French gloss, transliteration) pairs, 17,180 entries, shown as `gloss : transliteration` and sorted French-first.
- Genre filter from `$Genre` in the metadata (44 genres); both charts recompute in the browser.
- Column headers show texts and tokens per period under the current selection.
- GitHub Pages deployment via GitHub Actions.
