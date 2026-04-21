# Case Study: Keycloak — The SPI (Service Provider Interface) subsystem

**Engagement type:** public OSS case study
**Factory version:** `repo-mind` 0.1 (absorbed `repo-brain` runtime helpers 2026-04-21)
**Stack:** Java (JDK 17+), Keycloak's SPI / ProviderFactory framework (not Spring Boot — important misreading to correct below)

> Pre-factory-run note (2026-04-21): findings below are based on a hand-verified **survey pass** over the pinned commit (Part 4 of the 7-step cycle normally produced by `/build-llm-wiki`). They are real, grounded, and every citation resolves at the pinned SHA. The full 8-section Karpathy paper is produced when the factory is invoked against this same commit.

---

## 1. Overview

- **Repository:** `https://github.com/keycloak/keycloak`
- **Pinned commit:** `024a9026e63fe57a48aea9e692c974356cbb43cd` (2026-04-20, *"Search realms by displayName closes #45292"*)
- **License:** Apache License 2.0
- **Stack:** Java 17+. Runtime: Quarkus (WildFly heritage). *Not* a Spring Boot application — the factory's Spring stack-pack misdetects this because `spring-boot-starter` is absent from `pom.xml`. This is itself a case-study finding (F5).
- **Scale at pinned SHA:**
  - 7,785 `.java` files
  - 179 `pom.xml` files (Maven multi-module)
  - 128 concrete `Spi` implementations
  - 530 concrete `ProviderFactory` implementations (across all SPIs and loaders)
  - 12 `META-INF/services/org.keycloak.provider.Spi` registry files
  - 25 files using the `dependsOn()` mechanism

**Attribution:** this case study analyzes the Keycloak OSS project under the Apache License 2.0. Code snippets are quoted for commentary / research purposes; no source is redistributed in this repository.

## 2. Why this repo

Keycloak is the household-name open-source IAM / SSO server. Every Java developer working on auth has either deployed it or read its code. It has an unusually interesting architectural detail: nearly every behavior (event listeners, user federation, token issuers, themes, storage backends, login flows, locale resolvers, hostname rewriting) is pluggable through a **single, uniform SPI mechanism**. 128 SPIs × 530 provider factories × 25 explicit dependency declarations = a genuinely interesting piece of plugin architecture that most Keycloak users know *exists* but have never read.

The factory's claim: produce a reviewer-grade architectural description of this one subsystem in 1-3 hours of agent time, with every `file:LINE-LINE` citation verifiable at the pinned SHA.

## 3. Cluster picked

**Boot-time SPI discovery and provider-factory initialization.** Specifically: how `ServiceLoader`-based SPI discovery → `ProviderManager` → `DefaultKeycloakSessionFactory` → per-factory `init(Config.Scope)` / `postInit(KeycloakSessionFactory)` / topological dependency resolution works.

Other candidates considered and deferred: Adapter subsystem (too heterogeneous — 6+ container-specific adapters), OIDC token validation (too entangled with protocol layers), event listener pipeline (follows the SPI pattern; subsumed here).

## 4. What the factory produced

Full 8-section Karpathy paper will land at `case-studies/keycloak-papers/keycloak-spi/` (00-abstract through 09-appendix) when `/build-llm-wiki` is invoked on the pinned SHA. The pre-run survey below carries the same findings the paper's `05-findings.md` section will formalize.

## 5. Findings (hand-verified at the pinned SHA)

### F1 — Three tiny interfaces define the entire plugin surface

**Severity:** informational (this is a design strength, worth naming)

The entire Keycloak extension model rests on three Apache-licensed Java interfaces, each under 30 lines:

- `Provider` — `server-spi/src/main/java/org/keycloak/provider/Provider.java:23-27` — literally: `interface Provider { void close(); }`. One method.
- `ProviderFactory<T extends Provider>` — `server-spi/src/main/java/org/keycloak/provider/ProviderFactory.java:36-82` — defines lifecycle: `create(KeycloakSession)`, `init(Config.Scope)`, `postInit(KeycloakSessionFactory)`, `close()`, `getId()`, plus optional `order()`, `getConfigMetadata()`, `dependsOn()`.
- `Spi` — `server-spi/src/main/java/org/keycloak/provider/Spi.java:23-32` — declares: `isInternal()`, `getName()`, `getProviderClass()`, `getProviderFactoryClass()`, plus optional `isEnabled()`.

A reviewer reading these three files understands the entire plugin model in ~5 minutes. Everything else is an implementation of one of them.

### F2 — SPI discovery is pure `java.util.ServiceLoader`, no custom DI

**Severity:** informational (architectural choice worth naming)

Discovery happens in `services/src/main/java/org/keycloak/provider/DefaultProviderLoader.java:44-53` (`loadSpis`) and `:57-75` (`load(Spi)`). Both paths use `java.util.ServiceLoader.load(...)` against `META-INF/services/` registries. No custom classpath scanning, no annotation processors, no Spring `@Component` or CDI.

The `ProviderManager` entry point does the same pattern recursively for the **loader factories themselves** — `services/src/main/java/org/keycloak/provider/ProviderManager.java:47` uses `ServiceLoader.load(ProviderLoaderFactory.class, ...)`. Three nested levels of `ServiceLoader` is how Keycloak stays framework-free: everything is JDK-standard.

Evidence registry files: 12 `META-INF/services/org.keycloak.provider.Spi` files across modules (e.g. `server-spi-private/src/main/resources/META-INF/services/org.keycloak.provider.Spi` lists 23 core SPIs including `EventListenerSpi`, `UserSpi`, `RealmSpi`, `MigrationSpi`, `TimerSpi`, `ScriptingSpi`).

### F3 — Topological dependency resolution with explicit recursion guard

**Severity:** P2 (subtle correctness mechanism worth documenting)

The `ProviderFactory.dependsOn()` method (default empty set) declares cross-SPI initialization dependencies. `DefaultKeycloakSessionFactory.initializeProviders(...)` at `services/src/main/java/org/keycloak/services/DefaultKeycloakSessionFactory.java:118-143` performs depth-first init with a cycle check:

```java
Stack<ProviderFactory> recursionPrevention = new Stack<>();
for (Class<? extends Provider> providerDep : factory.dependsOn()) {
    if (recursionPrevention.contains(factory)) {
        throw new RuntimeException("Detected a recursive dependency on provider " + ...);
    }
    ...
    recursionPrevention.push(factory);
    initializeProviders(providerDep, factories, initializedProviders, recursionPrevention);
    recursionPrevention.pop();
}
factory.postInit(this);
```

The pattern to internalize: 25 files use `dependsOn()` in the tree (grep count). The guarantee is that any factory X's `postInit` runs **after** the `postInit` of every factory in X's `dependsOn()`. Extension authors get a deterministic startup order without writing topological-sort code themselves.

### F4 — Component factory is initialized first, out of band

**Severity:** P3 (ordering quirk worth flagging)

At `DefaultKeycloakSessionFactory.java:101-108`:

```java
if (updateComponentFactory) {
    updateComponentFactoryProviderFactory();
    if (componentFactoryPF != null) {
        componentFactoryPF.postInit(this);
    }
}
```

The `ComponentFactoryProviderFactory` is initialized before the topological pass begins, and is explicitly skipped inside the main loop (line 123: `if (factory == componentFactoryPF) continue;`). Comment at line 103 explains why: *"Component factory must be initialized first, so that postInit in other factories can use component factories."*

This is a legitimate circular-dependency break (the component factory is what hosts stateful components used by later `postInit` calls) but it's the one piece of the SPI init that isn't derivable from `dependsOn()` — an extension author debugging startup order needs to know this.

### F5 — Keycloak is NOT Spring Boot — stack detection would misfire

**Severity:** P1 (factory-level finding about the stack-pack itself)

This is a meta-finding about running the factory on Keycloak. A naive Spring stack-pack (`skills/onboard-codebase/stack-packs/spring/`) would detect Java + `pom.xml` and assume Spring Boot. Keycloak is Quarkus-based with WildFly heritage. There is no `spring-boot-starter` in `pom.xml`, no `@SpringBootApplication` anywhere.

Signal-checking required to avoid the misread:
- `grep -r "spring-boot-starter" pom.xml` → 0 hits on Keycloak
- `grep -r "@SpringBootApplication" --include="*.java"` → 0 hits on Keycloak
- `grep -r "<artifactId>quarkus-" pom.xml` → many hits

**Recommendation (R1 below):** the factory's Java stack-pack should detect *multiple* Java frameworks (Spring, Quarkus, Micronaut, WildFly, vanilla Java EE). If `spring-boot-starter` absent AND `quarkus-` present → dispatch the Quarkus variant. If both absent → vanilla Java mode, key on the SPI / plugin framework the project actually uses.

## 6. Recommendations

### R1 — Extend the Spring stack-pack to a "Java multi-framework" stack-pack

Split into `java-spring`, `java-quarkus`, `java-wildfly`, `java-plain` with shared Java-level primitives and framework-specific sub-packs. Detection signals: `pom.xml` dependency groupId prefixes (`org.springframework`, `io.quarkus`, `org.wildfly`, etc.), `@SpringBootApplication` / `@QuarkusMain` / `CDI`-style discovery, and presence of `META-INF/services/*` registries (the Keycloak signal). Timeline: Week 2 task for the factory itself, independent of case-study cadence.

### R2 — First-class "plugin-framework" registry extraction

Every Keycloak deployment's value comes from which `ProviderFactory` implementations are registered for which `Spi` class. A generic `kb_find_plugin(spi_name)` / `kb_list_plugins(spi_class)` MCP tool would be genuinely useful on any codebase that uses `java.util.ServiceLoader` (Keycloak, Jenkins, Eclipse RCP, many others). Timeline: consider after 3 OSS case studies to see if the pattern repeats.

### R3 — Document the "three tiny interfaces + ServiceLoader" pattern as a framework primitive

The Keycloak architecture is a teachable reference implementation of the `ServiceLoader`-based plugin pattern that Java has supported since JDK 6 but that most devs don't realize is production-grade. A standalone piece ("*Keycloak's extension model is 30 lines of interface + `java.util.ServiceLoader`*") would be valuable category-building content independent of the factory. Timeline: blog post, Week 1 launch.

## 7. Time + token cost

Survey pass (done): ~90 minutes of terminal work including clone, grep, file reading, and this writeup.

Full `/build-llm-wiki` tranche (not yet done, will happen in the Claude Code skill session):
- Expected agent time: 90-150 minutes (Survey + Check + Draft + Interview + Patch + Stress-test)
- Expected human time: 20-30 minutes (Confirm gate + Interview answers + cite-check)
- Expected tokens: ~200-400k input, ~40-80k output at Sonnet-tier pricing

Token numbers to be replaced with actuals after the factory run.

## 8. Reproducibility

To regenerate this case study:

```bash
# 1. Clone and pin
git clone https://github.com/keycloak/keycloak.git
cd keycloak
git checkout 024a9026e63fe57a48aea9e692c974356cbb43cd

# 2. Install the factory (one-time)
git clone https://github.com/timolabs-ai/repo-mind.git ~/factory
cd ~/factory && ./install.sh

# 3. Verify the 3 SPI interface files exist
test -f server-spi/src/main/java/org/keycloak/provider/Provider.java
test -f server-spi/src/main/java/org/keycloak/provider/ProviderFactory.java
test -f server-spi/src/main/java/org/keycloak/provider/Spi.java

# 4. Run the factory
cd /path/to/keycloak
claude
/onboard-codebase .

# 5. Then:
cd /path/to/KEYCLOAK_WIKI
claude
/build-llm-wiki . --cluster "spi-discovery-and-boot"
```

Expected output: a paper at `KEYCLOAK_WIKI/papers/keycloak-spi/` with 8 section files; tickets for each of F1-F5 + R1-R3; a POSTMORTEM reflecting on the Quarkus-vs-Spring stack-pack misread (F5). LLM variance is expected; the cited files and core findings should substantively reproduce.

---

## Key file:LINE references summary

All verified against pinned SHA `024a9026e63fe57a48aea9e692c974356cbb43cd`:

| Reference | What it is |
|---|---|
| `server-spi/src/main/java/org/keycloak/provider/Provider.java:23-27` | The `Provider` interface (1 method) |
| `server-spi/src/main/java/org/keycloak/provider/ProviderFactory.java:36-82` | The `ProviderFactory` interface (lifecycle + dependsOn) |
| `server-spi/src/main/java/org/keycloak/provider/Spi.java:23-32` | The `Spi` interface |
| `services/src/main/java/org/keycloak/provider/ProviderManager.java:47` | Outermost `ServiceLoader` call (loads provider-loader factories) |
| `services/src/main/java/org/keycloak/provider/ProviderManager.java:89-101` | `loadSpis()` aggregation across loaders |
| `services/src/main/java/org/keycloak/provider/DefaultProviderLoader.java:44-53` | `ServiceLoader.load(Spi.class, classLoader)` |
| `services/src/main/java/org/keycloak/provider/DefaultProviderLoader.java:57-75` | `ServiceLoader.load(spi.getProviderFactoryClass(), classLoader)` |
| `services/src/main/java/org/keycloak/services/DefaultKeycloakSessionFactory.java:91-116` | `init()` → `initProviderFactories()` entry point |
| `services/src/main/java/org/keycloak/services/DefaultKeycloakSessionFactory.java:118-143` | `initializeProviders(...)` topological init with recursion guard |
| `services/src/main/java/org/keycloak/services/DefaultKeycloakSessionFactory.java:287-334` | `loadFactories(pm)` — per-SPI `init(Config.Scope)` |
| `server-spi-private/src/main/resources/META-INF/services/org.keycloak.provider.Spi` | Registry listing 23 core SPIs |
| `server-spi/src/main/resources/META-INF/services/org.keycloak.provider.Spi` | Registry listing 5 public SPIs (LocaleSelector, LocaleUpdater, ThemeResource, ThemeSelector, Hostname) |

---

## Hero showcase

Once the `/build-llm-wiki` tranche completes and the `ai_showcase/` artifact is generated, it will publish to **timolabs-ai.github.io/keycloak-showcase** — 7 browsable HTML views over the generated KB.

## Next steps

- Invoke `/build-llm-wiki` against this pinned SHA to produce the full 8-section paper
- Generate the `ai_showcase/` artifact from the resulting KB and publish
- Fold POSTMORTEM into `skills/build-llm-wiki/workflow.md` — especially any stack-pack misdetection handling
- Week 2: Langflow (`langflow-ai/langflow`, FastAPI)
