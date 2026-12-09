# Rongorongo, tested: is the Mamari "lunar calendar" specifically Rapanui?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25011786.svg)](https://doi.org/10.5281/zenodo.25011786)

Rongorongo, the script of Rapa Nui (Easter Island), is undeciphered. The one passage most scholars think they
understand is the "lunar calendar" on tablet Mamari, lines Ca6–Ca9 (Guy 1990; Horley 2011): crescent glyphs
arranged in runs between repeated marker groups. rochal/rongorongo (2026, section 21) rebuilt the structure from the
transliteration and found it does not line up with the name groups of *one* Rapanui night list (Métraux 1940)
better than chance.

This repository asks a sharper, calibrated question, using the 48 East Polynesian night-name lists compiled by
Valério, Tamburini & Corazza (2026, PLOS ONE e0353287; Zenodo 20702913, CC-BY-4.0):
**do the Rapanui lists fit Mamari's run structure better than the other 44 Polynesian calendars do?** If Mamari
encodes the Rapanui month, Rapanui should stand out from the panel. If the structure is generic or accidental, it
should not.

## Result (`src/rr2_calendar.py`, `results/rr2_calendar.json`)

**Statistic.** Take Mamari's 7 run boundaries, using rochal's counting rules: rule C gives 30 nights in runs of 3,6,4,4,5,3,5, and rule A gives 26 crescents in runs of 2,6,3,2,5,3,5. Lay them cyclically on each calendar. Count matches with the calendar's name-group edges (edges of runs of nights sharing a root, such as *kokore 1…6*), taking the best offset. Score each fit against random boundary placements. The Rapanui group edges we derive for Métraux's list (after nights 4, 10, 18, 23, 25, 27) match rochal's.

| rule | Rapanui lists' ranks (of 48) | mean rank | p (Rapanui better than panel) | lists with p < 0.05 |
|---|---|---|---|---|
| C | 20, 21, 38, 47 | 31.5 | 0.85 | 1 (North Cook, Manihiki) |
| A | 24, 26, 27, 46 | 30.75 | 0.82 | 1 (Tuamotu, Hao) |

**Planted positive control.** Replace Mamari's runs with boundaries copied from a Rapanui list's own group edges. The other three Rapanui lists then rank about 5th of 48 on average. If 2 of the 7 copied boundaries are shifted by a single night, they rank about 23rd, which is chance level.

**Reading.** Mamari's run structure shows no exact correspondence with Rapanui night-name groups, and Rapanui calendars fit it no better than Marquesan, Maori, Tuamotuan or Hawaiian ones. The test only detects close boundary agreement, so a loose correspondence, or a calendar reading based on other features (the crescents' shapes, Guy's phonetic complements), is not excluded. This extends rochal's single-list result to a calibrated 48-list panel.

## Also here
- **`src/rr1_parallels.py`: parallel passages with a shuffle null.** These replicate the known families (Pozdniakov 1996; Sproat 2003; Horley 2021; rochal 2026). The H/P/Q texts share 210–250 tokens in exact 6-glyph runs per pair, G/K share 71, and B has small links to G, K, H and Q. In within-text shuffles the null maximum is 0 for every pair.
- **What we did not redo.** The language-versus-mnemonic question and syllabic decipherment attempts are covered with positive controls by rochal/rongorongo (sections 8–13 and 23) and by Korovina (2026, LT4HALA). We found no differentiated test to add.

## Data and credits

- **Transliteration:** kohaumotu.org, by P. Spaelti, after Barthel 1958, CEIPP and Fischer 1997. It is fetched by `src/fetch_corpus.sh` and not redistributed (the site cites fair use).
- **Calendars:** Valério, Tamburini & Corazza 2026 (CC-BY-4.0), parsed from their supplement.
- **Mamari structure:** rochal/rongorongo.

Companion projects: [Linear A, tested](https://github.com/Frostbyrne/linear-a-tested) and [Proto-Elamite, tested](https://github.com/Frostbyrne/proto-elamite-tested). Built with AI assistance (Claude). Code MIT.
