const fs=require('fs'),els={},document={getElementById:id=>els[id]??={selectedIndex:0,value:id==='year'?'2014':'0',innerHTML:''}}
eval(fs.readFileSync('Origins.html','utf8').split('<script>')[1].split('</script>')[0])
console.log(els.cards.innerHTML.slice(0,480))
els.loc.selectedIndex=163;els.metric.selectedIndex=7;els.lag.selectedIndex=3;els.period.selectedIndex=4;els.height.selectedIndex=1;els.loc.onchange();console.log(els.detected.textContent)
