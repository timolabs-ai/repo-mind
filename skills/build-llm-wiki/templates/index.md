# Paper Repository Index

> This index is generated automatically from the section frontmatter via the **Dataview** plugin. To see it rendered, open this file in Obsidian (Live Preview or Reading mode).

---

## Papers

```dataview
TABLE WITHOUT ID
  link(file.folder, title) AS "Paper",
  cluster AS "Cluster",
  status AS "Status",
  last_updated AS "Updated"
FROM "papers"
WHERE section = "abstract"
SORT last_updated DESC
```

## Recently updated sections

```dataview
TABLE WITHOUT ID
  file.link AS "Section",
  paper AS "Paper",
  section AS "Type",
  status AS "Status",
  last_updated AS "Updated"
FROM "papers"
SORT last_updated DESC
LIMIT 15
```

## Drafts needing review

```dataview
TABLE WITHOUT ID
  file.link AS "Section",
  paper AS "Paper",
  section AS "Type",
  last_updated AS "Last touched"
FROM "papers"
WHERE status = "draft"
SORT last_updated ASC
```

## By audience

```dataview
TABLE WITHOUT ID
  length(rows) AS "Sections"
FROM "papers"
GROUP BY audience
```

---

## Static fallback (no Dataview)

If Dataview isn't installed, this section is a manual list of papers — update it by hand when adding a paper.

- (no papers yet)
