# Nuclear tests 1949-11-01 to 1957-12-31: sources and method

File: `data/nuclear_tests_1949_1957.csv` (176 rows, one row per test).
Built by `src/build_nuclear_list.py` (run `python3 -I src/build_nuclear_list.py`) from the raw pages in `data/raw/nuclear/`. The public release does not redistribute those page captures (Wikipedia
wikitext and the DOE/NV-209 PDF); `src/fetch_nuclear_sources.py` downloads them again (titles in
`data/nuclear_source_pages.tsv`), and the SHA-256 of our 2026-12-13 copies are in `data/SHA256SUMS_ALL.txt`. Current
Wikipedia pages may differ from ours.
Built 2026-12-13.

## Counts

| | tests | distinct UTC dates |
|---|---|---|
| USA | 111 | 107 |
| USSR | 49 | 48 |
| UK | 16 | 16 |
| All | 176 | 170 |

The per-country date counts add up to 171 because one date has tests from two countries: 1957-09-14 (UK Antler 1/Tadje and US Plumbbob Fizeau).
Six dates have more than one test.

Inside 1949-11-19 to 1957-12-19: 175 tests on 169 distinct UTC dates (the only test dropped is the Soviet test of 1957-12-28).

Inside 1949-11-19 to 1957-04-28 (2,718 days, the span that matches 2,718 daily observations in Bruehl & Villarroel 2025):

| selection | distinct dates |
|---|---|
| all tests, UTC date | 125 |
| all tests, local date | 125 |
| no underground/cratering shots, UTC date | 123 |
| also no zero-yield safety shots | 119 |
| union of UTC and local dates | 152 |

UTC and local dates give the same count but not the same set of days. 32 tests have a local date one day off from UTC: 27 at Enewetak/Bikini, plus Hurricane, Totem 1 and 2, Buffalo 4/Breakaway, and Saturn.

## Sources

1. **English Wikipedia per-series pages**, wikitext from the MediaWiki API (`action=parse&prop=wikitext`), saved as JSON in `data/raw/nuclear/`.
   Their tables give the UT date and time, a local time zone, coordinates, delivery, and yield. They are compiled from the CMR Nuclear Explosion Database (Yang, North & Romney 2000), DOE/NV-209, RFNC-VNIIEF (1996) *USSR Nuclear Weapons Tests and Peaceful Nuclear Explosions 1949 through 1990*, Sublette's Nuclear Weapon Archive, and Johnston's Archive.
   - USA: Operation Ranger, Greenhouse, Buster–Jangle, Tumbler–Snapper, Ivy, Upshot–Knothole, Castle, Teapot, Wigwam, Project 56 (nuclear test), Redwing, Project 57, Plumbbob, Project 58/58A. Hardtack I was fetched and is all 1958, so it adds nothing. Operation Sandstone (1948) was fetched and falls outside the window.
   - USSR: "1949–51 Soviet nuclear tests", "1953 ... 1957 Soviet nuclear tests". The summary page "List of nuclear weapons tests of the Soviet Union" was used only to find these pages. The first Soviet test (RDS-1, 1949-08-29) is before the window.
   - UK: Operation Hurricane, Operation Totem, Operation Mosaic, "British nuclear tests at Maralinga" (Buffalo 1956 and Antler 1957), Operation Grapple (Grapple 1-3 and Grapple X in 1957; Grapple Y/Z are 1958 and are dropped).
2. **DOE/NV-209 Rev. 16 (September 2015)**, *United States Nuclear Tests, July 1945 through September 1992*, https://www.osti.gov/servlets/purl/1351809.
   PDF in `data/raw/nuclear/doe/DOE_NV-209_Rev16.pdf`, with text extracted by pypdf in `DOE_NV-209_Rev16.txt`.
   The document says every date and time in it is GMT, converted from local time.
   Its tests 7 to 117 are the 111 US tests in this window, the same 111 found on Wikipedia.

For US rows, **DOE/NV-209 is authoritative**: `date_utc`, `time_utc`, `lat`, and `lon` come from DOE, while `type` and `yield_kt` come from Wikipedia. Those rows list both URLs in `source_url`.
USSR and UK rows come only from Wikipedia.

## Columns

- `date_utc`, `time_utc`: UT/GMT. The time is HH:MM, cut down from seconds and not rounded. It is blank when the source has no time.
- `local_date`: the local calendar date of the detonation (see the next section). For Hurricane it is the published AWST date.
- `type`: one label taken from the Wikipedia delivery field. `atmospheric` means the source gives no detail beyond that (six Soviet 1954 shots). `underground` covers shafts, tunnels, and the two shallow cratering shots (Buster-Jangle Uncle and Teapot ESS). `artillery` is Upshot-Knothole Grable (280 mm gun). `rocket` is John (air-launched) and the two Soviet Kapustin Yar shots.
- `yield_kt`: kilotons. Tons and megatons are converted. A range is given as its midpoint. Values with a "less than" sign are entered at the bound, for example Soviet #15 at 0.001. Safety shots listed as "no yield" are 0.
- `data/raw/nuclear/_parsed_debug.csv` keeps the raw delivery and yield text, the Wikipedia date and time before DOE replaced them, and the DOE match note for each row.

## Local date conversion

The local date is the UTC date and time plus a fixed standard offset for the site:

| site | offset used | note |
|---|---|---|
| Nevada Test Site, and Wigwam off California | UTC-8 (PST) | No US test moves to a different local date if PDT (UTC-7) is used instead. Saturn (00:59 UT 10 Aug 1957) is local 9 Aug under both. Pascal-A (08:00 UT 26 Jul 1957) is local 26 Jul under both. |
| Enewetak and Bikini | UTC+12 | Wikipedia lists MHT +11 for 1951-56. The test-era convention is +12 (Bravo: 06:45 local 1 Mar 1954 = 18:45 UT 28 Feb). No row has a UT time where +11 and +12 give different dates. Most Pacific shots fire 17:00-24:00 UT, so the local date is one day after the UTC date. |
| Semipalatinsk | UTC+6 (ALMT) | From the Wikipedia tables. The other Soviet sites use the offsets in their tables: Totskoye +5, Kapustin Yar +5, Novaya Zemlya +3 (MSK). |
| Monte Bello Islands | UTC+8 (AWST) | |
| Emu Field and Maralinga | UTC+9.5 (ACST) | Totem 1 and 2 and Buffalo 4 fall on the next local day. |
| Malden and Christmas Island (Grapple) | UTC-10 | The 1957 Grapple shots fired 17:47-19:41 UT, so the local date matches the UTC date under any offset from -9 to -11. |

When the time is unknown (31 Soviet rows), `local_date` is set to the published date, which equals `date_utc`.

## Uncertain rows

- **31 Soviet tests have no time** (1953-08-12 RDS-6s "Joe 4"; 1953-09-03, -09-08, -09-10; 1954-09-29, -10-01, -10-03, -10-08, -10-19, -10-23, -10-26; 1955-08-05, -09-21 unnumbered, -11-22 RDS-37; 1956-02-02, -03-25, -08-30, -09-02, -09-10, -11-17, -12-14; 1957-01-19, -03-08, -04-03, -04-06, -04-10, -04-12, -04-16, -08-26, -09-13, -12-28).
  The date is as published in RFNC-VNIIEF and Wikipedia, probably in Moscow or local time. A test fired before 06:00 ALMT would fall on the previous UTC day. Soviet tests with known times fired 00:15-09:00 UT, mostly in the local morning, so most of these dates are probably right in UTC, but this is not verified.
- **Soviet "unnumbered #1", 1955-09-21, Semipalatinsk, no yield.** It is listed on Wikipedia but is not in the official numbered list (it is one of the fizzles noted on the summary page). It shares a date with test #22 (Novaya Zemlya underwater), so it does not change the date count.
- **Redwing Blackfoot and Flathead.** Wikipedia gives 1956-06-11 18:26 UT. DOE/NV-209 gives 06/12/1956 18:26 GMT. The CSV follows DOE (UTC 06-12, local 06-13). The two sources disagree by one day. Other compilations commonly give 11 June (UT) / 12 June (local), so DOE may have recorded the local date as GMT. This affects one date in the counts.
- **US times that differ between Wikipedia and DOE by 10 minutes or more.** DOE was used: Greenhouse Dog, Easy, George, and Item are about 1 h later in DOE; Teapot Moth, Tesla, Turk, ESS, Apple-1, Post, MET, and Apple-2; Redwing Inca (21:56 vs 21:26); Plumbbob Doppler (12:00 vs 12:30); Project 58 Pascal-C (22:15 vs 20:15). None of these changes a UTC date. Most other differences are 1 minute, from truncated seconds.
- **Approximate coordinates.** The 1957 Soviet rows and some 1953-56 Soviet rows have no exact location ("~" on Wikipedia). They get pro-forma site coordinates: Semipalatinsk Ground Zero 50.4 N 77.8 E, Chyornaya Guba 70.70 N 54.60 E, Sukhoy Nos 73.75 N 54.50 E, and Kapustin Yar (launch site, not detonation point) 48.57 N 45.90 E. Grapple 1-3 use the Wikipedia pro-forma point off Malden Island.
- **Grapple local times.** Wikipedia gives no local time zone for Grapple. The date is not affected (see above).
- **Yields.** These are the estimates from the Wikipedia tables, which sometimes differ slightly from DOE/NV-209 yield ranges. Grapple 1, 2, and 3 are 300, 720, and 200 kt, and Grapple X is 1.8 Mt (Wikipedia).

## Comparison with Bruehl & Villarroel 2025

Bruehl & Villarroel (Sci. Rep. 15, 34125, doi:10.1038/s41598-025-21620-3) report above-ground tests by the US, USSR, and UK on 124 days out of 2,718 observation days.
2,718 days is exactly 1949-11-19 to 1957-04-28 inclusive, so their window ends 1957-04-28, not 1957-12-19.
In that window this list gives 125 test dates (UTC or local), or 123 after dropping the two cratering shots (Buster-Jangle Uncle, Teapot ESS).
That is within one or two of 124.
The remaining difference could come from:
- whether shallow cratering shots count as above-ground;
- whether the zero-yield Project 56/57 and Coulomb-A safety shots are included (dropping them gives 119);
- the Blackfoot/Flathead date;
- the Soviet unknown-time dates;
- UTC versus local dates. The counts match, but the set of days does not. The union of the two has 152 days, so a mix of conventions would give a larger number.

To 1957-12-19 the count is 169 dates, because Plumbbob and the 1957 Soviet and UK series add many tests after April 1957.
