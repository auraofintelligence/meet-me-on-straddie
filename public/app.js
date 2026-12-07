(()=>{'use strict';const q=(s,r=document)=>r.querySelector(s);const qa=(s,r=document)=>[...r.querySelectorAll(s)];const toggle=q('.menu-toggle'),nav=q('.navlinks');if(toggle&&nav){const closeMenu=()=>{toggle.setAttribute('aria-expanded','false');nav.classList.remove('open')};toggle.addEventListener('click',()=>{const open=toggle.getAttribute('aria-expanded')!=='true';toggle.setAttribute('aria-expanded',String(open));nav.classList.toggle('open',open)});document.addEventListener('click',e=>{if(!nav.contains(e.target)&&!toggle.contains(e.target))closeMenu()});nav.addEventListener('click',e=>{if(e.target.closest('a'))closeMenu()});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&toggle.getAttribute('aria-expanded')==='true'){closeMenu();toggle.focus()}})}const search=q('[data-search]'),category=q('[data-category]'),items=qa('[data-filter-item]');function filter(){const term=(search?.value||'').trim().toLowerCase(),cat=category?.value||'all';let count=0;items.forEach(el=>{const show=(!term||el.dataset.search.toLowerCase().includes(term))&&(cat==='all'||el.dataset.category===cat);el.hidden=!show;if(show)count++});const output=q('[data-result-count]');if(output)output.textContent=count+' '+(count===1?'result':'results');const empty=q('[data-empty]');if(empty)empty.hidden=count>0}if(search)search.addEventListener('input',filter);if(category){const selected=new URLSearchParams(location.search).get('category');if(selected&&[...category.options].some(o=>o.value===selected))category.value=selected;category.addEventListener('change',filter)}if(items.length)filter();let plan=[];try{plan=JSON.parse(sessionStorage.getItem('straddie-plan')||'[]')}catch{}if(!Array.isArray(plan))plan=[];plan=plan.filter(x=>typeof x==='string'&&x.length<=160).slice(0,40).map(x=>({'One good question':'Got questions? Shoot them through.','A day beyond the faculty walls':'A day beyond the usual','The research-question clinic':'Ideas worth following'}[x]||x));function notify(message){let t=q('.toast');if(!t){t=document.createElement('div');t.className='toast';t.setAttribute('role','status');document.body.append(t)}t.textContent=message;clearTimeout(notify.timer);notify.timer=setTimeout(()=>t.remove(),3500)}function renderPlan(){qa('[data-plan-count]').forEach(el=>el.textContent=plan.length?String(plan.length):'');qa('[data-add-plan]').forEach(b=>{const added=plan.includes(b.dataset.addPlan);b.textContent=added?'Picked ✓':'Pick this';b.setAttribute('aria-pressed',String(added))});const list=q('[data-plan-list]');if(list){list.replaceChildren();plan.forEach(title=>{const li=document.createElement('li'),span=document.createElement('span'),button=document.createElement('button');span.textContent=title;button.type='button';button.className='remove';button.textContent='Remove';button.setAttribute('aria-label','Remove '+title);button.addEventListener('click',()=>{plan=plan.filter(x=>x!==title);savePlan()});li.append(span,button);list.append(li)});const empty=q('[data-plan-empty]');if(empty)empty.hidden=plan.length>0}const selected=q('[data-selected-ideas]');if(selected)selected.hidden=plan.length===0;const summary=q('[data-plan-summary]');if(summary)summary.value=plan.join(', ')}function savePlan(){try{sessionStorage.setItem('straddie-plan',JSON.stringify(plan))}catch{}renderPlan()}qa('[data-add-plan]').forEach(b=>b.addEventListener('click',()=>{const title=b.dataset.addPlan;if(!plan.includes(title)){plan.push(title);savePlan();notify('Picked. Add more ideas or request a date when you’re ready.')}else{location.href='enquire.html'}}));renderPlan();qa('[data-clear-plan]').forEach(button => button.addEventListener('click', () => {
  plan = [];
  try { sessionStorage.removeItem('straddie-plan'); } catch {}
  renderPlan();
  const status = q('[data-clear-status]');
  if (status) status.textContent = 'Your saved ideas have been cleared from this browser.';
  else notify('Your list is clear.');
}));
const booking = q('[data-booking-form]');
if (booking) {
  const params = new URLSearchParams(location.search);
  const experience = params.get('experience');
  if (experience && experience.length <= 160 && ['meeting', 'local'].includes(params.get('flow'))) {
    plan = [experience]; savePlan();
  } else if (experience && experience.length <= 160 && !plan.includes(experience) && plan.length < 40) {
    plan.push(experience); savePlan();
  }
  const intent = params.get('intent');
  if (['question', 'local'].includes(intent)) q('[name=intent][value="' + intent + '"]', booking).checked = true;
  const localFields = q('[data-local-fields]', booking);
  const pageTitle = q('.page-head h1'), pageIntro = q('.page-head .lede');
  const originalTitle = pageTitle.textContent, originalIntro = pageIntro.textContent;
  const messageHint = q('#booking-message-hint'), originalHint = messageHint.textContent;
  const messageLabel = q('label[for=booking-message]'), originalLabel = messageLabel.textContent;
  const eyebrow = q('.page-head .eyebrow'), originalEyebrow = eyebrow.textContent;
  const nextNote = q('[data-request-next]'), originalNote = nextNote.textContent;
  function refreshIntent() {
    const isLocal = q('[name=intent]:checked', booking).value === 'local';
    localFields.hidden = !isLocal; localFields.disabled = !isLocal;
    pageTitle.textContent = isLocal ? 'Let’s catch up.' : originalTitle;
    pageIntro.textContent = isLocal ? 'Coffee, a beer, a bite or a chat about the book. Questions and different views are welcome. Tell me what you fancy.' : originalIntro;
    messageHint.textContent = isLocal ? 'A coffee, a beer, a bite, a yarn about the book... Tell me what you fancy.' : originalHint;
    messageLabel.textContent = isLocal ? 'What have you got in mind?' : originalLabel;
    eyebrow.textContent = isLocal ? 'Local catch-ups' : originalEyebrow;
    nextNote.textContent = isLocal ? 'Your message goes straight to me. I’ll get back to you to arrange a catch-up.' : originalNote;
    q('#booking-date').closest('.field').hidden = isLocal;
    q('#booking-group').closest('.field').hidden = isLocal;
    const send = q('[data-send-request]');
    if (!send.disabled) send.textContent = isLocal ? 'Send message →' : 'Send request →';
  }
  qa('[name=intent]', booking).forEach(input => input.addEventListener('change', refreshIntent));
  refreshIntent();
  let reference, sending = false;
  window.addEventListener('pageshow', () => { sending = false; const send = q('[data-send-request]'); if (send) { send.disabled = false; send.textContent = q('[name=intent]:checked', booking).value === 'local' ? 'Send message →' : 'Send request →'; } });
  booking.addEventListener('submit', event => {
    event.preventDefault();
    if (sending || !booking.reportValidity()) return;
    const data = new FormData(booking), error = q('[data-booking-error]');
    if (data.get('website')) return;
    if (!reference) {
      const parts = Object.fromEntries(new Intl.DateTimeFormat('en', {
        timeZone: 'Australia/Brisbane', year: 'numeric', month: '2-digit', day: '2-digit'
      }).formatToParts(new Date()).map(part => [part.type, part.value]));
      const suffix = [...crypto.getRandomValues(new Uint8Array(3))]
        .map(value => value.toString(16).padStart(2, '0')).join('').toUpperCase();
      reference = 'MM-' + parts.year + parts.month + parts.day + '-' + suffix;
    }
    const message = [
      'Meet Me on Straddie / ' + ({question: 'Questions and ideas', local: 'Local catch-up / getting involved', booking: 'Booking request'}[data.get('intent')] || 'Booking request'),
      'Reference: ' + reference,
      ...(data.get('intent') === 'local' ? ['Time on island / availability: ' + (data.get('local_timing') || 'To discuss')] : []),
      'Preferred date: ' + (data.get('dates') || 'Flexible / to discuss'),
      'Adults: ' + (data.get('intent') === 'local' ? 'To discuss' : (data.get('group') || 'To discuss')),
      'Picked ideas: ' + (plan.join('; ') || 'Help me choose'),
      'Stay plans: ' + (data.get('venue') || 'Not specified'),
      'Comfort / access preferences: ' + (data.get('access') || 'Not specified'),
      'Adults 18+: confirmed', '', String(data.get('message') || '')
    ].join('\n');
    if (message.length > 4000) {
      error.textContent = 'Please shorten your message or picked list a little before sending.';
      error.hidden = false; return;
    }
    error.hidden = true;
    const submission = document.createElement('form');
    submission.method = 'post'; submission.action = booking.action;
    const fields = {
      form_type: 'enquiry', name: data.get('name'), reply_to: data.get('reply_to'),
      topic: 'Meet Me on Straddie', message, website: ''
    };
    Object.entries(fields).forEach(([name, value]) => {
      const input = document.createElement('input');
      input.type = 'hidden'; input.name = name; input.value = String(value || '');
      submission.append(input);
    });
    submission.hidden = true; document.body.append(submission);
    sending = true;
    const send = q('[data-send-request]');
    send.disabled = true; send.textContent = 'Sending…';
    submission.submit();
  });
}
qa('[data-print]').forEach(b=>b.addEventListener('click',()=>window.print()));const topButton=q('.back-to-top');if(topButton){const showTop=()=>{topButton.hidden=window.scrollY<480};window.addEventListener('scroll',showTop,{passive:true});showTop();topButton.addEventListener('click',()=>window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'}))}})();
