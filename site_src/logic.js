(function (root) {
  const SLOT_RANK = { "เช้า": 0, "เที่ยง": 1, "บ่าย": 1, "เย็น": 2 };

  function beijingNow(date) {
    const f = new Intl.DateTimeFormat("en-CA", {
      timeZone: "Asia/Shanghai", year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", hourCycle: "h23",
    });
    const p = {};
    for (const x of f.formatToParts(date)) p[x.type] = x.value;
    return { date: `${p.year}-${p.month}-${p.day}`, minutes: Number(p.hour) * 60 + Number(p.minute) };
  }

  function parseNowParam(search) {
    const m = /[?&]now=(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2})/.exec(search || "");
    return m ? { date: m[1], minutes: Number(m[2]) * 60 + Number(m[3]) } : null;
  }

  function daysBetween(a, b) {
    return Math.round((Date.parse(b) - Date.parse(a)) / 86400000);
  }

  function pickDay(days, now) {
    const i = days.findIndex(d => d.date === now.date);
    if (i >= 0) return { index: i, isToday: true, daysUntil: 0 };
    if (now.date < days[0].date) return { index: 0, isToday: false, daysUntil: daysBetween(now.date, days[0].date) };
    return { index: days.length - 1, isToday: false, daysUntil: 0 };
  }

  function currentSlotRank(minutes) {
    return minutes < 630 ? 0 : minutes < 900 ? 1 : 2;
  }

  function mealStates(items, isToday, minutes) {
    const now = currentSlotRank(minutes);
    let nextGiven = false;
    return items.map(it => {
      if (it.kind !== "meal" || !isToday) return "";
      const rank = SLOT_RANK[it.slot] ?? 2;
      if (rank < now) return "past";
      if (!it.backup && !nextGiven) { nextGiven = true; return "next"; }
      return "";
    });
  }

  function filterRestaurants(list, { category = 0, query = "", showExcluded = false } = {}) {
    const q = query.trim().toLowerCase();
    return list.filter(r =>
      (showExcluded || !r.excluded) &&
      (!category || r.category === category) &&
      (!q || [r.zh, r.en, r.area, r.type].join(" ").toLowerCase().includes(q)));
  }

  function nearby(restaurants, zoneIds, excludeIds) {
    const skip = new Set(excludeIds);
    return zoneIds.map(z => ({ zone: z, items: restaurants.filter(r => r.zone === z && !r.excluded && !skip.has(r.id)) }));
  }

  function groupByCategory(items, categories) {
    return categories
      .map(c => ({ category: c, items: items.filter(r => r.category === c.id) }))
      .filter(g => g.items.length);
  }

  const L = { beijingNow, parseNowParam, pickDay, currentSlotRank, mealStates, filterRestaurants, nearby, groupByCategory };
  if (typeof module !== "undefined" && module.exports) module.exports = L;
  else root.L = L;
})(this);
