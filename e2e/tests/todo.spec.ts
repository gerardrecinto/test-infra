import { expect, test } from "@playwright/test";

test.beforeEach(async ({ page }) => { await page.goto("/"); });

test("adds a task and clears the input", async ({ page }) => {
  await page.getByLabel("New task").fill("buy brake pads");
  await page.getByRole("button", { name: "Add" }).click();
  await expect(page.getByRole("listitem")).toHaveText(["buy brake pads"]);
  await expect(page.getByLabel("New task")).toHaveValue("");
});

test("ignores a blank task", async ({ page }) => {
  await page.getByLabel("New task").fill("   ");
  await page.getByRole("button", { name: "Add" }).click();
  await expect(page.getByRole("listitem")).toHaveCount(0);
});

test("completes a task by its labelled checkbox", async ({ page }) => {
  await page.getByLabel("New task").fill("rotate tires");
  await page.keyboard.press("Enter");
  await page.getByLabel("Done: rotate tires").check();
  await expect(page.getByRole("listitem")).toHaveClass("done");
});
