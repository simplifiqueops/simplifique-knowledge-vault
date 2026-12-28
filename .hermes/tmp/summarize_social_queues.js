const fs = require('node:fs');
const paths = [
  '/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json',
  '/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-09-Fila.json'
];
const activeStatuses = new Set(['queued','copy_in_production','copy_review','changes_requested','approved_for_production','in_production','blocked']);
const result = paths.map(path => {
  const data = JSON.parse(fs.readFileSync(path, 'utf8'));
  const counts = {};
  const eligible = [];
  for (const item of data.items || []) {
    const status = item.status || item.request_status || 'missing';
    counts[status] = (counts[status] || 0) + 1;
    if (activeStatuses.has(status)) eligible.push({content_key:item.content_key,status,order:item.order,planned_for:item.planned_for,request_key:item.daily_request?.request_key});
  }
  return {path, total:(data.items||[]).length, counts, eligible};
});
console.log(JSON.stringify(result, null, 2));
