const test = require("node:test");
const assert = require("node:assert/strict");
const L = require("../site_src/logic.js");

const days = [{ date: "2026-12-24" }, { date: "2026-12-25" }, { date: "2026-12-31" }];

test("beijingNow converts to UTC+8", () => {
  assert.deepEqual(L.beijingNow(new Date("2026-12-26T16:30:00Z")), { date: "2026-12-27", minutes: 30 });
});

test("parseNowParam", () => {
  assert.deepEqual(L.parseNowParam("?now=2026-12-27T11:40"), { date: "2026-12-27", minutes: 700 });
  assert.deepEqual(L.parseNowParam("?view=all&now=2026-12-24T08:05"), { date: "2026-12-24", minutes: 485 });
  assert.equal(L.parseNowParam("?x=1"), null);
});

test("pickDay today / before trip / after trip", () => {
  assert.deepEqual(L.pickDay(days, { date: "2026-12-25" }), { index: 1, isToday: true, daysUntil: 0 });
  assert.deepEqual(L.pickDay(days, { date: "2026-12-07" }), { index: 0, isToday: false, daysUntil: 17 });
  assert.deepEqual(L.pickDay(days, { date: "2027-01-02" }), { index: 2, isToday: false, daysUntil: 0 });
});

test("currentSlotRank boundaries", () => {
  assert.equal(L.currentSlotRank(629), 0);
  assert.equal(L.currentSlotRank(630), 1);
  assert.equal(L.currentSlotRank(899), 1);
  assert.equal(L.currentSlotRank(900), 2);
});

test("mealStates marks past and next", () => {
  const items = [
    { kind: "meal", slot: "เช้า", backup: false },
    { kind: "activity", slot: "เช้า" },
    { kind: "meal", slot: "เที่ยง", backup: false },
    { kind: "meal", slot: "เย็น", backup: false },
    { kind: "meal", slot: "เย็น", backup: true },
  ];
  assert.deepEqual(L.mealStates(items, true, 700), ["past", "", "next", "", ""]);
  assert.deepEqual(L.mealStates(items, false, 700), ["", "", "", "", ""]);
  assert.deepEqual(L.mealStates(items, true, 1200), ["past", "", "past", "next", ""]);
});

test("filterRestaurants", () => {
  const rs = [
    { id: 1, zh: "四季民福", en: "Siji Minfu", area: "Qianmen", type: "เป็ด", category: 1, excluded: false },
    { id: 2, zh: "胡大", en: "Hu Da", area: "Guijie", type: "กุ้ง", category: 3, excluded: true },
  ];
  assert.deepEqual(L.filterRestaurants(rs).map(r => r.id), [1]);
  assert.deepEqual(L.filterRestaurants(rs, { showExcluded: true }).map(r => r.id), [1, 2]);
  assert.deepEqual(L.filterRestaurants(rs, { category: 3, showExcluded: true }).map(r => r.id), [2]);
  assert.deepEqual(L.filterRestaurants(rs, { query: "SIJI" }).map(r => r.id), [1]);
  assert.deepEqual(L.filterRestaurants(rs, { query: "四季" }).map(r => r.id), [1]);
});

test("nearby excludes planned and excluded", () => {
  const rs = [
    { id: 1, zone: "dcn", excluded: false }, { id: 2, zone: "dcn", excluded: true },
    { id: 3, zone: "dcn", excluded: false }, { id: 4, zone: "hotel", excluded: false },
  ];
  assert.deepEqual(L.nearby(rs, ["dcn", "hotel"], [3]).map(g => [g.zone, g.items.map(r => r.id)]), [["dcn", [1]], ["hotel", [4]]]);
});

test("groupByCategory drops empty groups", () => {
  const cats = [{ id: 1 }, { id: 2 }, { id: 3 }];
  const out = L.groupByCategory([{ id: 9, category: 3 }, { id: 8, category: 1 }], cats);
  assert.deepEqual(out.map(g => [g.category.id, g.items.map(r => r.id)]), [[1, [8]], [3, [9]]]);
});
