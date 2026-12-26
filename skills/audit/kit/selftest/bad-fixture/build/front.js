document.querySelectorAll(".wp-block-bad-fixture").forEach(e=>{const o=e.dataset.attributes;if(!o)return;const a=JSON.parse(o);e.innerHTML=`<style>#${e.id}{color:${a.color}}</style>`});
