# worked/keycloak-spi

**Target:** `keycloak/keycloak` — the SPI (Service Provider Interface) subsystem
**Pinned SHA:** `024a9026e63fe57a48aea9e692c974356cbb43cd` (2026-04-20)
**Stage:** Survey pass (hand-verified) — full `/build-llm-wiki` tranche not yet run

This is the cheapest possible evidence of what the factory can produce on a
household-name Java codebase. The full 8-section Karpathy paper will be generated
by `/build-llm-wiki` against the same SHA; the findings below are what the Survey
substep of that pipeline surfaced in ~90 minutes of hand-verification.

**You can clone Keycloak at the pinned SHA and verify every `file:LINE-LINE`
citation in `citations.txt` against the real source tree.** No access to this repo
is required to do so — the whole point is reproducibility.

## Files in this folder

- `PINNED_SHA.txt` — exact commit + one-liner to `git checkout` it
- `survey.md` — 5 findings (F1-F5) as extracted by the Survey substep
- `recommendations.md` — 3 recommendations (R1-R3) derived from the findings
- `citations.txt` — every `file:LINE-LINE` reference in a grep-friendly flat list

## Reproduce

```bash
# 1. Clone Keycloak and check out the pinned SHA
git clone https://github.com/keycloak/keycloak.git
cd keycloak
git checkout 024a9026e63fe57a48aea9e692c974356cbb43cd

# 2. Spot-check the three core SPI interfaces exist at the cited lines
sed -n '23,27p' server-spi/src/main/java/org/keycloak/provider/Provider.java
sed -n '36,82p' server-spi/src/main/java/org/keycloak/provider/ProviderFactory.java
sed -n '23,32p' server-spi/src/main/java/org/keycloak/provider/Spi.java

# 3. Spot-check the topological init with recursion guard (F3)
sed -n '118,143p' services/src/main/java/org/keycloak/services/DefaultKeycloakSessionFactory.java

# 4. Spot-check the registry files (F2)
wc -l server-spi-private/src/main/resources/META-INF/services/org.keycloak.provider.Spi
wc -l server-spi/src/main/resources/META-INF/services/org.keycloak.provider.Spi

# 5. Run the factory for the full 8-section paper (requires Claude Code + repo-mind installed)
# git clone https://github.com/timolabs-ai/repo-mind.git ~/factory && cd ~/factory && ./install.sh
# cd /path/to/keycloak && claude
# /onboard-codebase .
# cd /path/to/KEYCLOAK_WIKI && claude
# /build-llm-wiki .
```

## Cost (survey pass, hand-verified)

- ~90 minutes of terminal work (clone, grep, read, write-up)
- 0 LLM calls — this stage is deterministic agent-cost baseline
- Full `/build-llm-wiki` tranche expected to add: 90-150 min agent time + 20-30 min human time + 200-400k tokens

## What the full tranche adds on top of this

Once `/build-llm-wiki` runs against the pinned SHA, this folder will gain:
- `papers/` — 8 section files (abstract / intro / background / methodology / data / findings / discussion / recommendations / references)
- `tickets/` — one ticket per finding and recommendation
- `POSTMORTEM.md` — reflections feeding back into `skills/build-llm-wiki/workflow.md`

For now: survey evidence only. Full tranche is next.
