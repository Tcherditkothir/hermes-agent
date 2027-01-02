# Politique de maintenance — fork V1K de Hermes Agent (`v1k/fleet`)

Ce dépôt = fork `Tcherditkothir/hermes-agent` de `NousResearch/hermes-agent`.
Notre version publiée = branche **`v1k/fleet`** (tags `v1k-<upstream>-<n>`).

## Règles

1. **Jamais de montée pleine** (`hermes update --yes` remplace l'arbre : c'est ce qui a cassé le Pi
   le 2026-12-17). On lit upstream, on **choisit** les commits, on les porte.
2. **Nos commits d'abord** : les correctifs V1K (kanban flotte, etc.) vivent en tête de
   `v1k/fleet` et ne sont jamais écrasés. Un commit upstream qui les touche se porte à la main.
3. **Ce qu'on porte** (critères) : sécurité, gateway/sessions, kanban, providers, correctifs qui
   touchent un bug qu'on a vu. Le reste attend.
4. **Avant de livrer** : `python3 -m py_compile` sur chaque fichier touché, tests ciblés, puis
   la liste **T1..T21** du plan de montée
   (`LSB/_2_Dossiers/_AGENTS/ANALYSES/2026-12-17-plan-maj-hermes-pi.md`) — au minimum
   version/Python, gateway unique, 9 bots, dispatcher, PONG.
5. **Une prise = un commit + un tag** (`v1k-<upstream>-<n>`). Sauvegarde avant (branche + copie
   `state.db` sur ZMedia).
6. **Rollback** : branche précédente ; dernier filet 0.16 = `local/kanban-fleet-0.16` (2bba921f,
   présente seulement sur le Pi, pas publiée).

## Où c'est déployé

- Pi : `~/.hermes/hermes-agent` (checkout sur `v1k/fleet`). C'est la référence en service.
- Fork : `https://github.com/Tcherditkothir/hermes-agent` (branche `v1k/fleet`).
  ⚠ La clé SSH du Pi est une deploy key du repo `v1k1-pi` → **elle ne peut pas pousser sur le
  fork** ; le push se fait via BigB (compte `Tcherditkothir`), ou en ajoutant la clé du Pi en
  deploy key (write) sur le fork.
- Remote `fork` ajouté dans le checkout du Pi (https, lecture) ; `origin` reste upstream.

## Veille upstream

Sauron (projet *Maintien Hermes-V1K1*, `sauron=ON`) surveille les releases/commits
`NousResearch/hermes-agent` et propose les candidats au cherry-pick par carte.

## Journal des passes

| Passe | Date | Fenêtre | Lot | Tag |
|---|---|---|---|---|
| 1 | 2026-12-19 | v1.0.6 → v1.0.7 | 10 ports (PR 171388…172168) | `v1k-1.0.7.1` (`6e9c8fdba1f`) |
| 2 | 2026-12-20 | v1.0.7 → v1.0.8 | 17 ports (PR 170912…173056) | `v1k-1.0.8.1` (`da83893abc1`) |
| 2bis | 2026-12-21 | issues fork #1/#2 | `gateway/shutdown_forensics.py`, `gateway/run.py`, `plugins_transaction.py` | `v1k-1.0.8.2` (`c573bfcf003`), `v1k-1.0.8.3` (`409ed86a53b`) |
| hors veille | 2026-12-21 | carte t_337ab39c | garde-fous kanban délégation worker (`tools/kanban_tools.py`) | `v1k-1.0.8.4` (`7b02600f097`) |
| 3 | 2026-12-21 | v1.0.8 (`a6a705983d`) → main `db230aed6d41` (356 commits) | 12 ports (approval gate ×8, redaction Slack, ledger usage ×3, one-shot délégation) + fixture test `barestop` | `v1k-1.0.8.5` |
| 4 | 2026-12-22 | main `db230aed6d41` → main `9d3cb1c5457a` (785 commits ; 439 flotte triés un à un) | 18 ports (gateway ×4, state.db/FTS ×1, plugins/providers ×3, CLI ×5, agent ×2, perf ×3) | `v1k-1.0.8.6` |
| 5 | 2026-12-23 | main `9d3cb1c5457a` → main `daade848aa69` (826 commits ; 434 flotte triés un à un) | 21 ports (kanban ×3, skills ×4, mémoire ×3, gateway ×3, agent ×3, CLI ×1, dashboard ×1, outils ×1, computer-use ×1, auth ×1) + adaptation `MemoryStore.committed_version` (méthode de `f318437eddc`, hors fenêtre) | `v1k-1.0.8.7` |
| 6 | 2026-12-24 | main `daade848aa69` → main `b59bd9698df` (343 commits ; 197 candidats flotte triés un à un) | 13 ports (kanban ×1, execute_code ×1, gateway ×1, api-server ×1, files ×1, agent ×2, sessions ×2, skills ×2, pm ×1, curator ×1) | `v1k-1.0.8.8` |
| 7 | 2026-12-25 | main `b59bd9698df` → main `5abc6e4a311` (243 commits ; 154 candidats flotte triés un à un) | 15 ports (code-execution ×5, compression ×4, gateway ×1, local-models ×1, plugins ×1, cli ×1, skills ×1, sessions ×1) | `v1k-1.0.8.9` |
| 8 | 2026-12-26 | main `5abc6e4a311` → main `1cf21b4e637` (306 commits ; 223 candidats flotte triés un à un) | 18 ports (cron ×1, persistence ×2, files/results/terminal ×4, data-use ×1, fuzzy edit ×2, Telegram ×1, backup ×1, gateway ×2, skills ×1, agent ×1, usage/erreurs ×2, compaction ×1) | `v1k-1.0.8.10` |
| 9 | 2026-12-27 | main `1cf21b4e637` → main `95e707d1a2d` (314 commits ; 124 candidats flotte triés un à un) | 14 ports (cli ×1, version ×1, plugins ×2, config ×1, gateway ×3, sessions/state.db ×4, délégation ×1, cron ×1) | `v1k-1.0.8.11` |
| 10 | 2026-12-28 | main `95e707d1a2d` → main `20e69e84635` (1 693 commits ; 461 candidats flotte triés un à un) | 28 ports (gateway ×4, persistence/state.db ×3, approval ×3, agent ×6, tools ×6, cron ×2, kanban ×1, plugins ×1, status ×1, files/SSH ×1) | `v1k-1.0.8.12` |
| 11 | 2026-12-29/30 | main `20e69e84635` → main `d44c0dc5d2b` (1 777 commits ; 1 241 candidats : 1 000 collisions contexte + 407 triés un à un) | 30 ports + 6 commits de suivi (vault/keychain ×5, gateway token-lock ×6, Telegram bots ×3, providers TPM/RPM ×3, tools read_file/sanitizer ×6, approval anti-backtracking ×2, title token leak, terminal/patch named pipe ×2, kanban worktree, cron doctor ×2, délégation 0) ; 38 go-conflits laissés (dépendances manquantes) ; 196 laissés (voir `passe11/`) | `v1k-1.0.8.13` |
| 12 | 2026-12-31 | main `d44c0dc5d2b` → main `1d9b2d23e73d` (2 415 commits : 2 173 non-merge — 1 230 flotte, 198 titres sécu triés un à un ; 506 apps-seul, 391 tests-seul, 43 apps+tests-mixte, 3 docs en agrégats) | 13 ports (GHSA-2x44 salvage `-safe`+plancher sqlite3 3.55 ×1 — **v1k/fleet était vulnérable**, config backend selector ×1, gateway control-socket listener ×1, gateway sessions scan ×1, cron script-output ×1, kanban decompose workspace_path ×1, kanban attachment rows ×1, dashboard hosted-plugin credential ×1, telegram clarify escape ×1, cli .env quoting ×1, logging helper-process creds ×1, skills background-review shell ×1, cli clipboard creds ×1) + 1 commit d'adaptation tests (markers `spawns_gateway_lookalike` ×2 : le guard de tests lit le manifest réel du Pi). 3 GHSA déjà couverts par la base (48fj fix `-P` présent, frvx refus in-process présent, hg2m `?learn=` absent) ; 20 go-conflits documentés (reliquat passe 13) ; fenêtre évaluée en entier, ports bornés volontairement | `v1k-1.0.8.14` |

| 13 | 2027-01-01 | main `1d9b2d23e73d` → main `953163d0e1c` (1 232 commits ; 969 non-merge : 445 flotte triés un à un, 503 apps/tests/docs en agrégats, 21 other) | **GHSA wcx8 déjà couvert** (garde `_refuse_provider_plugins_folder_name` présente, fix upstream PR #158985 ancêtre). **~32 ports nets** : telegram supergroup/groupes déplacés ×8 ; cron ×4 (+ salvage `_already_due`) ; worktree sans commits + salvage `task_path_segment` (6624966be45) ; @file ranges ; streamed arg index ; clarify panel ×1 ; C1/terminal-title ×2 ; scratch bg-job ; pm corrupt-selection ; /loop status ; providers llamacpp alias ; config custom endpoint ; bots pinned intent ; browser headless sound ; container_boot ; skills tool_search (adaptation V1K `_tool_search_scoped_names`) ; cooldown write ; gateway rehydrate model-status. **Reverts justifiés** : `2f30` prompt-cache (27 échecs — chaîne client_lifecycle divergente), DSML ×3 (valeur faible, pas de provider DeepSeek ; le bisect initial était faussé), `785c` patch-\uXXXX (inert sans la chaîne `utils/line_diff`, absente du fork) ; test du 4688 non-porté retiré. **Réparations** : adaptation e086/skills-index (context_engine.host absent) qui cassait l'e2e gateway. **Reliquat documenté** : chaînes divergentes (redact ~60 c. [reliquat passe 12], browser harness, skills_guard ~14 c., goals progress/rotation, credential_pool, ws lanes, viewers/park, interrupt-control, stream watchdog, kanban gateway-silent 658e/68d0/0f9b, image-count ×6, DSML streaming ×3). **Artefact Pi documenté** : le checkout sous `~/.hermes` fait échouer des tests upstream au `home_io_guard` (lecture `manifest.json` par pm) — préexistant, hors code porté | `v1k-1.0.8.15` |

| 14 | 2027-01-02 | main `953163d0e1c` → main `a34e26f9481` (259 commits ; 155 candidats flotte triés un à un ; 73 apps, 14 tests-seul, 9 apps+locales, 5 agent-catalog, 6 autres en agrégats ; release stable **v1.1.3** 01-01, 0 nouveau GHSA) | **11 ports + 1 suivi** : 6 cherry-picks directs (`e17208662` stt command-provider read-split, `458948309` custom-model endpoint par URL, `ae097552b` media bytes vs stat gocryptfs, `cd9213380` api_server `::` split, `a20aec4c1` tool result settled, `b3458f44a` tui-gateway stalled send) ; **STT whisper-1 retiré par OpenAI 2027-02-26** — adaptation `d42c615ec`+`a671bface`+`6302a3eeb` en 3 commits (STT activé fleet-wide ; `cloud.py` divergent : correctifs Groq locaux conservés, `serves_openai_models` écrit localement, TS desktop laissé) ; `78fc1601b` 400 usage-limit → rate-limited (#181699, règle insérée dans notre queue 400) ; `0e8d3a41d` dashboard evict launch env vars multi-profil (#181693) — notre cas exact. **Suivi 9426b039a2f** : `web_routers/save_gate.py` porté + `remove_env_value(only_if_stored)` (dépendances de base amont absentes du fork, sinon NameError/TypeError sur /api/env). **10 titres sécu-like évalués** : 1 différé (`a12e3c4e1` per-credential probe — restructuration `agent/compaction/` absente), 9 non applicables (lignée logins/sign-out + owned_logins non portée ×6, sqlite_v2 non porté, prompt_suggestion absent, test/docs/desktop agrégats). **Décision Lex ouverte** : sqlite-v2 (15 c., série 1/5). **Reliquat** : marketplace/profile-distribution ~60 c., lignée owned-logins ~12 c., events plane connecteurs ~12 c., delegation slot_queue/ParentWorkspace ×4, tool_executor claim_skipped_post ×2, session_authority generation-refusal, `agent/compaction/` ×2. Tests : error_classifier 197 ✓, credential_lifecycle 8 ✓ (base 7), launch_profile_env_keys + messaging_profiles ✓ ; speech 8/9 échecs = artefact `home_io_guard` préexistant (voir passe 13), le 9e est le nouveau test du port, même cause | `v1k-1.0.8.16` |

Note : `.4` a été posé pendant la passe 3 par la carte t_337ab39c ; son commit `7b02600f097`
est construit sur les ports de la passe 3 (`fec63e7d183`) — le tag `.5` marque la clôture de la
passe 3 (commit doc `docs/MAINTENANCE-HERMES.md`).
