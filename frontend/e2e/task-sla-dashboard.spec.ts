import { expect, test } from "@playwright/test";

test("creates, completes, and reports a task in the SLA dashboard", async ({
  page,
}) => {
  const initialResponse = await page.request.get(
    "http://127.0.0.1:8000/api/dashboard/summary",
  );
  expect(initialResponse.ok()).toBeTruthy();
  const initialSummary = await initialResponse.json();
  const title = `E2E SLA task ${Date.now()}`;

  await page.goto("/");
  await expect(page.getByRole("region", { name: "SLA dashboard" })).toBeVisible();
  await page.getByLabel("Task title").fill(title);
  await page.getByRole("combobox", { name: "Priority" }).selectOption("High");

  const createResponse = page.waitForResponse(
    (response) =>
      response.url().endsWith("/api/tasks") &&
      response.request().method() === "POST",
  );
  await page.getByRole("button", { name: "Create task" }).click();
  const created = await (await createResponse).json();

  expect(
    Date.parse(created.due_at) - Date.parse(created.created_at),
  ).toBe(4 * 60 * 60 * 1000);

  const taskCard = page.getByRole("listitem").filter({ hasText: title });
  await expect(taskCard).toBeVisible();
  await expect(taskCard.getByText("High", { exact: true })).toBeVisible();
  await expect(taskCard.getByText("Created", { exact: true })).toBeVisible();
  await expect(taskCard.getByText("Due", { exact: true })).toBeVisible();
  await expect(
    page.getByRole("article", { name: "Total tasks" }).locator("strong"),
  ).toHaveText(String(initialSummary.total_tasks + 1));
  await expect(
    page.getByRole("article", { name: "Pending" }).locator("strong"),
  ).toHaveText(String(initialSummary.pending_tasks + 1));

  await taskCard.getByRole("button", { name: "Mark complete" }).click();
  await expect(
    taskCard.getByText("Completed", { exact: true }).first(),
  ).toBeVisible();
  await expect(taskCard.getByText("Overdue", { exact: true })).toHaveCount(0);
  await expect(
    page.getByRole("article", { name: "Completed" }).locator("strong"),
  ).toHaveText(String(initialSummary.completed_tasks + 1));
  await expect(
    page
      .getByRole("group", { name: "Tasks by priority" })
      .locator("span")
      .filter({ hasText: /^High/ })
      .locator("strong"),
  ).toHaveText(String(initialSummary.by_priority.high + 1));
});
