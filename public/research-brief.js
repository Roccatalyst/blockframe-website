'use strict';
const el=id=>document.getElementById(id);
function build(){
 const niche=el('niche').value.trim()||'Roblox animated stories';
 const audience=el('audience').value.trim()||'Short-form stories';
 el('prompt').value=[
 'Act as a careful YouTube research and original story development assistant.',
 'Niche: '+niche+'\nAudience and format: '+audience+'\nResearch window: '+el('window').value+'\nTarget length: '+(el('duration').value.trim()||'60–70 seconds'),
 'Search YouTube and the web for recent relevant videos. Find channels with several unusually successful uploads. Link each video and channel, and record the publish date, observed views and date checked. Compare each candidate with a sample of comparable recent uploads on the same channel, accounting for video age where possible. Show the sample and calculation (candidate views divided by median comparable views). Flag small samples, missing data and uncertainty. Do not invent metrics or claim causation.',
 'Select up to five strong examples supported by the evidence. For each, explain the opening hook, story rule, stakes, questions and answers, escalation, payoff, scene sequence, camera framing, visual changes, lighting, movement, captions, voice delivery, music and sound effects. Give approximate timestamps only when verified. Clearly say whether you watched, heard, read captions or only saw metadata. If you cannot inspect visuals or audio, ask for clips or notes and mark those details unknown.',
 'Summarize script structure and dialogue techniques in your own words. Avoid reproducing full scripts, distinctive dialogue, music or footage. Separate observations from hypotheses about performance. Identify patterns worth testing and link the evidence.',
 'Develop three original concepts inspired by general techniques. Give each a clear visual hook, rule, stakes, escalating questions and satisfying payoff. Rank them as hypotheses, explain tradeoffs and recommend one.',
 'For the recommended concept, write an original editable script and timed storyboard. For each shot include time range, action, camera, environment and lighting, dialogue, captions, sound cues and transition. Keep scenes coherent and feasible. Include asset needs, a continuity check and a brief review of whether the ending delivers the opening promise.',
 'Return the research table, analysis, original concepts and storyboard in a format I can edit. Ask me for missing source material if needed.'
 ].join('\n\n');
 el('copy-status').textContent='Prompt ready to edit.';
}
el('build').addEventListener('click',build);
el('copy').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(el('prompt').value);el('copy-status').textContent='Copied.'}catch{el('prompt').focus();el('prompt').select();el('copy-status').textContent='Text selected. Copy it manually.'}});
el('download').addEventListener('click',()=>{let value=el('analysis').value.trim();if(!value){el('download-status').textContent='Paste your analysis first.';return}let url=URL.createObjectURL(new Blob([value+'\n'],{type:'text/markdown'}));let a=document.createElement('a');a.href=url;a.download='blockframe-research-brief.md';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);el('download-status').textContent='Download prepared.'});
build();
