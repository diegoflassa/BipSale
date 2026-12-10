# Modularity audit - BipSale

**Date:** 2026-12-09, at `ea06a27`. **Question:** six `:core:*` modules behind three features - is BipSale past the
sweet spot, where more modules only add complexity?
**Verdict: it is good as it is, with two small corrections.** Four of the six core modules each earn their place with
a concrete reason. One does not: `:core:navigation` is a single 32-line file with a single consumer (B1). One mixes
two unrelated halves with disjoint consumers: `:core:utils` (B2). Neither is urgent, and both are cheap.

**Status: both candidates were carried out on 2026-12-10.** B1 (PLAN_45 Step 10): `Screen.kt` lives in `:app` as
`dev.diegoflassa.bipsale.navigation`, and the module is gone. B2 (Step 11): the spreadsheet half and Apache POI live
in `:core:data`, and `:core:utils` depends on no other project module. The audit itself changed nothing in this
repository. Each candidate is executed only after
the owner approves that candidate in writing; approving one approves nothing else. The operator tracks the candidates
as tasks in the audit plan of the Slotify repository (PLAN_45, Steps 10-11); everything needed to do them is in this
file. Where this audit and this repository's rules disagree, the rules win.

**Source of the principle** (opinion, not a contract): a module exists at every scale - function, class, package,
library. The signals to split are **duplicated code**, **a function or class doing more than one thing**, and anything
**"unwieldy, too glued together"**; past a sweet spot, more modules only add complexity. Every candidate below names
its file, its signal, what it buys and what it costs.

---

## The particularity

Android-only, Hilt, Room, Navigation Compose. Ten modules and about 13,000 lines of production code:
- **`:app`:** 19 files, 2,258 lines. It also hosts the backup, dashboard, export and settings screens.
- **Three features:** `sales` 2,423 lines, `products` 2,455, `history` 1,055.
- **Six `:core:*` modules:** `domain` 960 lines, `data` 1,411, `qrcode` 1,284, `utils` 605, `ui` 530,
  `navigation` 32.

Every feature depends only on `:core:*`, as `ARCHITECTURE.md` requires.

`:core:domain` is a **`java-library`**, so "pure Kotlin, zero Android deps" is enforced by the compiler rather than by
review, and it carries 13 test files. That is the payoff of the fine-grained shape, and the reason the question here
is the opposite of a flat-core repository's.

Builds need the owner's confirmation in the turn (`AGENTS.md` rule 2), so both candidates' verification starts by
asking for it.

---

## B1 - Fold `:core:navigation` into `:app`

**Signal: past the sweet spot.**
- **The module is one file:** `core/navigation/.../Screen.kt`, a 32-line sealed interface of nine route keys.
- **It has one consumer:** `app/.../BipSaleNavHost.kt`. No feature imports it, because features navigate through
  callbacks.
- **`ARCHITECTURE.md` describes a module that does not exist:**
  - line 42 says `:core:navigation` owns `BipSaleNavHost`, which lives in `:app`;
  - line 17 lists `core:navigation` among the dependencies the UI layer may use, and no feature uses it.

**Proposal.**
1. Move `Screen.kt` beside `BipSaleNavHost.kt` in `:app`, as package `dev.diegoflassa.bipsale.navigation`.
2. Change its one import.
3. Remove the `include` and the module's build script.
4. Fix lines 17 and 42 and the module table.

If a feature ever needs typed routes, the module comes back on that signal, not before.

- **Buys:** one module fewer to configure, build and keep documented, and `ARCHITECTURE.md` describes the code again.
- **Costs:** one file, one import, one build script, three lines of documentation. There is no behaviour to break,
  and the compiler checks the import.

## B2 - Send `:core:utils`'s spreadsheet half to `:core:data`, its only user

**Done 2026-12-10**, after the owner's yes. `ExcelExporter` is in `core/data/export/` and `ProductSheet` in
`core/data/product/`, each in its caller's package, with their tests; POI moved with them, and `:core:data` no longer
depends on `:core:utils`. `:core:utils` lost POI, Hilt and `:core:domain`, and `feature/history` its unused
dependency on it. The evidence below is the state before it.

**Signal: "glued together".** `:core:utils` holds two unrelated halves with disjoint consumers.

| Half | Files | Used by |
|---|---|---|
| Spreadsheets | `ExcelExporter.kt` (266 lines), `ProductSheet.kt` (145), with Apache POI, Hilt and the `:core:domain` dependency they need | only `core/data/export/SalesExportRepositoryImpl.kt` and `core/data/product/ProductImportRepositoryImpl.kt` |
| Logging and platform | `logging/LogChunker.kt`, `logging/LogRedaction.kt`, `ContextExt.kt` (`isDebug`) | `:app` (`BipSaleApp.kt`, `logging/ChunkedDebugTree.kt`) |

`feature/history/build.gradle.kts:16` also declares `:core:utils`, and nothing in `feature/history` uses it.

**Proposal.**
1. Move `ExcelExporter` and `ProductSheet`, with `ExcelExporterTest` and `ProductSheetTest`, into `:core:data`, beside
   their only callers in `export/` and `product/`. POI moves with them.
2. Drop from `:core:utils` the POI, Hilt and `:core:domain` dependencies it then no longer needs.
3. Remove `feature/history`'s unused dependency.

- **Buys:** the spreadsheet code sits beside the repositories that use it. `:core:utils` becomes a leaf with no domain
  dependency and no spreadsheet library, which any module can use for its log lines. That is what `LogRedaction` is
  for: today only `:app` calls it, and no production line calls its per-value helpers yet. Whether log lines should
  is a logging question, not this audit's.
- **Costs:** two files and two tests move between modules, and four build-script lines change. Behaviour does not
  change.

---

## Considered and deliberately not done

1. **`:core:domain`.** A `java-library` that the compiler keeps pure is the strongest reason this repository has for
   being fine-grained. Keep it.
2. **`:core:data`.** It keeps Room, the backup files and the image store away from the features, and no feature
   depends on it. Keep it.
3. **`:core:ui`.** The shared theme and components, used by three features and `:core:qrcode`. Keep it.
4. **`:core:qrcode`.** It isolates CameraX and ZXing from code that never scans, and all three features use it. Its
   Pix QR card is QR display, so it belongs there too. Keep it. (`:app` also declares it and imports nothing from it,
   which costs nothing, since `:app` packages every module anyway.)
5. **Turning `:app`'s backup, dashboard, export and settings screens into feature modules.** Each would have a single
   consumer. That is the past-the-sweet-spot direction this audit warns against.
6. **`feature/products/print/`** (label printing) has one consumer and stays where it is.
7. **Merging the three features.** They share nothing beyond `:core:*`, so keeping them apart costs nothing.
8. **`feature/products/ProductListScreen.kt` (697 lines) and `AddEditProductScreen.kt` (610).** Both are already
   split into one function per part, and about 300 of the first one's lines are previews. Their size is a matter for
   the file-size rule the next time they are touched, not a boundary question.
