// One real browser, one real backend: sign in as Arjun, move an order, and watch the live feed notice it.
//   npm install --no-save playwright && npx playwright install chromium     (once)
//   node e2e/smoke.mjs [http://localhost:5173] [folder-for-screenshots]
import { chromium } from "playwright";

const [url = "http://localhost:5173", folder] = process.argv.slice(2);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 });
const problems = [];
page.on("pageerror", (error) => problems.push(error.message));
page.on("console", (message) => message.type() === "error" && !/copilot|agent|404|50\d/.test(message.text() + message.location().url) && problems.push(message.text()));
const shot = async (name) => folder && (await page.screenshot({ path: `${folder}/${name}.png` }));

await page.goto(url);
await shot("login");
await page.getByLabel("Username").fill("arjun");
await page.getByLabel("Password").fill(process.env.MERIDIAN_DEMO_PASSWORD ?? "meridian-demo");
await page.getByRole("button", { name: "Sign in" }).click();
await page.getByText("Live", { exact: true }).waitFor();
await page.getByText("Where the open orders are").waitFor();
await page.waitForTimeout(700);
await shot("overview");

await page.getByRole("link", { name: "Orders", exact: true }).click();
await page.getByRole("button", { name: "paid", exact: true }).click();
await page.locator("tbody tr").first().waitFor();
await shot("orders");
const id = await page.locator("tbody tr .link").first().innerText();
await page.locator("tbody tr").first().click();
await page.getByRole("button", { name: "Start picking" }).click();
await page.getByRole("button", { name: "Mark as packed" }).waitFor();
await shot("order");
await page.keyboard.press("Escape");

await page.getByRole("link", { name: "Overview" }).click();
await page.getByText(`Order ${id} is now picking`).first().waitFor({ timeout: 5000 });
await page.goto(`${url}/#stock?low=1`);
await page.locator("tbody tr").first().waitFor();
await shot("stock");
await page.getByRole("link", { name: "Copilot" }).click();
await page.waitForTimeout(600);
await shot("copilot");
await browser.close();
if (problems.length) {
  console.error("The browser reported errors:\n" + problems.join("\n"));
  process.exit(1);
}
console.log(`PASS  order ${id} moved to picking and the live feed showed it`);
