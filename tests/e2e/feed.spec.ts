import { test, expect } from "@playwright/test";

test("public share page renders a published kural", async ({ page }) => {
  await page.goto("http://localhost:3000/p/tk.0001");
  await expect(page.getByText("அகர முதல எழுத்தெல்லாம் ஆதி")).toBeVisible();
  await expect(page.getByRole("link", { name: "Deep study" })).toBeVisible();
});

test("onboarding can reach the feed", async ({ page }) => {
  await page.goto("http://localhost:3000/");
  await page.getByRole("button", { name: "Continue" }).click();
  await page.getByRole("button", { name: "Begin reading" }).click();
  await expect(page.getByText("Thirukkural 1")).toBeVisible({ timeout: 15000 });
});
