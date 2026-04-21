# Keycloak SPI — Survey findings (F1-F5)

Hand-verified at pinned SHA `024a9026e63fe57a48aea9e692c974356cbb43cd`. Every
citation in this file resolves at that SHA — see `citations.txt` for a flat list.

**Confidence tiers:** every finding carries a `Confidence` + `Score` field per
repo-mind's 2026-04-21 convention (EXTRACTED = literal, reproducible; INFERRED
= cross-reference or design-intent inference; AMBIGUOUS = flagged for Interview).
See `skills/build-llm-wiki/templates/paper/05-findings.md` in the factory for
the full spec.

---

## F1 — Three tiny interfaces define the entire plugin surface

**Severity:** informational (design strength worth naming)
**Confidence:** EXTRACTED · **Score:** 1.00

The entire Keycloak extension model rests on three Apache-licensed Java interfaces,
each under 30 lines:

- `Provider` — `server-spi/src/main/java/org/keycloak/provider/Provider.java:23-27` — literally `interface Provider { void close(); }`. One method.
- `ProviderFactory<T extends Provider>` — `server-spi/src/main/java/org/keycloak/provider/ProviderFactory.java:36-82` — lifecycle: `create(KeycloakSession)`, `init(Config.Scope)`, `postInit(KeycloakSessionFactory)`, `close()`, `getId()`, plus optional `order()`, `getConfigMetadata()`, `dependsOn()`.
- `Spi` — `server-spi/src/main/java/org/keycloak/provider/Spi.java:23-32` — declares `isInternal()`, `getName()`, `getProviderClass()`, `getProviderFactoryClass()`, plus optional `isEnabled()`.

A reviewer reading these three files understands the entire plugin model in ~5 minutes.
Everything else is an implementation of one of them.

## F2 — SPI discovery is pure `java.util.ServiceLoader`, no custom DI

**Severity:** informational
**Confidence:** EXTRACTED · **Score:** 1.00

Discovery happens in `services/src/main/java/org/keycloak/provider/DefaultProviderLoader.java:44-53` (`loadSpis`) and `:57-75` (`load(Spi)`). Both paths use `java.util.ServiceLoader.load(...)` against `META-INF/services/` registries. No custom classpath scanning, no annotation processors, no Spring `@Component` or CDI.

The `ProviderManager` entry point does the same pattern recursively for the
**loader factories themselves** — `services/src/main/java/org/keycloak/provider/ProviderManager.java:47` uses `ServiceLoader.load(ProviderLoaderFactory.class, ...)`. Three nested levels of `ServiceLoader` is how Keycloak stays framework-free: everything is JDK-standard.

Evidence registry files: 12 `META-INF/services/org.keycloak.provider.Spi` files across modules. Example: `server-spi-private/src/main/resources/META-INF/services/org.keycloak.provider.Spi` lists 23 core SPIs including `EventListenerSpi`, `UserSpi`, `RealmSpi`, `MigrationSpi`, `TimerSpi`, `ScriptingSpi`.

## F3 — Topological dependency resolution with explicit recursion guard

**Severity:** P2 (subtle correctness mechanism worth documenting)
**Confidence:** EXTRACTED · **Score:** 0.98

The `ProviderFactory.dependsOn()` method (default empty set) declares cross-SPI
initialization dependencies. `DefaultKeycloakSessionFactory.initializeProviders(...)` at `services/src/main/java/org/keycloak/services/DefaultKeycloakSessionFactory.java:118-143` performs depth-first init with a cycle check:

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

25 files in the tree use `dependsOn()`. The guarantee: any factory X's `postInit` runs
**after** the `postInit` of every factory in X's `dependsOn()`. Extension authors get a
deterministic startup order without writing topological-sort code themselves.

## F4 — Component factory is initialized first, out of band

**Severity:** P3 (ordering quirk worth flagging)
**Confidence:** EXTRACTED · **Score:** 0.98

At `services/src/main/java/org/keycloak/services/DefaultKeycloakSessionFactory.java:101-108`:

```java
if (updateComponentFactory) {
    updateComponentFactoryProviderFactory();
    if (componentFactoryPF != null) {
        componentFactoryPF.postInit(this);
    }
}
```

The `ComponentFactoryProviderFactory` is initialized before the topological pass begins
and is explicitly skipped inside the main loop (line 123: `if (factory == componentFactoryPF) continue;`). Comment at line 103 explains: *"Component factory must be initialized first, so that postInit in other factories can use component factories."*

This is a legitimate circular-dependency break (the component factory hosts stateful
components used by later `postInit` calls) but it's the one piece of SPI init that isn't
derivable from `dependsOn()` — extension authors debugging startup order need to know this.

## F5 — Keycloak is NOT Spring Boot — stack detection would misfire

**Severity:** P1 (meta-finding about the factory itself)
**Confidence:** INFERRED · **Score:** 0.85
*(The grep counts are EXTRACTED-tier; the inference "therefore the Spring stack-pack would misfire" connects grep results to factory-level behavior. Labeled INFERRED because it's a claim about counterfactual factory behavior, not about Keycloak's own code.)*

A naive Spring stack-pack would detect Java + `pom.xml` and assume Spring Boot.
Keycloak is Quarkus-based with WildFly heritage. There is no `spring-boot-starter`
in `pom.xml`, no `@SpringBootApplication` anywhere.

Signal-checking required to avoid the misread:

- `grep -r "spring-boot-starter" pom.xml` → 0 hits
- `grep -r "@SpringBootApplication" --include="*.java"` → 0 hits
- `grep -r "<artifactId>quarkus-" pom.xml` → many hits

This is itself a factory-level bug; the Spring stack-pack needs to branch on
Quarkus/WildFly/vanilla signals. See R1 in `recommendations.md`.
