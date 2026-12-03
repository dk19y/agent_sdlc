const score = document.getElementById('score');
const progress = document.getElementById('progress');
const resume = document.getElementById('resume');
let nextRule;

apogeeView.onFacts(({ measures, facts }) => {
  const total = measures.find(m => m.field === 'rule')?.value ?? 0;
  const blessed = measures.find(m => m.field === 'done')?.value ?? 0;
  const left = total - blessed;
  score.textContent = left + (left === 1 ? ' rule left to bless' : ' rules left to bless');
  progress.max = Math.max(1, total);
  progress.value = blessed;
  document.getElementById('detail').textContent = blessed + ' of ' + total + ' blessed';
  nextRule = facts.find(f => f.fields.some(field => field.name === 'done' && field.value.value === false));
  resume.hidden = !nextRule;
});
resume.onclick = () => { if (nextRule) apogeeView.open(nextRule.id); };
apogeeView.onTheme(colors => {
  for (const [name, value] of Object.entries(colors)) document.documentElement.style.setProperty('--' + name, value);
});
