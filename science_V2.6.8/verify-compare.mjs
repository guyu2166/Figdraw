import fs from 'node:fs'
import assert from 'node:assert/strict'
import vm from 'node:vm'
let p = new URL('./science-v2-6-8/compare.html',import.meta.url)
const script=fs.readFileSync(p,'utf8').split('<script>')[1].split('</script>')[0]
new vm.Script(script)
let box={}
vm.runInNewContext(script.split('const sections=')[0],box)
const grade=box.calc
const full=[2,2,2,1,1],lim=[2,1,2,1,1],low=[1.5,2,2,1,1]
assert.equal(grade(full,full,false).score,10)
assert.equal(grade(full,full,true).score,5)
assert.equal(grade(full,full,true).pass,false)
assert.equal(grade(lim,lim,false).pass,true)
assert.equal(grade(low,low,false).pass,false)
assert.equal(grade(low,full,false).pass,true)
assert.equal(grade([2,2,2,.5,1],[2,2,2,.5,1],false).pass,false)
assert.equal(grade([2,2,2,0,0],full,false).review,true)
assert.equal(grade([2,1,2,1,0],[2,1,2,1,0],false).pass,true)
assert.equal(grade([2,1,1,1,1],[2,1,1,1,1],false).pass,false)
console.log('All ten comparison checks passed.')
