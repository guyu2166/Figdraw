// Synthetic checks for the local first-draft review form.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import vm from 'node:vm'
const doc=readFileSync(new URL('./science-v2-6-8/first-draft.html',import.meta.url),'utf8')
const js=doc.split('<script id="logic">')[1].split('</script>')[0]
const ctx={}
vm.runInNewContext(js,ctx)
const {decide,pairs}=ctx
const pts=v=>Array.from({length:5},(_,i)=>Math.min(2,Math.max(0,v-2*i)))
const risk=['ok','omit','error','pending']
let count=0
for(let a=0;a<=10;a++) for(let b=0;b<=10;b++)
 for(const base of risk) for(const event of risk) for(const scope of [...risk,'na']) for(const resolved of [true,false]){
  let issues=[base,event,scope]
  let raw=(a+b)/2
  let max=issues.indexOf('error')>=0?5:issues.indexOf('omit')>=0?7.5:10
  let revisit=Math.max(a,b)-Math.min(a,b)>=2||(Math.min(a,b)<8&&Math.max(a,b)>=8)
  let out=decide(pts(a),pts(b),issues,resolved)
  assert.equal(out.raw,raw)
  assert.equal(out.dispute,revisit)
  const expected=issues.includes('pending')||(!resolved&&revisit)?null:Math.min(raw,max)
  assert.equal(out.final,expected)
  assert.equal(out.status,expected===null?'待复核':expected<8?'未达标':'本段达标')
  count++
 }
for(const bad of [null,[],[0,1,2],[-1,1,1,1,1],[true,2,1,1,0],[0,1,1,1,3],[1,1,1,1,1.5]])assert.equal(decide(pts(10),bad,['ok','ok','ok'],true),null)
for(const bad of [[],['ok','ok'],['na','ok','ok'],['ok','fail','ok']])assert.equal(decide(pts(10),pts(10),bad,true),null)
for(const bad of [[],[1],[0,0,0,1],[-1,0],[3,'4'],[1,Infinity],[null,1],[3,NaN],[Number.MIN_VALUE,1000]])assert.equal(pairs(bad,false),null)
assert.equal(pairs([50,101],true),null)
assert.equal(pairs([0,15],true)[0].rate,null)
assert.equal(pairs([80,72],true)[0].diff,-8)
assert.equal(pairs([80,72],true)[0].rate,-10)
const ratios=pairs([200,160,120],false)
assert.equal(ratios[0].rate,-20)
assert.equal(ratios[1].rate,-25)
assert.equal(ratios[2].rate,-40)
assert.equal(pairs([1,1],false).length,1)
console.log(count,'adjudication combinations and baseline checks passed')

