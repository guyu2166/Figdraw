// Synthetic boundary cases for the offline calculator. No manuscript data.
import {readFileSync} from "node:fs";
import {Script,runInNewContext} from "node:vm";
import assert from "node:assert/strict";
const page=readFileSync(new URL("./science-v2-6-8/acceptance.html",import.meta.url),"utf8");
const scripts=[...page.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)];
assert.equal(scripts.length,2);
new Script(scripts[1][1]); // Syntax only. UI rendering is outside this test.
const {sections,score,verdict,pair}=runInNewContext(scripts[0][1]+"\n;({sections,score,verdict,pair})",{},{timeout:1000});
const keys="AIEMRCVDT".split("");
assert.deepEqual(Object.keys(sections),keys);
const complete=key=>({key,mode:"完整",points:[2,2,2,2,2],sub:[2,2,1,1,1,1.5,1.5],evidence:"x",reason:"x"});
let count=0;
for(const key of keys){
 assert.equal(sections[key].length,6);
 const r=complete(key);
 for(let i=0;i<5**5;i++){
  const units=Array.from({length:5},(_,j)=>Math.floor(i/5**j)%5);
  const raw=units.reduce((a,b)=>a+b,0)/2;
  for(const hard of [false,true]){
   const s=score({...r,points:units.map(n=>n/2),hard});
   assert.equal(s.raw,raw);
   assert.equal(s.final,hard?Math.min(5,raw):raw);
   assert.equal(s.pass,!hard&&raw>=8);
   count++;
  }
 }
 for(const x of [null,"",undefined,NaN,Infinity,-1,0.25,2.5]){
  assert.equal(score({...r,points:[x,2,2,2,2]}).raw,null);
 }
 for(const mode of ["缺测","未评","不适用","仅片段","来源不明","缺证","完整"]){
  const result=score({...r,mode,evidence:" "});
  assert.ok(!result.pass&&!result.skip);
 }
}
const intro=complete("I");
for(const [sub,expected] of [
 [[2,2,0,1,1,1,1],true],[[2,1.5,0,1,1,1.5,1.5],false],
 [[2,2,1,1,1,1,0.5],false],[[2,2,1.5,1,1,1,1],false],[[],false]
])assert.equal(score({...intro,sub}).pass,expected);
assert.ok(!score({...intro,mode:"仅题录"}).pass);
assert.match(score({...intro,hard:true,reason:""}).state,/暂评/);
const rows=keys.map(complete);
const overall=(mods={},full=true)=>verdict(rows.map(r=>({...r,...mods[r.key]})),full);
assert.match(overall(),/^适用项通过/);
assert.match(overall({},false),/^暂评/);
assert.match(overall({E:{mode:"仅模型"},T:{mode:"不适用"}}),/^暂评/);
assert.match(overall({E:{mode:"仅模型"}}),/^适用项通过/);
assert.match(overall({V:{mode:"缺测"}}),/^暂评/);
assert.match(overall({D:{mode:"不适用",evidence:""}}),/^暂评/);
assert.match(overall({D:{mode:"不适用",hard:true}}),/^未通过/);
assert.match(overall({I:{sub:[2,1,0,1,1,1.5,1.5]}}),/^未通过/);
assert.match(verdict([...rows,{...complete("V"),points:[2,2,2,1,0.5]}],true),/^未通过/);
assert.match(verdict(rows.map(r=>({...r,mode:"不适用"})),true),/^暂评/);
const calc=mods=>pair({left:"A",right:"B",lv:"2",rv:"3",base:"left",comparable:true,...mods});
assert.equal(calc().rate,50);
assert.equal(calc({base:"right"}).delta,-1);
assert.ok(Math.abs(calc({base:"right"}).rate+100/3)<1e-12);
assert.equal(calc({base:"right",claim:"减少",percent:"33.33"}).warn,false);
assert.equal(calc({rv:"2",claim:"持平"}).warn,false);
assert.equal(calc({rv:"0"}).rate,-100);
assert.equal(calc({rv:"1e-999"}).rate,undefined);
for(const mods of [{left:""},{right:" a "},{right:"未知"},{base:""},{lv:"0"},{rv:""},{lv:"-1"},{lv:"Infinity"},{rv:"-2"},{comparable:false}]){
 assert.equal(calc(mods).rate,undefined);
}
for(const mods of [{claim:"减少"},{claim:"持平"},{percent:"49.99"},{percent:"-50"}])assert.ok(calc(mods).warn);
console.log("Passed",count,"score combinations plus evidence, scope, introduction, group and column-order checks.");
