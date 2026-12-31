// One Earth, year by year from 2026 to 3026. Troubles last for years, overlap, and make other troubles more likely.
// The same number always gives the same future.
const START = 2026, SPAN = 1000, TYPE1 = 1e16, RESERVES = 39400 // EJ of known oil, gas and coal

// [group, name, how big it is on screen, is it a crisis?, how many years it lasts]
const KINDS = {
  water: ["Water, food and nature", "World water shortage", 2, 1, 8, 40], famine: ["Water, food and nature", "World food shortage", 2, 1, 2, 8], blight: ["Water, food and nature", "A disease kills the main crops", 1, 1, 2, 6],
  share: ["Water, food and nature", "Hungry people share what they have", 1, 0, 0, 0], eatDead: ["Water, food and nature", "Starving people eat the dead", 2, 0, 0, 0],
  soil: ["Water, food and nature", "Soil and fertilizer run out", 2, 1, 40, 150], nature: ["Water, food and nature", "Insects, forests and fish collapse together", 2, 1, 60, 200], fuelGone: ["Water, food and nature", "Oil, gas and coal run out", 1, 0, 0, 0], clean: ["Water, food and nature", "They stop using oil and coal before it runs out", 1, 0, 0, 0],
  covid: ["Disease", "A virus outbreak like COVID-19", 1, 1, 2, 4], plague: ["Disease", "A pandemic as bad as 1918, or worse", 2, 1, 2, 5], superbug: ["Disease", "Antibiotics stop working", 2, 1, 20, 80], madePlague: ["Disease", "A disease that somebody made", 2, 1, 3, 7], mirror: ["Disease", "Mirror bacteria escape from a lab", 2, 1, 20, 60],
  full: ["How many people there are", "The Earth is full, with about 11 billion people", 1, 0, 0, 0], shrink: ["How many people there are", "Fewer than 3 billion, because few children are born", 1, 0, 0, 0], popFall: ["How many people there are", "Population collapse: fewer than 1 billion", 2, 0, 0, 0], sterile: ["How many people there are", "Most people become infertile", 2, 1, 60, 150], move: ["How many people there are", "Hundreds of millions have to leave home", 2, 1, 8, 30],
  faith: ["Who rules", "One religion takes over the world", 2, 0, 0, 0], dictator: ["Who rules", "One dictator rules the world", 2, 1, 0, 0], united: ["Who rules", "One peaceful world government", 2, 0, 0, 0], aiRules: ["Who rules", "AI takes over and rules humans", 2, 0, 0, 0],
  golden: ["AI", "AI and humans end hunger, disease and hard work", 2, 0, 0, 0], jobs: ["AI", "AI takes most jobs", 2, 1, 15, 50], aiOff: ["AI", "Humans shut AI down", 2, 0, 0, 0], rights: ["AI", "AI gets rights", 1, 0, 0, 0], merged: ["AI", "Humans and machines become one", 2, 0, 0, 0], aiKills: ["AI", "AI destroys humanity", 2, 0, 0, 0], aiEnds: ["AI", "AI destroys itself", 2, 0, 0, 0], aiWar: ["AI", "AIs fight each other", 2, 1, 1, 6], cyber: ["AI", "A computer virus stops the world", 2, 1, 1, 3], drones: ["AI", "Robot weapons get out of control", 2, 1, 2, 10],
  nukeBig: ["War and collapse", "Nuclear war between big powers", 2, 1, 8, 15], nukeSmall: ["War and collapse", "Nuclear war between two countries", 2, 1, 5, 10], worldWar: ["War and collapse", "A world war", 2, 1, 3, 9], bomb: ["War and collapse", "Terrorists set off a nuclear bomb", 1, 1, 2, 5], disarm: ["War and collapse", "All nuclear weapons are taken apart", 1, 0, 0, 0], crash: ["War and collapse", "The world economy crashes", 1, 1, 5, 15], revolt: ["War and collapse", "Revolution over jobs and money", 1, 1, 3, 9], decay: ["War and collapse", "Civilization slowly falls apart", 2, 0, 0, 0], collapse: ["War and collapse", "Machines stop, and people farm by hand", 2, 0, 0, 0], stone: ["War and collapse", "Back to the Stone Age", 2, 0, 0, 0], extinct: ["War and collapse", "The last human dies", 2, 0, 0, 0], forget: ["War and collapse", "Knowledge gets lost", 1, 0, 0, 0],
  hot: ["Climate", "Warming of more than 3 °C", 2, 1, 1, 1], sea1: ["Climate", "The sea rises by 1 metre", 1, 0, 0, 0], sea3: ["Climate", "The sea rises by 3 metres", 2, 0, 0, 0], sea6: ["Climate", "The sea rises by 6 metres", 2, 0, 0, 0], tipping: ["Climate", "The warming starts to feed itself", 1, 0, 0, 0], current: ["Climate", "The Atlantic current stops", 2, 1, 200, 600], ocean: ["Climate", "The oceans suffocate", 2, 1, 200, 600], dim: ["Climate", "People dim the Sun to cool the Earth", 1, 0, 0, 0], shock: ["Climate", "They stop dimming it, and the heat comes back at once", 2, 1, 10, 20], wall: ["Climate", "So much power that it heats the Earth", 1, 0, 0, 0],
  storm: ["Sky and ground", "A solar storm like the one in 1859", 1, 1, 1, 3], superflare: ["Sky and ground", "A giant solar flare burns out the grids", 2, 1, 2, 6], quake: ["Sky and ground", "An earthquake destroys a megacity", 1, 1, 1, 2], tambora: ["Sky and ground", "A year without summer after an eruption", 1, 1, 1, 3], volcano: ["Sky and ground", "A supervolcano", 2, 1, 6, 12], tsunami: ["Sky and ground", "A mega-tsunami", 1, 1, 1, 2], rockSmall: ["Sky and ground", "A 50-metre asteroid hits", 1, 0, 0, 0], rock: ["Sky and ground", "An asteroid of 1 km or more hits", 2, 1, 5, 10], poles: ["Sky and ground", "The Earth's magnetic shield fails", 2, 1, 200, 800], lava: ["Sky and ground", "Lava floods a continent", 2, 1, 900, 900], nearStar: ["Sky and ground", "A star explodes too close", 2, 1, 10, 30],
  fusion: ["New ways to live", "Fusion power works", 1, 0, 0, 0], edited: ["New ways to live", "Children are designed before birth", 1, 0, 0, 0], ageless: ["New ways to live", "Ageing is cured", 2, 0, 0, 0], virtual: ["New ways to live", "People move into virtual worlds", 1, 0, 0, 0], wild: ["New ways to live", "Wilderness takes the cities back", 1, 0, 0, 0],
  mars: ["Space", "A city on Mars", 2, 0, 0, 0], marsWar: ["Space", "Mars fights the Earth", 2, 1, 2, 6], junk: ["Space", "Space scrap locks people in", 1, 0, 0, 0], space: ["Space", "Industry moves into space", 2, 0, 0, 0], type1: ["Space", "Type 1: they use all that the Earth offers", 2, 0, 0, 0], signal: ["Space", "A message from aliens", 2, 0, 0, 0], visit: ["Space", "Aliens arrive", 2, 0, 0, 0],
  goo: ["Hardly ever", "Tiny robots eat everything", 2, 0, 0, 0], physics: ["Hardly ever", "A physics experiment destroys the Earth", 2, 0, 0, 0],
}

// What makes what more likely, and how many times more likely, while the first one is going on
const LINKS = {
  water: { hot: 2.5, current: 1.6, ocean: 1.2, nature: 1.6 },
  famine: { water: 4, blight: 5, nukeBig: 60, nukeSmall: 25, volcano: 50, rock: 50, tambora: 18, shock: 12, worldWar: 3, current: 3, nature: 4, soil: 4, hot: 2, ocean: 2, superflare: 6, crash: 1.6, plague: 2, cyber: 2, nearStar: 20 },
  move: { hot: 3, sea: 1.6, water: 3, famine: 4, worldWar: 4, nukeSmall: 8, nukeBig: 10, current: 3, volcano: 4 },
  covid: { move: 1.5, nature: 1.4, hot: 1.2 }, plague: { famine: 2.5, move: 2, worldWar: 2.5, nukeBig: 4, superbug: 2, nature: 1.5 }, madePlague: { worldWar: 6, bomb: 3, revolt: 2, aiWar: 2 },
  crash: { worldWar: 4, covid: 4, plague: 6, cyber: 4, famine: 2.5, water: 1.5, nukeSmall: 8, bomb: 3, superflare: 8, jobs: 2, volcano: 5, storm: 2 },
  revolt: { famine: 4, crash: 4, jobs: 5, water: 2.5, dictator: 1.5, plague: 2, move: 1.5 },
  worldWar: { water: 2.2, famine: 2.2, crash: 2, move: 1.8, revolt: 1.6, bomb: 5, cyber: 2, nukeSmall: 5, hot: 1.3, aiWar: 2 },
  nukeSmall: { worldWar: 6, water: 2.5, famine: 2, bomb: 4, move: 1.5, revolt: 1.5, cyber: 1.8 }, nukeBig: { worldWar: 14, nukeSmall: 12, bomb: 6, cyber: 2.5, drones: 2, water: 1.4, famine: 1.4, storm: 1.5 },
  bomb: { worldWar: 2, revolt: 3, dictator: 1.5, move: 1.4 }, drones: { worldWar: 7, revolt: 2 }, cyber: { worldWar: 5, aiWar: 6, drones: 2, revolt: 1.6, storm: 1.5 }, aiWar: { worldWar: 5, cyber: 2 },
  dictator: { revolt: 5, worldWar: 4, crash: 3, famine: 2, nukeBig: 4, bomb: 2, plague: 2 }, faith: { plague: 4, famine: 3, nukeBig: 6, worldWar: 2.5, crash: 1.5, jobs: 1.5 }, united: { nukeBig: 7, worldWar: 5, nukeSmall: 5, plague: 1.6 }, disarm: { nukeSmall: 9, nukeBig: 6, bomb: 5 },
  aiOff: { jobs: 5, revolt: 4, cyber: 5, aiWar: 6, drones: 4, crash: 1.6 }, aiRules: { worldWar: 3, crash: 1.8, revolt: 1.8, cyber: 2, jobs: 1.5, famine: 1.5 }, nature: { hot: 2, water: 1.6, ocean: 2 }, superbug: { plague: 1.5, worldWar: 1.5 }, blight: { hot: 1.6, nature: 2 },
  dim: { hot: 6, famine: 2.5, water: 1.8 }, decay: { water: 2.5, famine: 2.5, crash: 3, soil: 4, nature: 3, revolt: 2, move: 1.5 }, junk: { worldWar: 6, superflare: 5, storm: 2 }, virtual: { jobs: 3, plague: 2, covid: 1.5 }, marsWar: { crash: 2, worldWar: 2 }, forget: { crash: 1.5, cyber: 2 },
}
const PULLS = Object.fromEntries(Object.entries(LINKS).map(([k, l]) => [k, Object.entries(l)]))
const CHANCE = { // for one year in which nothing else is going on
  water: .006, famine: .0022, blight: .0008, covid: .029, plague: .0022, superbug: .0018, madePlague: .00022, move: .0016, crash: .007, revolt: .0022, worldWar: .0068, nukeSmall: .0068, nukeBig: .0017, bomb: .0012, drones: .0004, cyber: .006, aiWar: .00012,
  storm: .003, superflare: 1 / 1500, quake: 1 / 150, tambora: 1 / 700, volcano: 1 / 17000, tsunami: 1 / 10000, rockSmall: 1 / 1000, rock: 1 / 600000, poles: 1 / 65000, lava: 1 / 2.5e7, nearStar: 1 / 1.6e8, goo: 2e-6, physics: 1e-10, mirror: .00001,
}

// How much of the food is missing, and how many years of life are lost, while something is going on
const HUNGER = { famine: .26, water: .05, blight: .08, soil: .16, nature: .14, current: .04, ocean: .04, volcano: .34, rock: .4, nukeSmall: .13, nukeBig: .46, worldWar: .07, shock: .1, crash: .03, move: .02, tambora: .06, superflare: .06, lava: .3 }
const LOSS = { famine: 9, water: 2, plague: 6, covid: 1.6, superbug: 7, madePlague: 20, mirror: 25, worldWar: 6, nukeSmall: 8, nukeBig: 28, revolt: 1, crash: 1, move: 1, volcano: 12, hot: 1.5, nature: 4, drones: 4, aiWar: 5 }
function dice(seed) { let a = seed * 2654435761 >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 } }
const seaFor = t => { const at = [[-9, 0], [0, 0], [1.5, 6.5], [2, 10], [3, 17], [5, 32], [8, 58], [10, 70], [99, 70]]; for (let i = 1; i < at.length; i++) if (t < at[i][0]) { const [a, b] = at[i - 1], [c, d] = at[i]; return b + (d - b) * (t - a) / (c - a) } return 70 }

function future(seed, keep = true) {
  const r = dice(seed), normal = () => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r()), pick = a => a[Math.floor(r() * a.length)], between = (a, b) => a * (b / a) ** r()
  for (let i = 0; i < 5; i++) r()
  const s = { year: START, pop: 8.3, level: 3, power: 600.3e18 / 3.156e7, ai: "partners", order: "many", space: false, fuel: 1, heat: [.49, .63, .28], sea: .2, soot: 0, temp: 1.4, food: 1, lately: 1, tall: 165, bmi: 24.6, life: 73.3, kids: 2.2, trust: 46, work: 22 }
  const events = [], line = [], seen = {}, until = {}, latest = {}
  const on = k => k == "sea" ? s.sea > 1 : until[k] > s.year
  // what nobody can know in advance is drawn once for every future
  const badAI = Math.min(.9, .05 * Math.exp(1.45 * normal())), warRisk = Math.exp(.6 * normal() - .18), greener = 30 + 120 * r(), fuelAll = RESERVES * Math.exp(.3 + .9 * r() + .35 * normal()), lesson = Math.exp(-2 - 5 * r()), steady = r() < .3
  const leaves = between(2e-4, .01), rebuild = between(60, 4000), ruleLasts = between(60, 1e5), believe = between(1e-6, 4e-4), tyrant = between(3e-6, 2e-4), unite = between(1e-5, 1e-3), others = r() < .3 ? between(1e-8, 1e-4) : 0, phosphate = between(300, 1500), smart = between(.0005, .02), orderLasts = { faith: between(60, 5000), dictator: between(20, 2000), united: between(60, 1e4) }
  const low = [165, 73.3, 1]; let growth = .014, growFor = 30 + 60 * r(), births = -.001 - .006 * r(), birthsFor = 100 + 300 * r(), peace = 0, born = START, share = .86, burned = 0, mined = 0, room = 11, lastHit = START, topPower = s.power, lowest = 3, shade = 0, junk = 0, hottest = 1.4, quiet = 0, golden = false, ageless = false, merged = false, rights = false, disarmed = false, mars = 0, wall = false, first1 = 0, most = 0, busy = 0, same = true

  const why = k => Object.entries(LINKS[k] || {}).filter(([c, x]) => x >= 1.5 && on(c)).sort((a, b) => b[1] - a[1]).slice(0, 2).map(([c]) => c == "sea" ? latest.sea1 : latest[c]).filter(i => i !== undefined)
  function start(k, by = why(k), more = {}) {
    const [, , big, , a, b] = KINDS[k] || [0, 0, 1, 0, 0, 0]
    seen[k] = (seen[k] || 0) + 1; events.push({ year: s.year, kind: k, big: more.big ?? (seen[k] > 1 && /covid|quake|storm|cyber|crash|tambora|junk|blight/.test(k) || seen[k] > 3 && /move|famine|water|revolt|plague|dim/.test(k) ? 0 : big), n: seen[k], by: [...new Set(by)], ...more }); latest[k] = events.length - 1
    if (b) until[k] = s.year + Math.round(a + (b - a) * r())
    return latest[k]
  }
  const pull = k => { let m = 1; const l = PULLS[k]; if (l) for (let i = 0; i < l.length; i++) if (on(l[i][0])) m *= l[i][1]; return m < 80 ? m : 80 }
  const happens = p => p > 0 && r() < p
  const drawn = (p, k) => { const u = r(); return u < p * 80 && u < Math.min(.6, p * pull(k)) } // looks for causes only when it could matter
  const may = (k, x = 1, p = CHANCE[k]) => !on(k) && drawn(p * x, k) && (start(k), true)
  const once = (k, p, x = 1) => !seen[k] && drawn(p * x, k) && (start(k), true)
  const crises = () => { const l = []; for (const k in until) if (until[k] > s.year && KINDS[k]?.[3]) l.push(k); return l }

  function fall(to, by) {
    if (to >= s.level) return
    s.level = to; lowest = Math.min(lowest, to); lastHit = s.year; if (s.pop > 0) s.pop = Math.min(s.pop, to == 1 ? .03 : 1.6)
    s.power = to == 0 ? 0 : s.pop * 1e9 * (to == 2 ? 700 : 300); s.order = "many"; golden = ageless = merged = rights = disarmed = false; until.jobs = until.dictator = until.crash = 0
    if (s.ai != "alone") s.ai = "none"
    start(to == 0 ? "extinct" : to == 1 ? "stone" : "collapse", by); quiet = 0
  }
  // Somebody dies. The more troubles there are at once, the more likely it is that everything stops
  function hit(k, deaths, c3 = 0, c1 = 0, c0 = 0) {
    const load = Math.max(0, crises().length - 1), rich = s.space && s.power >= TYPE1, by = [latest[k], ...crises().filter(c => c != k).slice(-1).map(c => latest[c])]
    deaths = Math.min(.98, deaths * (1 + .12 * load)); c3 *= 1 + .35 * load; c1 *= 1 + .35 * load; c0 *= 1 + .25 * load
    if (s.space || mars) c0 *= .3; if (rich) c1 = c3 = 0
    s.pop *= 1 - deaths; if (deaths > .04) lastHit = s.year; const x = r()
    if (x < c0 || s.pop < 2e-5) { s.pop = 0; if (s.ai == "alone") return; if (/partners|rules/.test(s.ai) && r() < .3) { s.ai = "alone"; start("aiAlone", by, { big: 2 }) } else fall(0, by) }
    else if (s.level == 2 ? x < c0 + c1 : x < c0 + c1) fall(1, by)
    else if (x < c0 + c1 + c3) fall(2, by)
    else if (s.level == 3) { s.power *= 1 - deaths * .7; if (deaths > .05) { growth = Math.max(growth, .008); growFor = 50 } }
  }

  while (s.year <= START + SPAN) {
    const t = s.year - START, people = s.pop > 0, machines = s.level == 3, rich = s.space && s.power >= TYPE1, calm = golden ? .25 : 1, old = tau => Math.exp(-t / tau)
    // ---- how many people
    if (people && machines) {
      if (--birthsFor < 0) { births = pick([-.004, -.002, 0, .001, .002]); birthsFor = 100 + 300 * r() }
      s.pop = Math.min(s.space ? 14 : room, s.pop * Math.exp((t < 58 && births < 0 && !seen.sterile ? Math.log(10.3 / 8.3) / 58 : births) + (ageless ? .0015 : 0) + (s.order == "faith" ? .001 : 0)))
      if (s.pop < 1.5 && births < 0 && happens(.01)) births = .003
      if (t > 60 && s.pop < 3 && !seen.shrink && s.year - lastHit > 60) start("shrink", []); if (s.pop < 1 && !seen.popFall && s.year - lastHit > 80) start("popFall", []); if (s.pop > 10.95 && !seen.full) start("full", [])
      if (s.pop < .2 && !/partners|rules/.test(s.ai)) fall(2, [latest.popFall ?? latest.shrink].filter(i => i !== undefined))
    } else if (people) s.pop += ((s.level == 2 ? .9 : .008) - s.pop) * (s.level == 2 ? .006 : .004)
    // ---- energy
    if (machines) {
      if (--growFor < 0) { growth = pick(steady ? [-.004, -.002, 0, 0, .002, .003, .004] : [-.004, 0, .002, .004, .008, .012, .018]) * (/alone|rules/.test(s.ai) ? 1.3 : 1); growFor = 50 + 150 * r() }
      let g = growth * ({ faith: .5, dictator: .6 }[s.order] || 1) + (golden ? .003 : 0) + (seen.fusion ? .002 : 0)
      if (!s.space && s.power > 6e14) { if (!wall) { wall = true; start("wall", []) } g = Math.min(g, .001); if (s.year > junk && happens(leaves)) { s.space = true; start("space", []); growth = .012; growFor = 200 } }
      s.power *= Math.exp(g); topPower = Math.max(topPower, s.power); if (s.power >= TYPE1 && !first1) { first1 = s.year; start("type1", []) }
      share *= Math.exp(-1 / (seen.fusion ? greener * .6 : greener)); const all = s.power * 3.156e7 / 1e18, need = all * share, use = Math.min(need, (fuelAll - burned) * .022)
      if (need > use) { s.power *= 1 - .5 * (need - use) / all; share = use / all }
      burned += use; const w = use * .021 * 1.65 / 1000; s.heat[0] += w * .35; s.heat[1] += w * .45; s.heat[2] += w * .2; s.fuel = 1 - burned / fuelAll
      if (s.fuel < .1 && !seen.fuelGone) start("fuelGone", []); if (share < .06 && s.fuel > .15 && !seen.clean) start("clean", seen.fusion ? [latest.fusion] : [])
    } else if (s.level > 0) s.power = s.pop * 1e9 * (s.level == 2 ? 700 : 300)
    // ---- climate
    s.heat[0] *= Math.exp(-1 / 2500); s.heat[1] *= Math.exp(-1 / 10000); s.heat[2] *= Math.exp(-1 / 150000)
    const waste = machines ? Math.min(s.power, 2e15) / 5.1e14 * .8 * (s.space ? .25 : 1) : 0, warm = s.heat[0] + s.heat[1] + s.heat[2] + waste - (s.year < shade ? 1.5 : 0)
    s.soot *= Math.exp(-1 / 6); s.temp = warm - 9 * s.soot; hottest = Math.max(hottest, warm)
    s.sea += (seaFor(warm) - s.sea) * (1 - Math.exp(-1 / Math.max(1500, 4500 - 550 * Math.max(0, warm))))
    if (warm > 3) { if (!on("hot") && !seen.hot) start("hot", []); until.hot = s.year + 1 }
    for (const [k, m] of [["sea1", 1], ["sea3", 3], ["sea6", 6]]) if (s.sea > m && !seen[k]) start(k, latest.hot !== undefined ? [latest.hot] : [])
    if (warm > 2.5) once("tipping", .001 * (warm - 2.2)) && (s.heat[1] += .8); if (warm > 2) once("current", .0012 * (warm - 1.5)) && people && hit("current", .02 + .05 * r(), .02)
    if (warm > 4) once("ocean", .0008 * (warm - 3.5)) && people && hit("ocean", .05 + .08 * r(), .04)

    if (people && machines) {
      // ---- water, food, nature, illness
      if (!rich) {
        if (may("water", Math.max(0, s.pop / 8 * (1 + .3 * (warm - 1.4)) - .4) * calm * (s.power > 3e14 ? .15 : 1))) hit("water", .004 + .02 * r(), .008)
        if (may("famine", Math.min(1.3, s.pop / 6) * (1 + .3 * Math.max(0, warm - 1.4)) * calm)) hit("famine", .01 + .06 * r(), .02, .001)
        if (may("blight", calm)) hit("blight", .005 + .02 * r(), .005)
        if (mined >= 0 && (mined += s.pop / 8) > phosphate) { mined = -1; if (r() > .5 && !golden) { start("soil", []); room = 5; hit("soil", .15, .05) } }
        if (s.pop > 4) once("nature", .0005, calm) && hit("nature", .06 + .15 * r(), .06, .005)
      }
      if (may("covid", rich ? .1 : calm)) { s.pop *= .9985; s.power *= .985 }
      if (may("plague", rich ? .1 : calm)) hit("plague", .02 + .1 * r() * r(), .012); if (may("superbug", calm * old(800))) hit("superbug", .015 + .03 * r(), .003)
      if (may("madePlague", old(700))) hit("madePlague", .15 + .55 * r(), .3, .04, .015); if (t > 15) once("mirror", CHANCE.mirror) && hit("mirror", .5 + .45 * r(), .4, .3, .15); once("sterile", .0001) && (births = -.015, birthsFor = 120)
      if (may("move", (rich ? 0 : 1) * calm)) hit("move", .003, .004)
      // ---- how they live together
      if (s.ai != "rules") {
        peace++
        const tense = Math.max(lesson, Math.exp(-peace / 144)) * warRisk * (rich ? .05 : 1) * ({ united: .1, dictator: .3 }[s.order] || 1), arms = tense * (disarmed ? .05 : 1)
        if (may("nukeBig", arms)) { s.soot = 1; peace = 0; until.worldWar = 0; hit("nukeBig", .4 + .3 * r(), .28, .07, .003) }
        else if (may("nukeSmall", arms)) { s.soot = Math.max(s.soot, .2); peace = 0; hit("nukeSmall", .02 + .14 * r(), .015) }
        else if (may("worldWar", tense)) { peace = Math.min(peace, 30); hit("worldWar", .006 + .03 * r(), .012) }
        if (may("bomb", old(400))) hit("bomb", .0005); if (may("drones", old(300))) hit("drones", .01 + .1 * r(), .05, .004)
        if (may("crash", rich ? .05 : Math.max(.2, old(600)))) { s.power *= .88; growth = Math.min(growth, 0); growFor = 20 + 30 * r(); hit("crash", .002, .004) }
        if (may("revolt", calm)) { s.power *= .94; hit("revolt", .003, .006) }
        if (s.order == "many") for (const [k, p] of [["faith", believe], ["dictator", tyrant], ["united", unite]]) { if (s.order == "many" && drawn(p, k)) { s.order = k; start(k); if (k == "dictator") until.dictator = 1e9 } }
        else if (happens(1 / orderLasts[s.order])) { until.dictator = 0; start(s.order + "Ends", [latest[s.order]]); s.order = "many" }
        if (!disarmed && drawn(.0003, "disarm")) { disarmed = true; start("disarm") } else if (disarmed && happens(1 / 500)) disarmed = false
        if (!s.space && drawn(1 / 9000, "decay")) { start("decay"); fall(2, [latest.decay]) }
        if (once("forget", .0002)) { growth = -.003; growFor = 100 }
      }
    }
    if (s.level == 3 && s.pop > 0) {
      // ---- humans and AI. It starts as a partnership
      const young = Math.exp(-(s.year - born) / 120), base = merged ? 0 : -Math.log(1 - badAI) / 110 / (rights ? 2 : 1)
      if (s.ai == "partners") {
        if (!seen.jobs && t > 3 && happens(.012 * old(80))) start("jobs", [])
        if (drawn(base * young * .9, "aiRules")) { if (r() < .62) { s.ai = "rules"; s.order = "many"; until.dictator = until.jobs = 0; start("aiRules") } else { const by = why("aiRules"); s.pop = 0; s.ai = "alone"; start("aiKills", by) } }
        else if (drawn(.0009 * young * Math.max(.3, 1.6 - s.trust / 76), "aiOff")) { s.ai = "off"; golden = false; until.jobs = 0; s.power *= .85; growth = 0; growFor = 50; start("aiOff") }
        else {
          if (!golden && happens(.0035 * Math.exp(-(s.year - born) / 250) / (1 + crises().length))) { golden = true; start("golden", [], seen.golden ? { big: 1 } : {}) }
          if (!rights && happens(.0012)) { rights = true; start("rights", []) }
          if (t > 50 && !merged && happens(.0005)) { merged = true; start("merged", []) }
          if (may("aiWar")) hit("aiWar", .02 + .12 * r(), .12, .01)
        }
      } else if (s.ai == "off") { if (happens(1 / 80)) { s.ai = "partners"; born = s.year; start("aiBack", [latest.aiOff], { big: 1 }) } }
      else if (s.ai == "rules") { if (happens(1 / ruleLasts)) { s.ai = "partners"; born = s.year; start("freed", [latest.aiRules], { big: 2 }) } else if (happens(.15 / ruleLasts)) { s.pop = 0; s.ai = "alone"; start("aiKills", [latest.aiRules]) } else if (happens(.3 / ruleLasts)) { s.ai = "off"; start("aiEnds", [latest.aiRules]); hit("aiEnds", .2, .5, .05) } }
      else if (s.ai == "none") { s.ai = "partners"; born = s.year }
      if (may("cyber", (rich ? .05 : 1) * Math.max(.3, old(400)))) { s.power *= .97; hit("cyber", .002, .004) }
      // ---- inventions and space
      if (t > 8) once("fusion", .012); if (t > 15) once("edited", .004); if (t > 30 && !ageless && happens(smart * .15)) { ageless = true; start("ageless", golden ? [latest.golden] : []) }
      if (t > 30 && once("virtual", .0005)) { births = -.006; birthsFor = 150; growth = 0; growFor = 100 }
      if (!mars && t > 15 && s.year > junk && happens(smart * .25)) { mars = s.year; start("mars", []) } else if (mars && !s.space && happens(1 / 600)) { mars = 0; start("marsLost", [latest.mars]) }
      if (mars && s.year - mars > 60 && once("marsWar", .0012)) hit("marsWar", .02, .01)
      if (!s.space && s.year > junk && drawn(.0025, "junk")) { start("junk"); junk = s.year + 60 + 150 * r() }
      if (warm > 2.3 && s.year > shade && drawn(.0008, "dim")) { start("dim"); shade = s.year + 40 + 250 * r() }
      if (t > 40) once("goo", CHANCE.goo) && hit("goo", .95, .1, .3, .55); once("physics", CHANCE.physics) && hit("physics", 1, 0, 0, 1)
    }
    if (s.year < shade && s.level < 3 || shade && s.year > shade) { if (s.level < 3) { start("shock", [latest.collapse ?? latest.stone ?? latest.extinct].filter(i => i !== undefined)); if (s.pop > 0) s.pop *= .9 } shade = 0 }
    if (s.ai == "alone" && happens(1 / 4000)) { s.ai = "none"; s.level = 0; s.power = 0; start("aiEnds", []) }
    // ---- sky and ground
    if (may("tambora")) { s.soot = Math.max(s.soot, .22); if (people) s.pop *= machines ? .998 : .97 }
    if (may("volcano")) { s.soot = Math.max(s.soot, .5); people && hit("volcano", machines ? .1 : .3, .1, .02, .0005) }
    if (may("quake")) { if (people) s.pop *= .9998 } if (may("tsunami")) { if (people) s.pop *= .997 }
    if (happens(CHANCE.rockSmall * (machines ? .5 : 1))) start("rockSmall", [])
    if (happens(CHANCE.rock * (machines ? .1 : 1))) { start("rock"); s.soot = .8; people && hit("rock", .25 + .25 * r(), .3, .15, .01) }
    if (machines && !rich) { if (may("storm")) { s.power *= .98; people && hit("storm", .003, .005) } if (may("superflare")) { s.power *= .85; people && hit("superflare", .03, .06) } }
    if (may("poles")) people && machines && hit("poles", .005, .03); if (may("lava")) people && hit("lava", .3, .3, .2, .04); if (may("nearStar")) people && hit("nearStar", .3 + .4 * r(), .3, .2, .05)
    if (others && machines) { once("signal", others); if (once("visit", others / 100) && r() < .3 && people) { s.pop = 0; s.ai = "none"; fall(0, [latest.visit]) } }
    // ---- getting up again
    if (s.level == 1 && people && happens(1 / Math.min(3000, rebuild * 1.5))) { s.level = 2; start("farm", [], { big: 1 }) }
    else if (s.level == 2 && happens((s.fuel > .3 ? 1 : .4) / rebuild)) { s.level = 3; born = s.year; s.power = Math.max(s.pop, .3) * 1e9 * 1200; s.ai = "partners"; births = .004; birthsFor = 200; growth = .012; growFor = 200; peace = 0; share = s.fuel > .1 ? .6 : .1; start("rebuilt", [], { big: 2 }) }
    if (s.level < 2) { quiet++; if (quiet > 120 && !seen.wild) start("wild", []) }
    // ---- bodies, and how people and AI get on
    const now = crises(), L = s.level, near = (k, to, years) => s[k] += (to - s[k]) / years
    if (s.pop > 0) {
      let f = L == 3 ? 1 : L == 2 ? .93 : .95; for (const k of now) f *= 1 - (HUNGER[k] || 0) * (golden ? .5 : 1) * (L == 3 ? 1 : .6)
      s.food = f; near("lately", f, 10)
      near("tall", (L == 3 ? 165 + (golden ? 1.5 : 0) + (seen.edited ? 2 : 0) : L == 2 ? 162 : 163) - 24 * (1 - s.lately), 25)
      near("bmi", Math.max(16, (L == 3 ? 24.6 + Math.min(1.5, t * .02) : 21.8) - 21 * (1 - f)), 3)
      let life = L == 3 ? Math.min(88, 73.3 + t * .12) + (golden ? 7 : 0) + (ageless ? 40 : 0) : L == 2 ? 35 : 32; for (const k of now) life -= (LOSS[k] || 0) * (L == 3 ? 1 : .4); near("life", Math.max(16, life), life < s.life ? 2 : 8)
      near("kids", L == 3 ? t < 58 ? 2.2 - t * .006 : 2.1 * Math.exp(28 * births) : 5.2 - 2 * (1 - f), 6)
      const asked = f < .74 && !(until.asked > s.year); if (asked) { until.asked = s.year + 45; if (happens(.55)) start("share", [latest.famine ?? latest.nukeBig].filter(i => i !== undefined), seen.share ? { big: 0 } : {}); if (happens(L == 3 ? .3 : .45)) start("eatDead", why("famine").slice(0, 1).concat(latest.famine ?? [])) }
    }
    if (s.ai != "none" && s.pop > 0) { let trust = { off: 12, rules: 16 }[s.ai] ?? (golden ? 84 : 46) + (rights ? 6 : 0) + (merged ? 25 : 0); for (const [k, x] of [["jobs", 18], ["cyber", 10], ["drones", 15], ["aiWar", 25], ["revolt", 6]]) if (on(k)) trust -= x; near("trust", Math.max(3, Math.min(97, trust)), 6) }
    near("work", { off: 12, rules: 92, alone: 100, none: 3 }[s.ai] ?? (golden ? 88 : on("jobs") ? 80 : Math.min(65, 22 + t * .4)), s.ai == "none" ? 2 : 14)
    most = Math.max(most, now.length); if (now.length > 2) busy++; if (lowest < 3 || s.power > 6e13 || !people) same = false
    if (keep) line.push([s.year, +s.pop.toPrecision(3), s.power, +s.temp.toFixed(2), +s.sea.toFixed(2), 0, 0, s.level, s.ai, s.space, +s.fuel.toFixed(3), 0, s.order, now, Math.round(2250 * s.food), +s.tall.toFixed(1), +(s.bmi * (s.tall / 100) ** 2).toFixed(1), +s.life.toFixed(1), +s.kids.toFixed(1), Math.round(s.trust), Math.round(s.work), golden])
    if (s.pop > 0) { low[0] = Math.min(low[0], s.tall); low[1] = Math.min(low[1], s.life); low[2] = Math.min(low[2], s.food) }
    s.year++
  }
  const end = s.pop == 0 ? s.ai == "alone" ? "machines only" : "empty" : s.ai == "rules" ? "AI rules" : s.level == 1 ? "stone age" : s.level == 2 ? "farming" : s.order != "many" ? s.order : s.ai == "off" ? "AI off" : "partners"
  return { seed, same, low, events, line, seen, end, first1, topPower, hottest, lowest, most, busy, last: s }
}

// ---------- counting many futures
const NAMES = { partners: "Humans and AI, working together", "AI off": "Humans, with AI switched off", faith: "One religion rules", dictator: "One dictator rules", united: "One peaceful world government", "AI rules": "AI rules humans", farming: "Farmers, without machines", "stone age": "Hunters, back in the Stone Age", "machines only": "Only AI, no humans", empty: "Nobody" }
function counter(first) { return { n: 0, first, ends: {}, ever: {}, chains: {}, seeds: {}, chainSeeds: {}, together: Array(9).fill(0), fell: 0, back: 0, type1: 0, pop: [], warm: [], sea: [], tall: [], life: [], kcal: [] } }
function count(c, f) {
  const keep = (o, k, e) => { const l = o[k] ||= []; if (l.length < 12) l.push([f.seed, e.year]) }
  c.n++; c.ends[f.end] = (c.ends[f.end] || 0) + 1; c.together[Math.min(8, f.most)]++; if (f.lowest < 3) { c.fell++; if (f.last.level == 3 && f.last.pop > 0) c.back++ } if (f.first1) c.type1++
  c.pop.push(f.last.pop); c.warm.push(f.hottest); c.sea.push(f.last.sea); c.tall.push(f.low[0]); c.life.push(f.low[1]); c.kcal.push(Math.round(2250 * f.low[2]))
  if (f.same) { c.ever.same = (c.ever.same || 0) + 1; keep(c.seeds, "same", { year: START }) }
  for (const k in f.seen) { c.ever[k] = (c.ever[k] || 0) + 1; if (KINDS[k]) keep(c.seeds, k, f.events.find(e => e.kind == k)) }
  const met = new Set
  for (const e of f.events) for (const i of e.by) { const b = f.events[i]; if (b && b.kind != e.kind) for (const j of b.by) { const a = f.events[j]; if (a && a.kind != b.kind && a.kind != e.kind) { const k = a.kind + ">" + b.kind + ">" + e.kind; if (!met.has(k)) { met.add(k); c.chains[k] = (c.chains[k] || 0) + 1; keep(c.chainSeeds, k, a) } } } }
}
/** The same, small enough to keep: middle values, and the chains worth telling. No two of them end with the same two steps. */
function summary(c) {
  const mid = a => { a.sort((x, y) => x - y); return [.1, .5, .9].map(p => +a[Math.floor(p * a.length)].toFixed(2)) }, worst = /nukeBig|collapse|worldWar|revolt|famine|aiOff|aiRules|dictator|faith|plague|stone|move|united|crash|aiKills|madePlague/, tails = {}, heads = {}, ends = {}, chains = []
  for (const [k, v] of Object.entries(c.chains).sort((a, b) => b[1] - a[1])) { const [a, b, d] = k.split(">"); if (chains.length == 10) break; if (!worst.test(d) || tails[b + d] || (heads[a] || 0) > 1 || (ends[d] || 0) > 1) continue; tails[b + d] = 1; heads[a] = (heads[a] || 0) + 1; ends[d] = (ends[d] || 0) + 1; chains.push([k, v, c.chainSeeds[k]]) }
  return { n: c.n, first: c.first, ends: c.ends, ever: c.ever, chains, seeds: c.seeds, together: c.together, fell: c.fell, back: c.back, type1: c.type1, pop: mid(c.pop), warm: mid(c.warm), sea: mid(c.sea), tall: mid(c.tall), life: mid(c.life), kcal: mid(c.kcal) }
}
if (typeof module != "undefined") module.exports = { future, counter, count, summary, KINDS, LINKS, CHANCE, NAMES, START, SPAN, TYPE1 }
