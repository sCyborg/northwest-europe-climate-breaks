const fs=require('fs'),els={},document={getElementById:id=>els[id]??={selectedIndex:0,value:({match:'both',metric:'4',season:'Annual'})[id]||'',style:{},setAttribute(){},insertAdjacentHTML(){}}}
eval(fs.readFileSync('atlas.html','utf8').split('<script>')[1].split('</script>')[0])
console.log(els.totals.textContent)
for(let i=0;i<5;i++){
els.season.selectedIndex=i;els.season.value=['Annual','Winter','Spring','Summer','Autumn'][i];els.season.onchange();console.log(els.totals.textContent)
}
els.filter.selectedIndex=1;els.filter.onchange();console.log(els.totals.textContent)
