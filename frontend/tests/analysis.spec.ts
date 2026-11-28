import { expect, test, type Page } from "@playwright/test";

const helixLayer = "[data-dna-background]";
const movingHelix = `${helixLayer} [data-dna-motion]`;

async function expectNoHorizontalOverflow(page: Page) {
  const sizes = await page.locator("html").evaluate((root) => ({
    content: root.scrollWidth,
    viewport: root.clientWidth,
  }));
  expect(sizes.content).toBeLessThanOrEqual(sizes.viewport);
}

test("analysis hero preserves the working controls and visibly animates without overflow", async ({ page }, testInfo) => {
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("/");
  const hero = page.locator('section[aria-labelledby="analysis-title"]');
  const layer = hero.locator(helixLayer);
  const moving = hero.locator(movingHelix);
  await expect(hero.getByRole("heading", { name: "From genetic data to understandable insights." })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Workspace status" })).toHaveCount(0);
  await expect(page.getByText("Available locally", { exact: true })).toHaveCount(0);
  await expect(layer).toHaveAttribute("aria-hidden", "true");
  await expect(layer).toHaveCSS("pointer-events", "none");
  await expect(layer.locator("svg")).toBeVisible();
  await expect(moving.locator(":scope > path")).toHaveCount(2);
  expect(await moving.locator(":scope > g path").count()).toBeGreaterThan(3);
  await expectNoHorizontalOverflow(page);

  const firstShot = await hero.screenshot({ path: testInfo.outputPath("desktop-start.png") });
  const firstFrame = await moving.evaluate((element) => ({
    time: Number(element.getAnimations()[0]?.currentTime),
    transform: getComputedStyle(element).transform,
  }));
  expect(firstFrame.time).toBeGreaterThanOrEqual(0);
  await expect.poll(() => moving.evaluate((element) => Number(element.getAnimations()[0]?.currentTime)))
    .toBeGreaterThan(firstFrame.time + 1600);
  await expect.poll(() => moving.evaluate((element) => getComputedStyle(element).transform))
    .not.toBe(firstFrame.transform);
  const secondShot = await hero.screenshot({ path: testInfo.outputPath("desktop-moving.png") });
  expect(secondShot.equals(firstShot)).toBe(false);

  await hero.getByRole("link", { name: "Start genetic analysis" }).click();
  await expect(page).toHaveURL(/#analysis-upload$/);
  await page.locator('input[type="file"]').setInputFiles({
    name: "synthetic.vcf",
    mimeType: "text/plain",
    buffer: Buffer.from("##fileformat=VCFv4.3\n"),
  });
  await expect(page.getByText("VCF version header found. The records still need validation.")).toBeVisible();
});

test("analysis hero fits mobile and leaves the helix still under reduced motion", async ({ page }, testInfo) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  const hero = page.locator('section[aria-labelledby="analysis-title"]');
  await expect(hero.locator(`${helixLayer} svg`)).toBeVisible();
  await expect(hero.locator(movingHelix)).toHaveCSS("animation-name", "none");
  expect(await hero.locator(helixLayer).evaluate((element) => element.getAnimations({ subtree: true }).length)).toBe(0);

  await page.setViewportSize({ width: 390, height: 844 });
  await expect(hero.locator(helixLayer)).toBeHidden();
  await expect(hero.getByRole("link", { name: "Start genetic analysis" })).toBeVisible();
  await expectNoHorizontalOverflow(page);
  await page.screenshot({ path: testInfo.outputPath("mobile.png"), fullPage: true });
});
