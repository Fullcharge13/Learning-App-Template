import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { loadConfig, saveKey, themeKey } from "../../src/config.js";

test("loadConfig({}): 기본값", () => {
  const c = loadConfig({});
  assert.equal(c.id, "learning-app");
  assert.equal(c.lang, "ko");
  assert.equal(c.keepExample, false);
  assert.deepEqual(Object.keys(c).sort(), ["color", "iconText", "id", "keepExample", "lang", "name", "tagline"]);
});

test("loadConfig: 이상한 입력도 기본값", () => {
  for (const bad of [null, undefined, "x", 3, []]) assert.equal(loadConfig(bad).id, "learning-app");
  assert.equal(loadConfig({ lang: "fr" }).lang, "ko");
  assert.equal(loadConfig({ lang: "en" }).lang, "en");
  assert.equal(loadConfig({ color: "red" }).color, "#3b6ef5");
  assert.equal(loadConfig({ keepExample: "yes" }).keepExample, false);
  assert.equal(loadConfig({ keepExample: true }).keepExample, true);
});

test("id: /^[a-z0-9-]{2,40}$/ 아니면 learning-app", () => {
  assert.equal(loadConfig({ id: "Bad Id!" }).id, "learning-app");
  assert.equal(loadConfig({ id: "a" }).id, "learning-app");
  assert.equal(loadConfig({ id: "a".repeat(41) }).id, "learning-app");
  assert.equal(loadConfig({ id: "prep-2" }).id, "prep-2");
});

test("saveKey·themeKey", () => {
  assert.equal(saveKey(loadConfig({ id: "prep" })), "prep.save");
  assert.equal(themeKey(loadConfig({ id: "prep" })), "prep.theme");
});

test("app.config.json은 그대로 읽힌다", () => {
  const raw = JSON.parse(readFileSync(new URL("../../app.config.json", import.meta.url), "utf8"));
  const c = loadConfig(raw);
  assert.equal(c.id, "interview-prep");
  assert.equal(c.name, "면접 준비 노트");
  assert.equal(c.iconText, "면");
});
