# Modularity audit - BipSale

**Plan name:** Modularity audit - good as it is, with two small corrections
**Mode:** FEATURE - an audit first, then the refactors the owner approved.
**Status:** ✅ Complete 2026-12-10. The audit and its two candidates (B1 and B2) are done and committed.
**Id:** `PLAN_45`. The commits, the CHANGELOG and the documents cite this plan as "PLAN_45 Step N", so the steps keep
those numbers. They are not consecutive, and none is missing.
**Evidence:** [MODULARITY_AUDIT.md](../../analysis/MODULARITY_AUDIT.md) holds the audit itself: each candidate with its
files and lines, what it buys, what it costs, and the list of what was considered and left alone.
**Governed by:** [PLANNING_RULES.md](../../rules/PLANNING_RULES.md) §7, [CORE_RULES.md](../../rules/CORE_RULES.md) and
[ARCHITECTURE.md](../../rules/ARCHITECTURE.md), whose module table Steps 10 and 11 corrected.
**Routing:** Steps 10 and 11 were routed on 2026-12-09 by `Claude Opus 5.5 · Think ON · Effort Extra High`. Steps 3 and
5 keep the routing they had when they ran.

## Task index

| Step | What | Recommended | Fallback | Status |
|---|---|---|---|---|
| 3 | The audit: the repository's particularity, the candidates, and a list of what not to do | `Claude 5.0 Opus · Think ON · Effort Extra High` | `Grok 4.6 · Effort High` | ✅ Done 2026-12-09 (Claude Opus 5.5), `d5cb4c8` |
| 5 | The documents: where an investigation is written, the analysis index, the CHANGELOG | `Claude 5.0 Sonnet · Think ON · Effort Extra High` | `Gemini 3.2 Pro High` | ✅ Done 2026-12-09 (Claude Opus 5.5), `d5cb4c8`; the two rules files' names fixed 2026-12-10, `8bdf175` |
| 10 | B1 - fold the one-file `:core:navigation` into `:app` | `Claude Haiku 5.5 · Think ON · Effort Extra High` | `Gemini 3.8 Flash High` | ✅ Done 2026-12-10 (Claude Sonnet 5.5), `afd5658` |
| 11 | B2 - `:core:utils`'s spreadsheet half to `:core:data`, its only user | `Claude Haiku 5.5 · Think ON · Effort Extra High` | `Gemini 3.8 Flash High` | ✅ Done 2026-12-10 (Claude Sonnet 5.5), `d9ec1b1` |

## Scope

**The question:** six `:core:*` modules behind three features - is BipSale past the sweet spot, where more modules only
add complexity?

**The verdict:** it is good as it is, with two small corrections. Four of the six `:core:*` modules earn their place.
`:core:navigation` was one 32-line file with one consumer (B1), and `:core:utils` held two unrelated halves (B2).

**Out of scope:** any judgement about code quality that is not about a boundary, and a change to the module graph
presented as a finding: the graph is a contract, so such a change is written as a request to change the rule.

### The rules of the audit

- **A finding names a file and a signal, or it is not a finding.** Each candidate cites the file or package, the signal
  it shows, what a split or a merge buys and what it costs. The signals are duplicated code; a function or a class doing
  more than one thing; and anything unwieldy and too glued together.
- **It carries a list of what not to do, and that list is not empty.** Past a sweet spot, more modules only add
  complexity, and an audit that rejected nothing did not look for that spot.
- **The project's rules win** where the principle disagrees with them. [AI_BEHAVIOR.md](../../rules/AI_BEHAVIOR.md) §2
  forbids an abstraction for single-use code, however tempting the split.
- **Meaningful improvements only.** The operator said that "it is good as it is" was an acceptable answer.
- **Nothing is executed without the owner's written yes for that candidate**, and a yes to one is a yes to no other. The
  owner asked on 2026-12-09 for the audit to be read first and the changes proposed after, and that day had every
  candidate saved as a task.
- **No build and no commit without confirmation in the turn** (`AGENTS.md`), so each step's verification started by
  asking for the build.

---

## Steps

### Step 3 - The audit

- **Recommended:** `Claude 5.0 Opus · Think ON · Effort Extra High`. This is the audit's judgement, argued to the bar
  above. An unsupported finding reads like a supported one, and no check here catches it.
- **Fallback:** `Grok 4.6 · Effort High` - the other judgement-tier model, from another provider.
- **Fallback notes:** read `AGENTS.md` and the plan index before the code. The live queue is part of the repository's
  particularity.
- **Do:** write `conductor/analysis/MODULARITY_AUDIT.md`: the particularity first, then the candidates, then the list of
  what not to do.
- **Done when:** every cited path exists, every candidate names a signal, the list of what not to do is not empty, and
  no source file changed.

### Step 5 - The documents

- **Recommended:** `Claude 5.0 Sonnet · Think ON · Effort Extra High`. The text is decided, so the risk is a slip, such
  as misplacing the new rule.
- **Fallback:** `Gemini 3.2 Pro High` - the same tier, another provider.
- **Fallback notes:** load the `rule-placement` skill before adding the line to
  [DOC_GOVERNANCE.md](../../rules/DOC_GOVERNANCE.md).
- **Do:** the row in the material-placement table of DOC_GOVERNANCE §16 that says where an investigation of code is
  written, the audit's row in the [analysis index](../../analysis/INDEX.md), and the CHANGELOG line.

### Step 10 - B1: fold `:core:navigation` into `:app`

- **Recommended:** `Claude Haiku 5.5 · Think ON · Effort Extra High`. One file, one import, one build script, and
  no decision.
- **Fallback:** `Gemini 3.8 Flash High` - the same tier, another provider.
- **Do:**
  1. Move `core/navigation/.../Screen.kt` beside `app/.../BipSaleNavHost.kt`, as package
     `dev.diegoflassa.bipsale.navigation`.
  2. Change the one import.
  3. Remove the `include` and the module's build script.
  4. Fix `ARCHITECTURE.md`: line 17 lists `core:navigation` among the UI's allowed dependencies, line 42 says it
     owns `BipSaleNavHost`, and the module table.
- **Done when:** the module is gone, the build and the tests pass, and `ARCHITECTURE.md` describes nine modules.

### Step 11 - B2: `:core:utils`'s spreadsheet half to `:core:data`

- **Recommended:** `Claude Haiku 5.5 · Think ON · Effort Extra High`. Two files and two tests move to their only
  caller's module, with no decision.
- **Fallback:** `Gemini 3.8 Flash High` - the same tier, another provider.
- **Do:**
  1. Move `ExcelExporter.kt` and `ProductSheet.kt`, with `ExcelExporterTest` and `ProductSheetTest`, into
     `:core:data`, beside `export/SalesExportRepositoryImpl.kt` and `product/ProductImportRepositoryImpl.kt`, and
     move POI with them.
  2. Drop from `:core:utils` the POI, Hilt and `:core:domain` dependencies it no longer needs.
  3. Remove `feature/history/build.gradle.kts:16`, an unused dependency on `:core:utils`.
  4. Keep `LogChunker`, `LogRedaction` and `isDebug` in `:core:utils`. They are for every module's log lines.
- **Done when:** `:core:utils` depends on no other project module, the build and the tests pass, and
  `ARCHITECTURE.md`'s graph names `:core:utils`.

---

## Execution log

### Step 3 - done 2026-12-09 (Claude Opus 5.5)

Ten modules, listed from `settings.gradle.kts` at `ea06a27`, with a clean tree. The one plan then waiting, the fixed PIX
QR (KI-TBD #14), touches settings and Pix, and neither candidate. The audit was written to
`conductor/analysis/MODULARITY_AUDIT.md`. **Verdict: good as it is.** Four of the six `:core:*` modules earn their
place, `:core:domain` above all as a compiler-checked `java-library`. Two small corrections:

- **B1:** `:core:navigation` is one 32-line file with one consumer;
- **B2:** `:core:utils` holds two halves with disjoint consumers, plus an unused dependency in `feature/history`.
- **Do-nothing list:** 8 items.

### Step 5 - done 2026-12-09 (Claude Opus 5.5)

- One row in the material-placement table of DOC_GOVERNANCE §16, the audit's row in the analysis index, and a CHANGELOG
  line per unit.
- **Checked:** `git status` showed `CHANGELOG.md`, `conductor/analysis/INDEX.md` and
  `conductor/rules/DOC_GOVERNANCE.md`, plus the new `MODULARITY_AUDIT.md`, so no source file changed; re-listing the
  modules reproduced 10; every path the audit cites exists; every candidate names a signal.
- **Found, outside the step:** git tracked `conductor/rules/architecture.md` and `conductor/rules/ai_behavior.md` in
  lowercase (`core.ignorecase=true`), while every link says `ARCHITECTURE.md` or `AI_BEHAVIOR.md`, so those links broke
  on a case-sensitive checkout.
  - **Done 2026-12-10 (Claude Opus 5.5)**, `8bdf175`, on the operator's yes: both case-only `git mv`s, contents
    unchanged (hashes checked), with a CHANGELOG line. No tracked link used the lowercase names.

### Step 10 - done 2026-12-10 (Claude Sonnet 5.5), `afd5658`

The owner said yes (2026-12-10) and answered "Continue" to the build question this step starts with.

- **Written:**
  - `Screen.kt` moved from `core/navigation/` to `app/.../navigation/`, package `dev.diegoflassa.bipsale.navigation`,
    beside its one consumer; `BipSaleNavHost.kt`'s import changed and re-sorted for ktlint;
  - `:core:navigation` removed: its folder, its `include` in `settings.gradle.kts` and `:app`'s dependency on it;
  - docs: `ARCHITECTURE.md` (the UI row no longer names `core:navigation`; `:app` owns the routes and
    `BipSaleNavHost`; `:core:utils`, missing from the module table, added - nine modules; the Navigation section and
    the key files point at the new path), README (the module tree had a `:core:di` that does not exist and lacked
    `:core:qrcode` and `:core:utils`), `TEST_COVERAGE.md` (the row removed), `MODULARITY_AUDIT.md` and the analysis
    index (B1 done), `CHANGELOG.md`.
- **Found:** every stack line said "Nav 3", and the app has used Navigation Compose 2.10
  (`androidx.navigation.compose.NavHost`) since its first commit. Corrected in `ARCHITECTURE.md`, `AGENTS.md`,
  `conductor/index.md`, the README and five skills' context comments. The three Nav3 libraries are still declared in
  `app/build.gradle.kts` and imported by no code; left in place, because removing them can move resolved versions,
  and named to the owner.
- **Verification:** `detekt ktlintCheck lint testDebugUnitTest assembleDebug assembleDebugAndroidTest --continue` -
  green, 2m28s; **200 JVM tests in 16 suites, 0 failures**. `:core:domain`, a `java-library` whose `test` task this
  command does not run, does not depend on the moved file.
- **Not run:** no device run - `Screen.kt` carries no test and no instrumented suite was touched; navigation is
  checked by the compiler, the routes being the same nine keys.

### Step 11 - done 2026-12-10 (Claude Sonnet 5.5), `d9ec1b1`

The owner said yes (2026-12-10) and answered "Continue" to the build question this step starts with.

- **Written:**
  - `ExcelExporter.kt` to `core/data/export/` and `ProductSheet.kt` to `core/data/product/`, each in the package of the
    repository that calls it, so both callers lost their import; `ExcelExporterTest` and `ProductSheetTest` moved
    beside them;
  - build scripts: Apache POI moved from `:core:utils` to `:core:data`; `:core:utils` lost POI, Hilt (plugin, runtime
    and compiler), its explicit KSP alias (the library convention applies KSP) and `:core:domain`, and depends on no
    project module; `:core:data` and `feature/history` lost their `:core:utils` dependency, which neither used;
  - docs: `ARCHITECTURE.md` (the graph names `core:utils`; the `:core:data` and `:core:utils` rows), `TEST_COVERAGE.md`,
    the KI index, KI-08 and KI-09 (paths, and KI-08 rule 10's "pulls in no resources", still true of `:core:data`),
    README, `MODULARITY_AUDIT.md` and the analysis index (B2 done), `CHANGELOG.md`.
- **Checked:** no ProGuard rule names POI in any module, and POI still reaches `:app` through `:core:data`, so the
  release classpath is the same.
- **Verification:** the first run failed in `:core:utils:compileDebugJavaWithJavac` on stale Hilt factories
  (`ExcelExporter_Factory.java`, `ProductSheet_Factory.java`) left in the module's generated KSP sources by the
  build before the move: with no processor left, `kspDebugKotlin` is skipped and never clears its output. A clean checkout never has
  them; an incremental build after this change needs `./gradlew :core:utils:clean` once. After that clean, `detekt
  ktlintCheck lint testDebugUnitTest assembleDebug assembleDebugAndroidTest --continue` - green, 1m22s; **200 JVM
  tests in 16 suites, 0 failures**, by class and test name the same 200 as before the move.
- **Not run:** no device run - no instrumented suite was touched.

---

## Left open on purpose

The three Nav3 libraries are still declared in `app/build.gradle.kts` and no code imports them (Step 10). They were named
to the owner and left in place, because removing them can move resolved versions.
