// Run from any working directory with Node.js. No external packages or network.
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";

const source = readFileSync(new URL("./science-v2-1-1/score.html", import.meta.url), "utf8");
const script = source.split("<script>")[1].split("</script>")[0];
const preamble = script.split("const el=id")[0];
const { rules, calc } = runInNewContext(preamble + "\n;({ rules, calc })", {}, { timeout: 1000 });

function check(condition, message) {
  if (!condition) throw new Error(message);
}

// Independent reference arithmetic uses half-point weights and quarter-point credits.
const schema = {
  abstract: [2,2,3,2,1],
  figures: [2,2,2,2,1,1],
  intro: [2,2,1,1,1,1.5,1.5],
  equations: [2,3,2,2,1],
  experiments: [2,2,2,2,1,1],
  conclusion: [2,2,2,2,2]
};
const levels = [0, 0.5, 1, "na", null];
let count = 0;
check(Object.keys(rules).length === Object.keys(schema).length, "Section count");
for (const [key, weights] of Object.entries(schema)) {
  const actual = rules[key].slice(1).map(entry => entry[1]);
  check(JSON.stringify(actual) === JSON.stringify(weights), key + " weights");
  for (let id = 0; id < 5 ** weights.length; id++) {
    const choices = weights.map((_, i) => levels[Math.floor(id / 5 ** i) % 5]);
    let units = 0, credits = 0;
    choices.forEach((v, i) => {
      if (v !== "na") units += 2 * weights[i];
      if (typeof v === "number") credits += 4 * weights[i] * v;
    });
    const missing = choices.filter(v => v === null).length;
    const raw = missing || !units ? null : Math.floor((1000 * credits + units) / (2 * units)) / 100;
    for (const critical of [false, true]) {
      const final = raw === null ? null : critical ? Math.min(5, raw) : raw;
      const grade = missing ? "待评" : !units ? "无适用项" : critical ? "先修正实质错误"
        : final >= 9 ? "优秀" : final >= 8 ? "较好" : final >= 6 ? "及格" : "需重写或补证";
      const r = calc(actual, choices, critical);
      check(r.full === units/2 && r.got === credits/4 && r.raw === raw && r.final === final
        && r.grade === grade && (r.pending || 0) === missing, key + " " + id + " " + critical);
      count++;
    }
  }
}
check(count === 237500, "Coverage");

// Five synthetic engineering checks. These are worked examples, not manuscript grades.
function near(actual, expected, name) {
  check(Math.abs(actual - expected) < 1e-9, name);
}
const histories = [[2, -1], [10, 5]], pred = [[1, -1], [8, 5]];
const perRecord = histories.map((r, i) => r.reduce((a,v,j) => a + Math.abs(v - pred[i][j]), 0)
  / (r.length * Math.max(...r.map(Math.abs))));
near(100 * (perRecord[0] + perRecord[1])/2, 17.5, "Peak-normalized mean absolute error in percent");
const [e0,e45,e90] = [100, 70, 0];
const radius = 0.5 * Math.hypot(e0-e90, 2*e45-e0-e90);
near((e0 + e90)/2 + radius, 103.85164807134504, "Principal strain");
near(2*radius, 107.70329614269008, "In-plane maximum engineering shear strain");
const wn = 2*Math.PI, zeta = 0.05;
const psa = w => wn**2/Math.hypot(wn**2-w**2, 2*zeta*w*wn);
near(psa(0), 1, "Static limit");
near(psa(wn), 10, "Steady harmonic pseudoacceleration ratio at resonance");
const rms = (x, peak) => Math.sqrt(x.reduce((s,v)=>s+v*v,0)/x.length)/peak;
near((rms([0.2,-0.2],2)+rms([1.5,-1.5],5))/2, 0.2, "Average two normalized RMSE values");
const force = [40,-30], displacement = [10,-8], loopArea = 80;
const triangleSum = force.reduce((s,v,i)=>s+Math.abs(v*displacement[i])/2,0);
near((force[0]-force[1])/(displacement[0]-displacement[1]), 70/18, "Secant stiffness");
near(loopArea/(2*Math.PI*triangleSum), 0.039788735772973836, "Equivalent damping ratio");

console.log("Passed", count, "scoring cases and 5 engineering examples.");
