import { expect, test } from "@playwright/test";

test("the form can be used from the keyboard alone", async ({ page }) => {
  await page.goto("/");
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("New task")).toBeFocused();
  await page.keyboard.type("keyboard only");
  await page.keyboard.press("Enter");
  await expect(page.getByRole("listitem")).toHaveText(["keyboard only"]);
});

test("every control has an accessible name", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("New task").fill("x");
  await page.keyboard.press("Enter");
  for (const name of ["Add", "All", "Active", "Done", "Sync", "Done: x"]) {
    await expect(page.getByRole(name === "Done: x" ? "checkbox" : "button", { name, exact: true })).toBeVisible();
  }
});
