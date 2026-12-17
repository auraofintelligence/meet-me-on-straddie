(()=>{'use strict';const q=(s,r=document)=>r.querySelector(s);const qa=(s,r=document)=>[...r.querySelectorAll(s)];const toggle=q('.menu-toggle'),nav=q('.navlinks');if(toggle&&nav){const closeMenu=()=>{toggle.setAttribute('aria-expanded','false');nav.classList.remove('open')};toggle.addEventListener('click',()=>{const open=toggle.getAttribute('aria-expanded')!=='true';toggle.setAttribute('aria-expanded',String(open));nav.classList.toggle('open',open)});document.addEventListener('click',e=>{if(!nav.contains(e.target)&&!toggle.contains(e.target))closeMenu()});nav.addEventListener('click',e=>{if(e.target.closest('a'))closeMenu()});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&toggle.getAttribute('aria-expanded')==='true'){closeMenu();toggle.focus()}})}const search=q('[data-search]'),category=q('[data-category]'),items=qa('[data-filter-item]');function filter(){const term=(search?.value||'').trim().toLowerCase(),cat=category?.value||'all';let count=0;items.forEach(el=>{const show=(!term||el.dataset.search.toLowerCase().includes(term))&&(cat==='all'||el.dataset.category===cat);el.hidden=!show;if(show)count++});const output=q('[data-result-count]');if(output)output.textContent=count+' '+(count===1?'result':'results');const empty=q('[data-empty]');if(empty)empty.hidden=count>0}if(search)search.addEventListener('input',filter);if(category){const selected=new URLSearchParams(location.search).get('category');if(selected&&[...category.options].some(o=>o.value===selected))category.value=selected;category.addEventListener('change',filter)}if(items.length)filter();let plan=[];try{plan=JSON.parse(sessionStorage.getItem('straddie-plan')||'[]')}catch{}if(!Array.isArray(plan))plan=[];plan=plan.filter(x=>typeof x==='string'&&x.length<=160).slice(0,40).map(x=>({'One good question':'Got questions? Shoot them through.','A day beyond the faculty walls':'A day beyond the usual','The research-question clinic':'Ideas worth following'}[x]||x));function notify(message){let t=q('.toast');if(!t){t=document.createElement('div');t.className='toast';t.setAttribute('role','status');document.body.append(t)}t.textContent=message;clearTimeout(notify.timer);notify.timer=setTimeout(()=>t.remove(),3500)}function renderPlan(){qa('[data-plan-count]').forEach(el=>el.textContent=plan.length?String(plan.length):'');qa('[data-add-plan]').forEach(b=>{const added=plan.includes(b.dataset.addPlan);b.textContent=added?'Picked ✓':'Pick this';b.setAttribute('aria-pressed',String(added))});const list=q('[data-plan-list]');if(list){list.replaceChildren();plan.forEach(title=>{const li=document.createElement('li'),span=document.createElement('span'),button=document.createElement('button');span.textContent=title;button.type='button';button.className='remove';button.textContent='Remove';button.setAttribute('aria-label','Remove '+title);button.addEventListener('click',()=>{plan=plan.filter(x=>x!==title);savePlan()});li.append(span,button);list.append(li)});const empty=q('[data-plan-empty]');if(empty)empty.hidden=plan.length>0}const selected=q('[data-selected-ideas]');if(selected){const intent=q('[name=intent]:checked');selected.hidden=plan.length===0||(intent&&intent.value!=='booking');const clear=q('[data-clear-plan]',selected);if(clear)clear.hidden=plan.length<2;}const summary=q('[data-plan-summary]');if(summary)summary.value=plan.join(', ')}function savePlan(){try{sessionStorage.setItem('straddie-plan',JSON.stringify(plan))}catch{}renderPlan()}qa('[data-add-plan]').forEach(b=>b.addEventListener('click',()=>{const title=b.dataset.addPlan;if(!plan.includes(title)){plan.push(title);savePlan();notify('Picked. Add more ideas or request a date when you’re ready.')}else{location.href='enquire.html'}}));renderPlan();qa('[data-clear-plan]').forEach(button => button.addEventListener('click', () => {
  plan = [];
  try { sessionStorage.removeItem('straddie-plan'); } catch {}
  renderPlan();
  const status = q('[data-clear-status]');
  if (status) status.textContent = 'Your saved ideas have been cleared from this browser.';
  else notify('Your list is clear.');
}));
const booking = q('[data-booking-form]');
if (booking) {
  const params = new URLSearchParams(location.search), experience = params.get('experience');
  if (experience && experience.length <= 160 && ['meeting', 'local'].includes(params.get('flow'))) {
    plan = [experience]; savePlan();
  } else if (experience && experience.length <= 160 && !plan.includes(experience) && plan.length < 40) {
    plan.push(experience); savePlan();
  }
  if (['question', 'local'].includes(params.get('intent'))) {
    q('[name=intent][value="' + params.get('intent') + '"]', booking).checked = true;
  }
  const profiles = {
    booking: {
      title: 'Let’s sort out a time.', eyebrow: 'Paid sessions on Straddie',
      intro: 'Tell me what you’d like to explore, who’s coming and when. I’ll reply with availability and a price.',
      label: 'What would you like to work on?',
      hint: 'For example, building a website with AI, writing a song or exploring one of my projects.',
      timing: 'A date, a few possible days or “flexible”.',
      send: 'Send session request →',
      next: 'I’ll reply by email. A booking is confirmed once we’ve agreed the details and any payment.'
    },
    local: {
      title: 'Fancy a catch-up?', eyebrow: 'Around the island',
      intro: 'Let me know what you have in mind and when you’re free. We can sort out a place together.',
      label: 'What have you got in mind?',
      hint: 'Coffee, a beer, a bite to eat, a chat about the book... Whatever you fancy.',
      timing: 'For example, Tuesday mornings or next weekend.',
      send: 'Send message →', next: 'This comes straight to me. I’ll reply by email so we can arrange it.'
    },
    question: {
      title: 'Got questions? Shoot them through.', eyebrow: 'Get in touch',
      intro: 'Ask about the book, a project or something you’d like to discuss. Different views are welcome.',
      label: 'Your question or message',
      hint: 'Tell me what you’ve been reading, thinking about or wanting to ask.',
      send: 'Send message →', next: 'This comes straight to me. I’ll reply by email.'
    }
  };
  let reference, sending = false;
  function refreshIntent() {
    const intent = q('[name=intent]:checked', booking).value, profile = profiles[intent];
    q('.page-head h1').textContent = profile.title;
    q('.page-head .eyebrow').textContent = profile.eyebrow;
    q('.page-head .lede').textContent = profile.intro;
    q('label[for=booking-message]', booking).textContent = profile.label;
    q('#booking-message-hint', booking).textContent = profile.hint;
    q('#booking-when-hint', booking).textContent = profile.timing || '';
    q('[data-request-next]', booking).textContent = profile.next;
    q('[data-timing-field]', booking).hidden = intent === 'question';
    q('#booking-when', booking).disabled = intent === 'question';
    q('[data-group-field]', booking).hidden = intent !== 'booking';
    q('#booking-group', booking).disabled = intent !== 'booking';
    q('[data-meeting-details]', booking).hidden = intent === 'question';
    q('#booking-access', booking).disabled = intent === 'question';
    q('[data-attendance-check]', booking).hidden = intent === 'question';
    q('[name=adults_only]', booking).disabled = intent === 'question';
    if (!sending) q('[data-send-request]', booking).textContent = profile.send;
    renderPlan();
  }
  qa('[name=intent]', booking).forEach(input => input.addEventListener('change', refreshIntent));
  refreshIntent();
  window.addEventListener('pageshow', () => {
    sending = false; q('[data-send-request]', booking).disabled = false; refreshIntent();
  });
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
    const intent = data.get('intent');
    const lines = [
      'Meet Me on Straddie / ' + {booking: 'Session request', local: 'Local catch-up', question: 'Question or idea'}[intent],
      'Reference: ' + reference
    ];
    if (intent !== 'question') {
      lines.push('Timing: ' + (data.get('dates') || 'Flexible / to discuss'));
      if (intent === 'booking') {
        lines.push('People: ' + (data.get('group') || 'To discuss'));
        lines.push('Selected session: ' + (plan.join('; ') || 'To discuss'));
      }
      lines.push('Meeting place / access: ' + (data.get('access') || 'To discuss'));
      lines.push('Adults 18+: confirmed');
    }
    const message = [...lines, '', String(data.get('message') || '')].join('\n');
    if (message.length > 4000) {
      error.textContent = 'Your message is a bit too long. Please shorten it before sending.';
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
    const send = q('[data-send-request]', booking);
    send.disabled = true; send.textContent = 'Sending…';
    submission.submit();
  });
}
qa('[data-print]').forEach(b=>b.addEventListener('click',()=>window.print()));const topButton=q('.back-to-top');if(topButton){const showTop=()=>{topButton.hidden=window.scrollY<480};window.addEventListener('scroll',showTop,{passive:true});showTop();topButton.addEventListener('click',()=>window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'}))}})();
