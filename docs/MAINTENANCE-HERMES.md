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
