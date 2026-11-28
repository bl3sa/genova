import { expect, test, type Page } from "@playwright/test";

const corrections = [
  { typo: "mutaton", term: "mutation", title: "Mutation" },
  { typo: "varient", term: "variant", title: "Genetic variant" },
  { typo: "heterozigous", term: "heterozygous", title: "Heterozygous" },
  { typo: "genom", term: "genome", title: "Genome" },
] as const;

async function openExplorer(page: Page) {
  await page.goto("/explorer");
  await expect(page.getByLabel("Filter by category")).toBeEnabled();
}

test("main search renders indexed corrections without changing the typed query", async ({ page }) => {
  await openExplorer(page);
  const input = page.getByRole("searchbox", { name: "Search genetics terms or human genes" });

  for (const { typo, term, title } of corrections) {
    await input.fill(typo);
    await input.press("Enter");
    await expect(page.getByRole("heading", { name: title, exact: true })).toBeVisible();
    await expect(input).toHaveValue(typo);

    const suggestion = page.getByRole("button", { name: term, exact: true });
    await expect(suggestion).toBeVisible();
    await expect(suggestion.locator("..")).toHaveText(`Did you mean ${term}?`);
    await suggestion.click();
    await expect(input).toHaveValue(term);
    await expect(page.getByRole("heading", { name: title, exact: true })).toBeVisible();
    await expect(suggestion).toHaveCount(0);
  }
});

test("main search keeps exact and prefix matches ahead of spelling corrections", async ({ page }) => {
  await openExplorer(page);
  const input = page.getByRole("searchbox", { name: "Search genetics terms or human genes" });

  for (const [query, title] of [["MUTATION", "Mutation"], ["heteroz", "Heterozygous"], ["DNA", "DNA"], ["bRcA1", "BRCA1"]]) {
    await input.fill(query);
    await input.press("Enter");
    await expect(page.locator("#result-title")).toHaveText(title);
    await expect(page.locator(".search-suggestion")).toHaveCount(0);
  }

  await input.fill("orange wallpaper");
  await input.press("Enter");
  await expect(page.getByRole("heading", { name: "No match found" })).toBeVisible();
  await expect(page.locator(".search-suggestion")).toHaveCount(0);
});

test("glossary search renders indexed corrections and preserves category filters", async ({ page }) => {
  await openExplorer(page);
  const glossary = page.locator("#variant-glossary");
  const input = glossary.getByRole("searchbox", { name: "Search glossary" });
  const categories = glossary.getByLabel("Filter by category");
  await expect(glossary.locator("summary")).toHaveCount(14);

  for (const { typo, term, title } of corrections) {
    await input.fill(typo);
    await expect(glossary.locator("summary").filter({ hasText: new RegExp(title, "i") }).first()).toBeVisible();
    await expect(input).toHaveValue(typo);
    const suggestion = glossary.getByRole("button", { name: new RegExp(`^${term}$`, "i") });
    await expect(suggestion).toBeVisible();
  }

  await categories.selectOption("Insertions and deletions");
  await expect(glossary.getByText("No glossary entries match these filters.")).toBeVisible();
  await input.fill("frameshfit");
  await expect(glossary.locator("summary")).toHaveCount(1);
  await expect(glossary.locator("summary")).toContainText("Frameshift");
  await glossary.getByRole("button", { name: /^frameshift$/i }).click();
  await expect(input).toHaveValue(/frameshift/i);
  await expect(categories).toHaveValue("Insertions and deletions");
  await expect(glossary.locator(".search-suggestion")).toHaveCount(0);
  await expect(glossary.locator("summary").first()).toContainText("Frameshift");

  await input.fill("orange wallpaper");
  await expect(glossary.getByText("No glossary entries match these filters.")).toBeVisible();
  await expect(glossary.locator(".search-suggestion")).toHaveCount(0);
});
