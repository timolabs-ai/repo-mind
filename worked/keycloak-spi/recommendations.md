# Keycloak SPI — Recommendations (R1-R3)

Derived from the 5 findings in `survey.md`. Each links back to the finding(s) that motivated it.

---

## R1 — Extend the Spring stack-pack to a "Java multi-framework" stack-pack

**Motivated by:** F5

Split the current `java-spring` stack-pack into `java-spring`, `java-quarkus`,
`java-wildfly`, `java-plain` with shared Java-level primitives and framework-specific
sub-packs.

**Detection signals:**
- `pom.xml` dependency `groupId` prefixes (`org.springframework`, `io.quarkus`, `org.wildfly`, etc.)
- `@SpringBootApplication` / `@QuarkusMain` / CDI-style discovery
- Presence of `META-INF/services/*` registries (the Keycloak signal)

**Timeline:** Week 2 task for the factory itself, independent of case-study cadence.

## R2 — First-class "plugin-framework" registry extraction

**Motivated by:** F1, F2

Every Keycloak deployment's value comes from *which* `ProviderFactory` implementations
are registered for *which* `Spi` class. A generic `kb_find_plugin(spi_name)` /
`kb_list_plugins(spi_class)` MCP tool would be genuinely useful on any codebase that
uses `java.util.ServiceLoader` (Keycloak, Jenkins, Eclipse RCP, many others).

**Timeline:** consider after 3 OSS case studies to see if the pattern repeats.

## R3 — Document the "three tiny interfaces + ServiceLoader" pattern as a framework primitive

**Motivated by:** F1, F2

The Keycloak architecture is a teachable reference implementation of the
`ServiceLoader`-based plugin pattern that Java has supported since JDK 6 but that
most devs don't realize is production-grade. A standalone piece — *"Keycloak's
extension model is 30 lines of interface + `java.util.ServiceLoader`"* — would be
valuable category-building content independent of the factory.

**Timeline:** blog post candidate for Week 1 launch.
