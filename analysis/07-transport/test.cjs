const fs=require('fs'),els={},document={getElementById:id=>els[id]??={selectedIndex:0,value:({year:'1988',metric:'0',season:'Annual',arrival:'0'})[id]||'',style:{},setAttribute(){},insertAdjacentHTML(){},getContext(){return {clearRect(){},fillRect(){},fillText(){}}}}}
eval(fs.readFileSync('transport.html','utf8').split('<script>')[1].split('</script>')[0])
for(let i=0;i<5;i++){
els.season.selectedIndex=i;els.season.value=['Annual','Winter','Spring','Summer','Autumn'][i];els.season.onchange();console.log(els.totals.textContent)
}
els.station.value="310";els.station.onchange()
console.log(els.panel.innerHTML.slice(0,120),els.route.innerHTML.length)
