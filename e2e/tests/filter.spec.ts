import { expect, test } from "@playwright/test";

test("filters active and done tasks", async ({ page }) => {
  await page.goto("/");
  for (const t of ["one", "two"]) {
    await page.getByLabel("New task").fill(t);
    await page.keyboard.press("Enter");
  }
  await page.getByLabel("Done: one").check();
  await page.getByRole("button", { name: "Active" }).click();
  await expect(page.getByRole("listitem")).toHaveText(["two"]);
  await page.getByRole("button", { name: "Done" }).click();
  await expect(page.getByRole("listitem")).toHaveText(["one"]);
  await expect(page.getByRole("button", { name: "Done" })).toHaveAttribute("aria-pressed", "true");
});
