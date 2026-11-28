import { expect, test, type Page } from "@playwright/test";

const helixLayer = "[data-dna-background]";
const movingHelix = `${helixLayer} [data-dna-motion]`;
const uploadPath = "/api/upload-vcf";

function vcfFile(identifier = "rs116645811", position = "26960070") {
  return {
    name: "synthetic.vcf",
    mimeType: "text/plain",
    buffer: Buffer.from([
      "##fileformat=VCFv4.3",
      "##reference=GRCh38",
      "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO",
      `21\t${position}\t${identifier}\tG\tA\t.\t.\t.`,
      "",
    ].join("\n")),
  };
}

function isUpload(url: string, method: string) {
  return new URL(url).pathname === uploadPath && method === "POST";
}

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
  await page.locator('input[type="file"]').setInputFiles(vcfFile());
  await expect(page.locator("#analysis-upload").getByText("Basic format checks completed. Ready to run analysis.")).toBeVisible();
  await expect(page.getByRole("button", { name: "Run analysis" })).toBeEnabled();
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

test("uploads a VCF through FastAPI and displays returned annotation fields", async ({ page }) => {
  await page.goto("/#analysis-upload");
  const uploadPanel = page.locator("#analysis-upload");
  const upload = uploadPanel.getByRole("button", { name: "Run analysis" });
  await expect(upload).toBeDisabled();
  await page.locator('input[type="file"]').setInputFiles(vcfFile());
  await expect(upload).toBeEnabled();
  const selected = uploadPanel.getByText("Basic format checks completed. Ready to run analysis.");
  await expect(selected).toBeVisible();
  await expect(uploadPanel.getByText(/backend sends variant coordinates, identifiers, and alleles to Ensembl VEP/i)).toBeVisible();

  const requests: string[] = [];
  page.on("request", (request) => {
    if (isUpload(request.url(), request.method())) requests.push(request.url());
  });
  // Hold the real request briefly so loading and disabled controls can be observed.
  let releaseUpload = () => {};
  const uploadGate = new Promise<void>((resolve) => { releaseUpload = resolve; });
  await page.route(`**${uploadPath}`, async (route) => {
    await uploadGate;
    await route.continue();
  });

  const outgoing = page.waitForRequest((request) => isUpload(request.url(), request.method()));
  const incoming = page.waitForResponse((response) => isUpload(response.url(), response.request().method()));
  try {
    await upload.click();
    const request = await outgoing;
    expect(request.headers()["content-type"]).toMatch(/^multipart\/form-data; boundary=/i);
    expect(request.postData()).toContain('name="file"; filename="synthetic.vcf"');
    expect(request.postData()).toContain("21\t26960070\trs116645811\tG\tA");
    const running = page.getByRole("button", { name: /Running analysis/i });
    await expect(running).toBeDisabled();
    await expect(uploadPanel.getByText("Processing and annotation in progress…")).toBeVisible();
    await expect(selected).toHaveCount(0);
    await expect(page.getByText(/Uploading the VCF and requesting Ensembl annotations/i)).toBeVisible();
    await running.evaluate((button: HTMLButtonElement) => button.click());
  } finally {
    releaseUpload();
  }
  expect((await incoming).status()).toBe(200);
  await expect(uploadPanel.getByText("File processed. 1 variant reported.")).toBeVisible();
  await expect(selected).toHaveCount(0);

  const results = page.getByRole("region", { name: "Results & interpretation" });
  await expect(results.getByText("1 variant processed", { exact: true })).toBeVisible();
  await expect(results.getByText(/clinical significance requires additional evidence/i)).toBeVisible();

  const variant = results.getByRole("list", { name: "Processed variants" }).locator(":scope > li");
  await expect(variant.getByRole("heading", { name: "rs116645811" })).toBeVisible();
  await expect(variant.getByText(/21:26960070/).first()).toBeVisible();
  await expect(variant.getByText("Reference", { exact: true })).toBeVisible();
  await expect(variant.getByText("G", { exact: true })).toBeVisible();
  await expect(variant.getByText("Alternate", { exact: true })).toBeVisible();
  await expect(variant.getByText("A", { exact: true })).toBeVisible();
  for (const heading of ["Genes reported by VEP", "Plain-language explanation", "Supporting sources"]) {
    await expect(variant.getByRole("heading", { name: heading, exact: true })).toBeVisible();
  }
  await expect(variant.getByRole("heading", { name: /^Predicted molecular consequences\b/ })).toBeVisible();
  const summaryHeading = variant.getByRole("heading", { name: "Main finding", exact: true });
  await expect(summaryHeading).toBeVisible();
  const summary = summaryHeading.locator("..");
  await expect(summary.getByText(/change to an amino acid in the protein/i)).toBeVisible();
  await expect(variant.getByText(/Missense variant/i).first()).toBeVisible();
  await expect(variant.getByText(/targeted by nonsense-mediated decay/i)).toBeVisible();
  await expect(variant.getByRole("link", { name: /TESTGENE/i })).toHaveAttribute("href", "https://www.ensembl.org/id/ENSG00000000001");
  await expect(variant.getByRole("link", { name: /dbSNP rs116645811/i })).toHaveAttribute("href", "https://www.ncbi.nlm.nih.gov/snp/rs116645811");
  await expect(variant.getByRole("link", { name: /Ensembl consequence definitions/i })).toHaveAttribute("href", "https://static.ensembl.org/info/genome/variation/prediction/predicted_data.html");
  expect(requests).toHaveLength(1);

  await page.setViewportSize({ width: 390, height: 844 });
  await expectNoHorizontalOverflow(page);
  await expect(variant.getByRole("heading", { name: "Main finding", exact: true })).toBeVisible();
});

test("rejects unsupported files, empty files, and invalid VCF headers before upload", async ({ page }) => {
  await page.goto("/#analysis-upload");
  const input = page.locator('input[type="file"]');
  const upload = page.getByRole("button", { name: "Run analysis" });
  const requests: string[] = [];
  page.on("request", (request) => {
    if (isUpload(request.url(), request.method())) requests.push(request.url());
  });

  await input.setInputFiles({ ...vcfFile(), name: "synthetic.txt" });
  await expect(page.getByText("Choose an uncompressed .vcf file.")).toBeVisible();
  await expect(upload).toBeDisabled();

  await input.setInputFiles({ ...vcfFile(), buffer: Buffer.alloc(0) });
  await expect(page.getByText(/file is empty/i)).toBeVisible();
  await expect(upload).toBeDisabled();

  await input.setInputFiles({ ...vcfFile(), buffer: Buffer.from("This file has no VCF header.\n") });
  await expect(page.getByText(/first line is missing a VCF version header/i)).toBeVisible();
  await expect(upload).toBeDisabled();
  expect(requests).toHaveLength(0);
});

for (const { description, identifier, position, status, error } of [
  { description: "an invalid VCF record", position: "bad-position", status: 400, error: /VCF line 4 has an invalid position/i },
  { description: "an Ensembl connection failure", identifier: "synthetic-vep-outage", status: 502, error: /Ensembl VEP couldn[’']t complete/i },
  { description: "an unexpected Ensembl response", identifier: "synthetic-unexpected-vep-response", status: 502, error: /Ensembl VEP returned an unexpected annotation response/i },
]) {
  test(`reports ${description} and lets the user retry`, async ({ page }) => {
    await page.goto("/#analysis-upload");
    await page.locator('input[type="file"]').setInputFiles(vcfFile(identifier, position));
    const pending = page.waitForResponse((response) => isUpload(response.url(), response.request().method()));
    const upload = page.getByRole("button", { name: "Run analysis" });
    await upload.click();

    expect((await pending).status()).toBe(status);
    await expect(page.getByText(error)).toBeVisible();
    await expect(page.locator("#analysis-upload").getByText("Analysis failed. See the details in Results & interpretation.")).toBeVisible();
    await expect(page.getByText(/variant processed/i)).toHaveCount(0);
    await expect(upload).toBeEnabled();

    if (identifier === "synthetic-vep-outage") {
      const retry = page.waitForResponse((response) => isUpload(response.url(), response.request().method()));
      await upload.click();
      expect((await retry).status()).toBe(502);
      await expect(upload).toBeEnabled();
    }
  });
}

test("reports a processed variant with no returned annotation", async ({ page }) => {
  await page.goto("/#analysis-upload");
  const identifier = "synthetic-vep-no-annotations";
  await page.locator('input[type="file"]').setInputFiles(vcfFile(identifier));
  const pending = page.waitForResponse((response) => isUpload(response.url(), response.request().method()));
  await page.getByRole("button", { name: "Run analysis" }).click();
  expect((await pending).status()).toBe(200);

  const results = page.getByRole("region", { name: "Results & interpretation" });
  await expect(results.getByText("1 variant processed", { exact: true })).toBeVisible();
  await expect(results.getByRole("heading", { name: identifier, exact: true })).toBeVisible();
  await expect(results.getByText("No VEP annotation was matched to this record.")).toBeVisible();
  await expect(results.getByText(/Missense variant/i)).toHaveCount(0);
  await expect(results.getByRole("link", { name: /TESTGENE/i })).toHaveCount(0);
});
