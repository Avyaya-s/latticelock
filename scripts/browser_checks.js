// Run through playwright-cli run-code --filename scripts/browser_checks.js.
// Requires a local bridge on 8876 and frontend/node_modules/axe-core/axe.min.js.
async (page) => {
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const results = [];
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.route("**/__accessibility-check.js", route => route.fulfill({
    path: "frontend/node_modules/axe-core/axe.min.js", contentType: "application/javascript"
  }));
  await page.goto("http://127.0.0.1:8876/#/console");
  await page.getByRole("heading", { name: "Overview", exact: true, level: 1 }).waitFor();
  const connect = page.getByRole("banner").getByRole("button", { name: "Connect to backend", exact: true });
  if (await connect.count()) await connect.click();
  const send = page.getByRole("button", { name: "Send through persistent session", exact: true });
  await send.waitFor();
  await send.click();
  await page.getByText(/Persistent session: message delivered/).waitFor();
  results.push({ check: "persistent-session-delivery", passed: true });
  for (const view of ["Overview", "Devices", "Nodes", "Verification", "Audit log"]) {
    await page.getByRole("navigation", { name: "Console navigation" }).getByRole("link", { name: view, exact: true }).click();
    await page.getByRole("heading", { name: view, exact: true, level: 1 }).waitFor();
    await page.addScriptTag({ url: "/__accessibility-check.js" });
    const audit = await page.evaluate(async () => {
      const report = await window.axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa"] } });
      return report.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.map(n => ({ target: n.target, summary: n.failureSummary })) }));
    });
    results.push({ view, violations: audit });
  }
  const search = page.getByRole("button", { name: "Search or jump to Ctrl K" });
  await search.focus();
  await page.keyboard.press("Enter");
  const dialog = page.getByRole("dialog");
  await dialog.waitFor();
  await page.keyboard.press("Escape");
  await dialog.waitFor({ state: "hidden" });
  results.push({ check: "keyboard-dialog-focus-return", passed: await search.evaluate(el => document.activeElement === el) });
  results.push({ check: "reduced-motion-media", passed: await page.evaluate(() => matchMedia("(prefers-reduced-motion: reduce)").matches) });
  await page.goto("http://127.0.0.1:8876/");
  await page.getByRole("heading", { name: "Trust, but verify.", exact: true }).waitFor();
  await page.addScriptTag({ url: "/__accessibility-check.js" });
  results.push({ view: "Landing", violations: await page.evaluate(async () => {
    const report = await window.axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa"] } });
    return report.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.map(n => ({ target: n.target, summary: n.failureSummary })) }));
  }) });
  results.push({ check: "reduced-motion-simulation-paused", passed: await page.getByRole("button", { name: "Play", exact: true }).count() > 0 });
  await page.setViewportSize({ width: 390, height: 844 });
  results.push({ check: "mobile-no-page-overflow", passed: await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth) });
  const engine = page.context().browser().browserType().name();
  await page.screenshot({ path: `output/playwright/completion-${engine}.png`, fullPage: true });
  results.push({ check: "page-errors", errors });
  if (results.some(result => result.passed === false || result.violations?.length || result.errors?.length)) {
    throw new Error(JSON.stringify(results));
  }
  return results;
}
