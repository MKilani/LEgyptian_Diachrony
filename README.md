# LEgyptian_Diachrony — word frequency by period

An interactive page that computes word frequencies by period in the browser. Every figure is calculated on the fly from per-text counts, so changing the genre filter or the selected words recomputes both charts.

Live page: `https://<your-github-user>.github.io/LEgyptian_Diachrony/` (after setup below)

## Repository layout

```
index.html                 generated page (built from src/ and data/)
src/template.html          page source (HTML, CSS, JavaScript)
data/site_data.json        per-text counts, genres and period slots
scripts/prepare_data.py    builds data/site_data.json from the raw zip archives
scripts/build.py           injects the data into the template to make index.html
.github/workflows/pages.yml  builds and deploys to GitHub Pages on each push
```

## Publish on GitHub Pages

1. Create a repository named `LEgyptian_Diachrony` and push this folder to it (branch `main`).
2. In the repository, go to **Settings → Pages** and set **Source** to **GitHub Actions**.
3. Push any change. The workflow runs `scripts/build.py` and deploys the site.

If you prefer not to use Actions, run `python scripts/build.py` locally, commit `index.html`, and set Pages to deploy from the `main` branch, root folder.

## Rebuilding the data

Only needed if the raw archives change.

```
pip install -r requirements.txt
python scripts/prepare_data.py metadata.zip texts.zip
python scripts/build.py
```

`metadata.zip` holds one `metadata_text_<id>.txt` file per text (with `$Date` and `$Genre` lines). `texts.zip` holds one `<id>.xlsx` per text, with columns `translit` and `word_transl`.

## Word groups

Grammatical variants can be merged into one entry (Section 2 of the page). Choose forms in the search box, name the group, and click **Create group**. The group is counted as one word in both graphs, and its occurrences are the sum of its members'.

Groups are kept as (gloss, transliteration) pairs, so they survive rebuilds. To keep them permanently, use **Export groups (JSON)** and save the file as `data/word_groups.json`, then rebuild. The build script embeds that file in the page. A word can belong to only one group. Groups are not saved between visits unless exported.

## Concept Slots

Section 3 of the page lists every word group as a **concept slot**, with its member words beneath it. Click a slot's name to add it to both graphs (reigns and dynasties), and click it again to remove it. The section can be collapsed with its heading.

## Method

- **Texts:** 5,257. Each text carries its genre (`$Genre`) and its period.
- **Words:** a word is a pair of transliteration and French gloss (`word_transl`), shown as `gloss : transliteration`, e.g. `sortir : pr` and `sortir : prj.t`. There are 17,180 such pairs. Tokens with no gloss appear as `— : transliteration`.
- **Tokens:** each row with a transliteration is one token. Lacuna markers and sentence notes are not counted.
- **Reigns:** texts whose `$Date` is a king's name (46 reigns), in approximate chronological order.
- **Dynasties:** each dynasty column (17e, 17e–18e, 18e, …, 26e) combines (a) the texts dated directly to that dynasty and (b) the texts dated to its kings, using the mapping in `scripts/prepare_data.py` (`REIGN_DYNASTY`). Two-dynasty interval columns contain only the texts dated to the interval. The 24e column holds only Tefnakht's texts, since no text is dated directly to the 24th dynasty.
- **Excluded from the charts:** texts dated to "Nouvel Empire", "Basse époque", "Ptolémés" or similar, and texts with unknown dates. They still count toward the genre totals.
- **Value plotted:** occurrences of a word in a period ÷ tokens in that period × 100. Periods with no tokens under the current genre selection are left blank.

## Caveats

- Reign dates are approximate and follow a conventional chronology; the reign order is a working order, not a verified one.
- Some reigns have very few tokens (Touthmosis II has 19), so their shares are unstable.
- Glosses are used as recorded, so annotated variants such as `je (P1)` and `je` are separate entries.
- The page loads Chart.js 4.4.1 from cdnjs, so it needs an internet connection.

## Version

Current version: see `VERSION` (shown on the page). Changes are listed in `CHANGELOG.md`. Each release is tagged in Git (`v0.1.0`, …).
