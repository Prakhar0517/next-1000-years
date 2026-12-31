// node tools/many.js 10000: runs many futures with dice and saves the counts for the page. You don't need this to play.
const fs = require("fs"), path = require("path"), M = require("../web/model.js"), n = +process.argv[2] || 10000, c = M.counter(1)
for (let i = 1; i <= n; i++) M.count(c, M.future(i, false))
const s = M.summary(c); fs.writeFileSync(path.join(__dirname, "../web/results.json"), JSON.stringify(s))
const { seeds, chains, ...rest } = s; console.log(JSON.stringify(rest, null, 1))
