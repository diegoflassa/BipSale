# Changelog — BipSale

All notable changes to this project. Governed by [`conductor/rules/CORE_RULES.md`](conductor/rules/CORE_RULES.md) — one line per work unit (not per commit), appended to `## Unreleased` in the same turn the work lands:

```
- Categoria: descrição completa (CÓDIGO)
```

The category is a concise Portuguese label (e.g. `Testado:`, `Corrigido:`, `Planejado:`, `Adicionado:`). Omit the `(CÓDIGO)` suffix when no ticket exists. Entries are consecutive — no blank line between them. On a release cut, retitle `## Unreleased` to `## [X.Y.Z] YYYY-MM-DD` and add a fresh empty `## Unreleased` above it.

> Entries before 2026-07-21 were reconstructed from git history after the fact, so they are grouped by month rather than by work unit. Everything from 2026-07-21 onward was written as the work landed.

## Unreleased

- Regra (GRADLE_RULES §28): antes de qualquer instalação num aparelho (`adb install` ou as tarefas de instalação e de teste instrumentado do Gradle), o agente pergunta ao usuário se aquele é o aparelho certo, dizendo o modelo e o número de série que o `adb devices -l` mostra, e depois aponta o comando para esse mesmo aparelho, porque o `ANDROID_SERIAL` pode indicar outro. O `AGENTS.md` repete a regra nas invariantes.
- Regra (GRADLE_RULES §28): a CLI `android` e as ferramentas de linha de comando do SDK (`./gradlew`, `adb`, `emulator`, `apkanalyzer`) passam a ser a via preferida, no lugar de passos manuais no Android Studio, mas só depois de confirmar que o binário `android` está instalado; sem ele, valem `./gradlew`, `adb` e `sdkmanager`. Builds e instalações ou execuções no aparelho seguem a confirmação da CORE_RULES §1.
- Arquivado (PLAN_45): o plano da auditoria de modularidade está concluído e mora agora em `conductor/plannings/archived/modularity_audit_plan.md`, com as tarefas da auditoria e das duas correções (B1 e B2) e o registro da execução. O `conductor/analysis/MODULARITY_AUDIT.md` passou a apontar para ele.
- Regra (CORE_RULES §5.4): a regra das interfaces ganhou uma exceção - uma interface fica com uma única implementação quando o módulo de quem a chama não depende do módulo da implementação: o `:core:data` implementa o que o `:core:domain` declara, e nem o `:core:domain` nem nenhum `:feature:*` dependem dele, só o `:app`. A revisão das 9 interfaces terminou sem mudar código: todas ficam, cada uma com um fake escrito à mão no lugar do Room, do DataStore ou do sistema de arquivos. A skill `interfaces` diz o mesmo, e as duas deixaram de apontar para a revisão
- Refatorado (PLAN_45 Step 11): a metade de planilhas do `:core:utils` foi para o `:core:data`, seu único usuário. O `ExcelExporter` mora agora em `core/data/export/` e o `ProductSheet` em `core/data/product/`, cada um no pacote do repositório que o chama, com o `ExcelExporterTest` e o `ProductSheetTest`, e o Apache POI foi junto. O `:core:utils` ficou só com os ajudantes de log e o `isDebug`, que o `:app` usa, e deixou de depender do POI, do Hilt e do `:core:domain`: não depende de nenhum outro módulo do projeto. O `:core:data` e o `feature/history` deixaram de declarar o `:core:utils`, que nenhum dos dois usava mais. A exportação de vendas e a importação de produtos fazem o mesmo de antes.
- Refatorado (PLAN_45 Step 10): o módulo `:core:navigation`, um só arquivo de 32 linhas com um só consumidor, foi para dentro do `:app`. O `Screen.kt` mora agora ao lado do `BipSaleNavHost.kt`, no pacote `dev.diegoflassa.bipsale.navigation`, e o módulo saiu do `settings.gradle.kts`. As rotas são as mesmas, então a navegação não muda. O `ARCHITECTURE.md` deixou de dizer que o `:core:navigation` era dono do `BipSaleNavHost` e que as telas das features podiam depender dele, passou a listar o `:core:utils`, que faltava na tabela de módulos, e corrigiu a navegação: é o Navigation Compose com rotas tipadas, e não o Nav 3, cujas bibliotecas são declaradas no `:app` e nenhum código usa; o `AGENTS.md`, o `conductor/index.md` e o contexto de cinco skills diziam o mesmo e foram corrigidos junto. O README também tirou da árvore de módulos o `:core:di`, que não existe, e pôs o `:core:qrcode` e o `:core:utils`, que faltavam.
- Corrigido: um `UiText` sem argumentos passava pelo formatador do Android, que roda o `String.format` mesmo sem nada para pôr, e um sinal de porcentagem literal derrubava o app: a mensagem de desconto fora da faixa da venda ("Informe um desconto entre 0 e 100%") lançava exceção nos quatro idiomas em vez de aparecer. O caminho é defensivo - o diálogo de desconto só confirma valores entre 0 e 100 -, mas a falha estava lá. Agora um texto sem argumentos é lido como está escrito, e só um texto com argumentos é formatado; a string ganhou `formatted="false"` nos quatro idiomas, o que também resolve o erro do lint no alemão ("100% ein"). Testes: dois casos novos no `UiTextTest`.
- Adicionado: o ktlint passou a rodar em todos os módulos, pela convenção `ktlint-convention` do `build-logic`, com as regras do `.editorconfig` da raiz (as mesmas do Slotify). Até aqui o plugin era declarado na raiz e nunca aplicado, de modo que não havia a tarefa `ktlintCheck` que o passo de análise estática do CI chama. O `ktlintFormat` arrumou o código que já existia - ordem dos imports, espaço depois do `//`, chaves nos `if`/`else` de várias linhas - sem mudar o que o app faz. O lint do Android, rodado junto, achou dois erros que já existiam nas telas de produtos, que liam o título das etiquetas pelo `context`: agora leem pelo `LocalResources`, que acompanha uma mudança de configuração. E o `:app` pedia a permissão da câmera sem declarar a câmera: o `<uses-feature>` agora a declara obrigatória, exatamente o que o Play já deduzia da permissão, então os aparelhos em que o app instala continuam os mesmos.
- Corrigido: o CI voltou a passar do passo "Unit tests". O `actions/setup-java` instalava o JDK 21 da Temurin, mas o `gradle/gradle-daemon-jvm.properties` pede um daemon Oracle 21, então o Gradle baixava esse outro JDK e rodava nele; o Gradle Doctor viu que o daemon não era o `JAVA_HOME` e derrubou a configuração antes de qualquer teste. O workflow passou a instalar o JDK 21 da Oracle, o mesmo que o projeto pede. Reproduzido aqui com `CI=true`: o build cai com o `JAVA_HOME` na Temurin e o `./gradlew test` passa com ele na Oracle. O passo seguinte, `detekt ktlintCheck`, continua vermelho: o plugin do ktlint não está aplicado em nenhum módulo, então a tarefa `ktlintCheck` não existe.
- Corrigido (PLAN_45 Step 5): o git passou a guardar `conductor/rules/ARCHITECTURE.md` e `conductor/rules/AI_BEHAVIOR.md` com o nome em maiúsculas, como estão no disco e como todo link os cita. Ele os guardava em minúsculas, e num checkout que diferencia maiúsculas de minúsculas esses links quebravam. Só o nome mudou; o conteúdo dos dois arquivos é o mesmo.
- Corrigido: o google-services.json do CI passou a ser conferido. O passo passava o segredo `GOOGLE_SERVICES_JSON_BASE64` pelo `base64 --decode` sem conferir nada, então um segredo nunca definido virava um arquivo vazio e o job morria minutos depois no `processDebugGoogleServices` com "Malformed root json". Agora o `tools/ci_google_services.py` escreve o arquivo: com o segredo definido, ele é decodificado e precisa ser um objeto JSON com `project_info` e `client`, e qualquer outra coisa para o passo com um erro que diz o que o valor contém (não é base64, é o próprio JSON, é UTF-16, foi codificado duas vezes, não é JSON) sem nunca imprimi-lo; sem o segredo, é escrito um marcador que não nomeia nenhum projeto do Firebase, porque os testes, o detekt, o ktlint e o lint não falam com o Firebase. O `tools/test_ci_google_services.py` fixa o comportamento: 15 testes, e duas mutações (o pacote errado e o arquivo vazio de antes) deixaram a suíte vermelha.
- Corrigido: o CI voltou a passar da preparação. O `android-actions/setup-android@v3` pedia o pacote obsoleto `tools`, que o `sdkmanager` não encontra mais, e derrubava o job no passo "Set up Android SDK" antes de o Gradle rodar; o workflow passa a usar o SDK Android que a imagem do runner já traz, aceitando as licenças com o `sdkmanager` dela, e o Gradle baixa a plataforma como antes. As ações também saíram do Node 20, já obsoleto: `checkout`, `setup-java`, `setup-gradle` e `wrapper-validation` na v5.
- Documentado: a auditoria de modularidade (`conductor/analysis/MODULARITY_AUDIT.md`, 2026-12-09), feita só lendo o código, sem mudar nada nele. Está bom como está: quatro dos seis módulos `:core:*` têm motivo concreto, e o `:core:domain` como `java-library` é o maior ganho desse formato. Duas correções pequenas são propostas: levar para o `:app` o `:core:navigation`, um arquivo de 32 linhas com um só consumidor (B1), e mandar a metade de planilhas do `:core:utils` para o `:core:data`, seu único usuário (B2). Nenhuma é executada sem o sim do dono, uma por uma.
- Regra: a tabela de onde vai cada material, na `DOC_GOVERNANCE.md` §16, ganhou uma linha: a investigação do código de outro repositório vai para o `conductor/analysis/` daquele repositório e nunca para este, porque um plano arquivado aqui entra no histórico do git. A mesma linha foi escrita no Slotify (§17) e no Comiqueta (§16).
- Regra: a frase "What is NOT shared" da `CORE_RULES.md` deixou de chamar de Supabase a persistência do Slotify, que apagou essa pilha da árvore, e passou a dizer "REST + encrypted settings" (o que o Slotify usa hoje) ao lado da persistência deste projeto, que não mudou; nenhum arquivo de código mudou
- Regra: uma interface conta como usada quando é exercitada, não só quando é entregue - um fake escrito à mão que substitui uma fronteira que um teste unitário de JVM não atravessa (rede, banco de dados, API da plataforma, relógio) é a segunda implementação; a implementação alcançada por uma sub-interface e a interface estreita de papel que uma classe maior também implementa contam; um fake que só satisfaz uma interface de que nenhum teste precisa não conta; a remoção de uma interface existente é uma mudança à parte, com a busca que mostra que nada a implementa, e a revisão de todas continua no KI-TBD #15 (CORE_RULES §5.4, skill `interfaces`)
- Regra: 200–400 linhas continuam o alvo de leitura; 600 passa a ser o alvo de decomposição, não teto rígido; 601–625 é margem excepcional de 25 linhas só com justificativa concreta de coesão ou legibilidade e não é meta nova; acima de 625 a decomposição na mesma tarefa é obrigatória (AI_BEHAVIOR §9)
- Regra: skills e workflows viram comandos do Claude Code — cada skill de `.agents/skills/` ganha um ponteiro em `.claude/skills/<nome>/SKILL.md` e cada workflow de `.agents/workflows/` um em `.claude/commands/<nome>.md` (`/handoff`, `/clean`), com a `description` da fonte e um corpo que só aponta para ela, nunca cópia nem symlink; workflows só por invocação do usuário (`disable-model-invocation: true`); `check_agent_docs.py` acusa ponteiro ausente, órfão, link errado ou `description` divergente, `test_hooks.py` falha quando os conjuntos diferem, e o Antigravity não lê `.claude/`; sincronizada nos três repositórios (DOC_GOVERNANCE §18)
- Regra: limite de tamanho de arquivo — arquivos de implementação mantidos à mão (código de produção e de teste, scripts, configuração executável) miram 200–400 linhas físicas e nunca terminam uma tarefa acima de 600; arquivo novo, alterado ou legado editado acima do limite é decomposto por responsabilidade na mesma tarefa, sem divisões artificiais, com exceções apenas para gerados, vendorizados, lockfiles e formatos que exigem artefato único; sincronizada nos três repositórios (AI_BEHAVIOR §9)
- Regra: correção de bugs pela causa raiz — antes de alterar uma função, buscar todos os seus chamadores e corrigir onde eles convergem, não só o caminho relatado; sincronizada nos três repositórios (CORE_RULES §26)
- Regra: formato de entrada do changelog sincronizado nos três repositórios — categoria em português, uma linha física por item, sem linhas em branco entre entradas, cabeçalho de release `## [X.Y.Z] YYYY-MM-DD` (CORE_RULES §14)
- **The KI index points at the skills folder that exists.** The Skills heading in `conductor/knowledge/INDEX.md` named `conductor/skills/`, which the move to `.agents/skills/` removed; it now links to `.agents/skills/`, where its rows already pointed
- **Claude 5.0 Opus writes the plan.** Plans are written by `Claude 5.0 Opus · Think ON · Effort Extra High` instead of Grok 4.6, identically in Slotify, Comiqueta and BipSale (PLANNING_RULES §7.1, §25.6; the `planning` and `models` skills). A live plan that still names Grok 4.6 as its planner is re-routed when it is next touched
- **Subagent policy written; none defined here.** DOC_GOVERNANCE §18 allows a Claude Code subagent only when a fresh context is the point. None earns its upkeep in this repository today: the paths where a slip costs money or data are pinned by tests - the whole money path, the migration harness and a Compose suite on every screen - and detekt and ktlint run in CI. The harness score stays at 95% on purpose (AGT-01, AGT-02)
- **Every task names one recommended model, and a fallback only when it matches.** The pool is seven models with fixed configurations - Claude 5.0 Opus, Sonnet and Haiku, Grok 4.6 and 4.2, Gemini 3.2 Pro High and 3.8 Flash High - and replaces the two-Grok pool. A fallback comes from a different provider and is recorded only when its code quality is the same, with fallback notes when it needs extra guidance; otherwise the task says `Fallback: none`. One planning request creates exactly one plan file. KI-10 is the decision guide: three tiers, the same-quality candidates for each model, and an evidence log that corrects them (PLANNING_RULES §7, §7.1, §25.2-§25.6), written identically into Slotify, Comiqueta and BipSale
- **CI runs tests, detekt, ktlint and Android Lint.** `.github/workflows/ci.yml` decodes `google-services.json` from `GOOGLE_SERVICES_JSON_BASE64`; wrapper validation is unchanged. Scanner exclusions for Gradle-blind SNS checks and unused MCP live in `.harness-score.json`
- **Routing is Model · Effort.** Grok 4.6 has no Think toggle; Grok 4.20 Reasoning has reasoning as the model, not a switch (PLANNING_RULES §25.2)
- **Pre-commit is local and two scripts.** `.pre-commit-config.yaml` runs `check_agent_docs.py` on staged `*.md` and `check_secrets.py` on credential shapes. T9 still waits on D4
- **Antigravity hooks exist but stay off.** `.agents/hooks.json` ships `"enabled": false` with guessed `run_command` / `write_to_file` matchers; the scripts now accept those names. T7 Gradle-detection draft is in `conductor/analysis/`; not filed; no score exclusions
- **Plans are one file and two Grok models.** Synthesis no longer writes Sonnet/Gemini sibling editions. **Grok 4.6 writes the plan**; new-task default A is **Grok 4.20 Reasoning**; existing frontier/Opus plans keep A = 4.6 unless a task already names another model (PLANNING_RULES §7.1, §25.6). Active plans retuned; archived left as history
- **The harness gained what it was missing, and the skills became visible to every tool that reads them.** `.agent/` is now `.agents/` - the name Antigravity lists first and the one Codex and harness-score read - so the scanner that saw no skills at all now sees every one. `.env` files are ignored. Claude Code runs committed, tested hooks: a gate that asks before git writes and recursive forced deletes, and before Gradle builds, and a check that reports frontmatter and link problems the moment an AI document is written; the SessionStart hook is a script now instead of an inline one-liner. CI, pre-commit, Kotlin lint rollout, a license and score exclusions stay planned (`conductor/plannings/harness_maturity_uplift_plan.md`)
- **New rule: interfaces only when more than one implementation is already used, or another is highly likely** (CORE_RULES §5.4, the `interfaces` skill), written identically into Slotify, Comiqueta and BipSale. Reviewing every existing interface against it is KI-TBD #15; the review lists each interface with its implementations and a verdict, and shows that list before any code changes
- **The AI surface follows Antigravity's own layout.** Skills moved from `conductor/skills/`, where Antigravity never discovered them, to `.agents/skills/<name>/SKILL.md`; every rule that binds at a recognisable moment became a skill (`logging`, `strings`, `tapguard`, `ki-sync`, `planning`, `models` and the rest), `.agents/rules/` keeps only always-on and file-anchored rules, and session handoff and bootstrap are the `handoff` and `initialize` skills. The new `planning` skill carries every rule for writing a plan or synthesising a META_PLANNING, for any planning request in the chat. File names are identifiers with one convention (DOC_GOVERNANCE §18.2): `AI_BEHAVIOR.md` and `ARCHITECTURE.md` in caps, and each workflow shares one lowercase-hyphen name with its slash command (`/remove-filter`, `/update-kis`, `/rules-status`, `/token-audit`). `AGENTS.md` opens with numbered critical rules naming the skill each one triggers
- **QR labels default to 5 columns per sheet** (was 4), so an A4 sheet carries 25 labels. Raising it exposed that the edit-screen preview and the real-size dialog both built their cell from `QrLabelSheetLayout.a4()` — A4's 4-column auto-fit — rather than the configured count, so the preview would have shown a wider label than the one printed and the dialog would have quoted millimetres that did not match a ruler. Both now build from the configured columns, which is what KI-05 rule 19 always claimed

- **QR label type is smaller, and now configurable.** The product name and the price were set at 13 pt and 17 pt and crowded the code; they drop to 10 pt and 13 pt and each becomes its own setting (6–24 pt) in Settings → label text size. Line height and the price shrink floor derive from the configured size rather than being separate numbers to keep in step (`QrLabelTypography`). The edit-screen preview follows the setting too, so KI-05 rule 19 — the preview is what prints — still holds
- **The label grid and type sizes are carried in a backup.** `qrLabelColumns` was written by no version of the archive, so restoring onto a new device silently reset it to 4; it and both new type sizes now round-trip, and every value is re-clamped on restore because the archive is a file an operator can hand around and edit
- **Importing a spreadsheet asks first.** The overflow item opened the file picker straight away and the rows were written the moment a file came back, with no undo. It now warns that any product sharing a code with a sheet row is overwritten, and only the confirmation opens the picker
- **Room migration harness** (`CORE_RULES` §13, closes KI-TBD #4). `BipSaleDatabase.MIGRATIONS` is the single registry the builder and the test both read, exported schemas ship in the androidTest assets, and `BipSaleDatabaseMigrationTest` walks a seeded v1 database through every registered migration asserting its rows and amounts survive. With the migration path enforced in CI, `android:allowBackup` on release is no longer the open risk KI-TBD #11 described
- **Compose UI tests for the `:app` screens** (closes KI-TBD #6). `ExportScreenContent` and `DashboardScreenContent` were `private` with no test tags; both are now `internal` with tagged nodes and instrumented suites — 6 export cases and 3 dashboard cases, the latter pinning that each of the six cards fires its own callback
- `:feature:sales` instrumented tests had not compiled since the PIX amount toggle landed — `SalesScreenContentInstrumentedTest` never passed `onTogglePixAmount`, so the whole `connectedAndroidTest` surface was failing at compile time rather than reporting
- `LogChunker`'s UTF-8 width boundaries were unnamed numbers and failed `detekt` on `:core:utils`, which failed the whole `detekt` task

- The PIX QR code can now be displayed from the History screen with or without the total value to be paid
- PIX key, merchant name and city are now hardcoded build constants in `PixDefaults` (from the shop's Nubank poster); the Settings screen no longer edits them. A per-sale toggle switches between an amount-carrying QR (default) and a "customer types the amount" mode
- Fixed the auto-applied PIX discount staying when switching to another payment method; it is now stripped unless the operator typed a different value
- The number of columns for printing product QR labels can now be configured in the Settings screen (1 to 6 columns per page)

- **A shipped build emitted no log line at all.** `BipSaleApp` planted a Timber tree only under `isDebug()`, so every filter in `KI-04-LOG-FILTERS.md` was debug-only in practice and a sale that failed at a point of sale left nothing to reconstruct it from. `ReleaseTree` forwards `i`/`w`/`e`/`wtf` and drops `d`/`v` — the gate `LOGGING_RULES.md` §8.6 always described
- Long log messages are split rather than silently truncated at the ~4 KB logcat byte cap, and every piece repeats its `[BipSale][…]` filter so a `grep` returns the whole message (`LogChunker`, §8.7). Applied inside the planted trees, so the `Timber.*` call sites §8.1 mandates are untouched
- `LogRedaction` for CPF, names, contacts and paths (§8.8). Deliberately **no money helper**: §8.3 keeps totals, because a total identifies nobody and is exactly what reconciling a failed sale needs
- New `[BipSale][App]` filter, so a capture says up front whether it is a debug log or a redacted release one
- `Project.getProperties()` in `app/build.gradle.kts` — deprecated, and scheduled to fail outright in Gradle 10 — replaced with `providers.gradleProperty`
- Rule set restructured — split `CORE_RULES.md` by topic into `PLANNING_RULES.md`, `LOGGING_RULES.md`, `UI_RULES.md` and `DOC_GOVERNANCE.md` behind a master numeric index; added log-level policy, reference-document ownership, rule placement, agent-surface parity and single-activation rules; added `.agent/` rule pointers and workflows for Antigravity; `plannings/archived/` is now version-controlled
- Product photos expand to full size on tap, everywhere they appear — product list, product form, cart lines and the product sheet
- The PIX QR code expands to full screen on tap, for a phone that will not read the inline one across a counter
- Fixed the PIX QR disappearing the instant a sale was finalized: the screen now holds the code until the operator confirms the payment came through
- A recorded PIX sale can have its code shown again from the history list, rebuilt from the amount that sale actually charged
- When PIX is picked but not fully set up, the card in the QR's place names the fields that are still empty instead of saying "not configured"
- QR labels print the product name at 13 pt and the price at 17 pt, up from 9 and 12, with the name free to wrap to as many lines as the cell can hold above a still-scannable code
- Label spacing above and below the QR is now provably equal, and half what it was — the reserved name block that caused the gap is gone
- The customer identification screen is optional: turned off, a sale opens straight on the cart and is recorded as anonymous
- The product picker shows the same card as the product list — photo, code, stock and price — instead of a bare name row
- Every input field carries a format hint, including the PIX city (city name only, max 15 characters — no state)
- Products carry a stock quantity, shown on every row and zeroed rows flagged in the error colour
- A finalized sale decrements the stock of every product it sold, in the same database transaction as the sale itself
- QR label runs print one label per unit on hand instead of one per product, with a floor of one so an unstocked catalogue still prints
- The payment method now starts on "select" instead of defaulting to PIX, and a sale cannot be finalized until one is chosen
- New Settings screen: the PIX key, the payee name and city, and a default PIX discount by percentage or by fixed amount
- Choosing PIX at checkout applies the configured default discount, but only when no discount was typed by hand
- Choosing PIX shows a QR code carrying the sale total, so the customer confirms a pre-filled amount instead of typing one; with no key configured the screen says so rather than showing a QR nobody can pay
- The PIX QR follows the cart: any line, discount or quantity change rebuilds the payload from the new total
- Cart lines show the product photo, and tapping one opens a read-only product sheet with its price, quantity, line total and stock, plus a shortcut to the line discount
- Products can be registered in bulk: download an .xlsx template, fill it in, and import it — a bad row is reported by its spreadsheet row number while the good rows still import
- Product photos are attached per product after an import, since a spreadsheet cannot carry them
- Backup and restore now carry the app settings and the stock quantity, both defaulted so an older archive still restores
- Fixed the backup summary card wrapping to its widest line instead of filling the content width, which left it visibly narrower than the buttons above it
- The exported report now ends in a TOTAIS row and carries a Resumo sheet: period, sale count, units sold, average ticket, gross, discounts, net revenue and the take per payment method
- The export logs the totals it wrote and the take per payment method, so a report an operator disputes can be checked against a log capture
- The Excel export now carries the sale date, the sale id, the quantity sold, the per-line discount and the line total, none of which it exported before
- Fixed the Excel export repeating the whole-sale total on every item row, which made summing that column count a multi-item sale once per item; it is now written once per sale
- Fixed an export of sales that carry no lines being reported as a success, which handed the operator a header-only spreadsheet
- Fixed the workbook leaking when a write failed part-way through
- Pinned the export flow in `HistoryViewModel` with seven tests covering nothing-to-write, destination-before-write, scope filtering, an orphan destination, cancellation and a write failure
- Catalogued the `[BipSale][History]` log filter, which was emitted but missing from KI-04, and logged the export destination so a file the operator cannot find is diagnosable
- Cart and checkout now derive every total from one domain function, rounded to cents, so the amount displayed and the amount persisted cannot disagree
- Sale-level discount is editable: the bottom bar opens a dialog that refuses anything outside 0-100 instead of accepting it silently
- Per-item discounts, by percentage of the line or by a fixed amount off it, shown on the line with the original price struck through
- Products can be added to a sale by picking from the registered catalogue or by typing a code, not only by scanning a QR label
- A typed or picked code that matches no product is refused rather than rung up as a zero-priced line
- Checkout emits `[BipSale][Sale][CHECKOUT]` breadcrumbs for every cart change and every finalize leg, carrying counts and totals but never a customer field
- Every screen now uses one shared header with a back arrow, keeping its existing title
- detekt runs on every module via a `detekt-convention` plugin rather than only `:app`, and the whole project is clean
- Test coverage extended from 2 modules to all 10 (31 tests to 182), covering the money path, repository failure paths and every ViewModel
- Fixed the history search racing itself: an abandoned query could still overwrite the list with results for a query the field no longer held
- Fixed `UiText.StringResource` comparing by array identity, which made any state holding one look changed on every emission
- Fixed the Excel export writing column indices independently of its header row, so a column change could file values under the wrong heading
- Fixed the Excel export writing to invisible app-private storage on the main thread with no feedback; it now opens the system document picker, writes off the main thread, and shows a snackbar on success, failure or empty data
- Extracted the customer-info screen's hardcoded strings into resources across all four locales
- Aligned `conductor/` structure and rules with the shared cross-project reference layout
- Added seven AI-code-review rules to `conductor/rules/`: cancellation re-throw, named seam interfaces over lambdas, selective saved state, ViewModel-side derivation, `IconButton` for icon-only actions, Material 3 over a hand-rolled `Box`, enum over an all-object sealed hierarchy
- Product image upload: pick a photo from the gallery, downscaled and stored in app-private storage, shown on the edit screen and on product list rows (placeholder icon when absent)
- QR code labels now carry the product name above the code and the price below it
- Batch QR label printing: print all or a selected subset of product labels as a real multi-page document — 20 labels per A4 sheet in a 4x5 grid with dashed cut borders, re-fitting itself to any other paper size chosen in the print dialog, with page-by-page preview and "Save as PDF" from the system print UI
- Fixed batch printing allocating a full-page bitmap per page and concatenating them into one image, which exhausted the heap past a single page and squashed every sheet onto one page at unscannable size
- Fixed a price typed with a comma decimal separator being saved as R$ 0,00; the price is now parsed for both separators, rejected at the domain boundary when not greater than zero, and flagged inline on the form
- Fixed image import, image copying and per-row file existence checks running on the main thread
- Fixed a re-picked product image showing the previous photo, product codes with filesystem-illegal characters breaking image storage, and image files outliving the products that referenced them
- Product images are addressed by file name rather than absolute path, so a backup restore or a secondary user profile no longer orphans every image
- Guarded the label grid against a paper size smaller than one cell, which previously hung the print request in a loop that never advanced
- Extracted `ProductItem`, `ProductThumbnail` and `ProductImagePicker` into their own component files, added test tags and the loading/empty/error states to the product list
- Added unit coverage for price parsing, product save validation, and A4 label sheet pagination, plus instrumented coverage for image import, downscaling, file naming and deletion (31 tests, the project's first)
- Fixed product image import rejecting every photo: bounds decoding runs with `inJustDecodeBounds`, where `decodeStream` returns null on success, and the null check was bound to that result instead of to the input stream
- Fixed the add/edit product screen discarding every snackbar and print request, which made the failed image import look like nothing had happened at all
- Every image-import failure branch now logs what it saw, so the same class of failure is diagnosable from a log capture
- QR labels print the product name at 9 pt and the price at 12 pt, up from 6.5 and 9, with a reserved two-line name block so every code lands at the same offset across a sheet
- Long product names wrap to a second line and ellipsise beyond it; the price is never wrapped, shrinking to fit down to a 9 pt floor instead
- Tapping the label on the product form opens it at true printed size, measured from the panel's physical pixel pitch, with its dimensions in millimetres and a close button
- Removed the dead `:feature:qrcode` module — a duplicate of `QrScannerView`, `QrCodeAnalyzer` and `QrGenerator` that nothing depended on and that built on every compile
- Removed committed IDE build output that shadowed the real sources (`core/domain/bin`, `core/domain/model`, `core/domain/repository`, `build-logic/bin`)
- Dropped six module dependencies that were declared but never imported, including `:core:data` from the feature modules, which the layering rules say must not see the data layer at all
- Removed orphaned string resources and cleared every deprecated API the compiler was flagging: `hiltViewModel`'s moved package, `ContextCompat.startActivity`, `Icons.Filled.ArrowForward`, and `window.statusBarColor`
- Fixed the status bar using dark icons on the dark theme, which made them invisible — the light-appearance flag was set to `darkTheme` rather than its inverse
- Redesigned the QR scanner: full-screen camera with a dimmed overlay and a framed scan window, corner brackets, an animated sweep line, a torch toggle on hardware that has a flash, an explicit close button, and an on-screen aiming hint
- Fixed the scanner rendering as a letterboxed rectangle floating over the sale — the dialog kept the platform's default inset width, so `fillMaxSize` only filled the constrained window
- Fixed a scanned code being reported once per decoded frame: between the first hit and the scanner closing, further frames added duplicate items to the cart. The first decode now latches
- Fixed the camera rebinding on every recomposition; it now binds once and unbinds on dispose, and reports failures instead of printing a stack trace
- A successful scan gives haptic feedback, since at a counter the operator is looking at the product rather than the screen
- Backup and restore: a Backup entry on the dashboard writes every product, sale, sale item and product image into a single .zip, saved through the system document picker (Google Drive, device storage, anywhere else installed) or handed straight to the share sheet
- The archive carries a described JSON manifest rather than a copy of the SQLite file, so an older backup can still be read after the schema moves on instead of making Room abort on the identity hash
- Restore is confirmed against the archive's own manifest, read before anything is touched: product, sale, item and image counts, when it was created and which app version wrote it, alongside what is about to be replaced
- Restore applies in a single transaction and replaces rather than merges, so a half-applied archive cannot leave sales pointing at products that were never written
- Extracted every remaining hardcoded UI string in the dashboard, export, history and sales screens into per-package resources, and added full en/es/de translations across app, history, sales and products (110 keys per locale, verified in parity)
- Fixed the payment method dropdown showing the stored wire name (`CREDIT_CARD`) instead of the translated label
- Print now requests portrait A4 explicitly: `ISO_A4` alone carries whatever orientation the print service last used, so a landscape page produced a rotated grid. The adapter also normalises the chosen media to portrait, and logs the size it resolved
- `android:allowBackup` is now per-variant: off on debug so local schema churn is not resurrected by a restore, on for release
- Fixed Auto Backup restoring a pre-rename `bipsale_database` onto a fresh install, which made Room abort on the identity-hash mismatch and crash every screen that opened the database, surviving even a full uninstall
- Room now exports its schema (`exportSchema = true` + `room.schemaLocation`), unblocking the migration harness `CORE_RULES` §13 requires
- Fixed detekt failing on `:app` (wildcard imports, missing trailing newlines, over-long nav host) and taught it that `@Preview` functions are not dead code
- Documentado: o pool de modelos passou a 23 e ganhou o tier T0 (`GPT-6 Astra`, só para problema muito difícil e sempre com fallback T1 de outro provider), com GPT-6, Claude 5.5/5.1/4.x e Haiku 4.5 atribuídos a tiers e a tabela de fallback regerada
- Adicionado: skill `log-analysis` para análise somente leitura de logs grandes, com dicas de leitura (recomendação): nome do arquivo, filtro do app de baixo para cima ou a partir do último `PROCESS STARTED`, leitura sem filtro quando necessário
- Documentado: o pool de modelos passou a 26 com um Grok por linha Claude, escolhido pela versão: `Grok 4.7` no tier T1 (Opus), `Grok 4.5` no T2 (Sonnet) e `Grok 4.3` no T3 (Haiku), com a tabela de fallback regerada e o carimbo da KI de seleção renovado
- Documentado: o pool de modelos passou a 14, com os Claude como modelos principais de cada tier (`Claude Opus 5.5`, `Claude Sonnet 5.5`, o novo `Claude Haiku 5.5` e `Claude Fable 5.1` no tier T0) e os demais modelos do mesmo tier como opções de fallback (`Grok 4.7`, `Grok 4.5`, `Grok 4.3`, `GPT-6.1 Sol`, `GPT-6 Luna`, `GPT-6 Astra` e os Gemini), mantendo só a versão mais recente de cada linha dentro de cada tier, com a tabela de fallback regerada

## Reconstructed history (before 2026-07-21)

Rebuilt from git history; grouped by month because the per-work-unit record did not exist yet.

### 2026-06

- Consolidated the `conductor/` rule set and added the skills catalogue, workflows and templates
- Applied the strict Timber log-filter convention across the app (REMEDIATION-01)

### 2026-04

- Resolved dependency and import conflicts in `:core:qrcode`
- Tuned Gradle JVM args for a 32 GB machine (G1GC) and bumped the version catalog

### 2026-03

- Refactored Products and Sales onto Clean Architecture with explicit use cases
- Overhauled the README with project specs and development guidelines

### 2026-02

- Initialised the Conductor documentation framework
- Consolidated agent infrastructure and the build environment

### 2026-01

- First working app version
- Migrated to AGP 9.0; fixed the Kotlin DSL, configuration cache and KSP setup
- Fixed the Compose compiler, ProGuard rules and BuildConfig configuration
- Fixed a serialization crash in `:core:navigation`
