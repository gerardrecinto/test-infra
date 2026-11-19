import { expect, test } from "@playwright/test";

test("tasks survive a reload", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("New task").fill("keep me");
  await page.keyboard.press("Enter");
  await page.reload();
  await expect(page.getByRole("listitem")).toHaveText(["keep me"]);
});

test("sync reports the count after its delay without a fixed sleep", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("New task").fill("a");
  await page.keyboard.press("Enter");
  await page.getByRole("button", { name: "Sync" }).click();
  await expect(page.getByRole("status")).toHaveText("Synced 1 items");
});
