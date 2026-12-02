import {describe,expect,it} from 'vitest';
import {render} from 'svelte/server';
import {createRequire} from 'node:module';
import LessonFacts from './LessonFacts.svelte';
import RecordedObservations from './RecordedObservations.svelte';
import ExecutionViewer from './ExecutionViewer.svelte';
import {resolveReviewScope} from './reviewScope';

// Keep the component compiler in server mode; use jsdom only to inspect the rendered HTML.
const {JSDOM}=createRequire(import.meta.url)('jsdom') as {JSDOM:new(html:string)=>{window:{document:Document}}};

const purposes=['baseline','fixed-candidate','switchyard','capable-access','available-fixed','available-switchyard'];
const visiblePurposes=['baseline','fixed-candidate','capable-access','switchyard'];
function evaluation(baseline=false){
  return {available:true,passed:baseline?10:11,failed:baseline?1:0,total:11,unscored:13,
    scope:'Saved original final model prose for public turns 1 and 3.',rows:[
      ...Array.from({length:11},(_,i)=>({id:i===10?'concise-reply-3':`content-${i}`,criterion:`Original content check ${i}`,status:baseline&&i===10?'fail':'pass',expected:i===10?180:true,actual:baseline&&i===10?237:true,reason:'Compare the saved original text with the stated constraint.'})),
      ...Array.from({length:13},(_,i)=>({id:`native-${i}`,criterion:`Execution check ${i}`,status:'not_scored',reason:'Requires application execution evidence, not model prose.'})),
    ]};
}
function fixture(){
  const conditions=purposes.map(purpose=>({condition_id:`${purpose}-id`,purpose,models:[`${purpose}-model`],turns:[1,2,3].map(public_turn=>({
    public_turn,content:public_turn===2?'What is your training budget and study schedule?':`${purpose} exact original turn ${public_turn}.`,
    delivered_content:public_turn===2?'What is your training budget and study schedule?':`${purpose} historical delivered turn ${public_turn}.`,
    models:public_turn===2?[]:[`${purpose}-model`],original_word_count:public_turn===2?null:12,
    execution_kind:public_turn===2?'application_clarification':'native_agent',
  })),evaluation:evaluation(purpose==='baseline')}));
  conditions.push({condition_id:'managed-id',purpose:'managed',models:['managed-model'],turns:[{public_turn:1,content:'Exact original managed answer.',delivered_content:'Historical managed summary.',models:['managed-model'],original_word_count:158,execution_kind:'native_agent'}],evaluation:{available:false,reason:'The three-turn rubric does not apply to this one-turn session.'}} as any);
  return {state:'recorded',run_id:'retail-run',trace:{run:{condition_id:'baseline-id'},conversation:[1,2,3].flatMap(turn=>[
    {turn,role:'user',content:`Shared learner question ${turn}.`},{turn,role:'assistant',content:`baseline historical delivered turn ${turn}.`},
  ]),evaluation:{passed:24,total:24,rows:[]}},context:{
    'model-reply-review.json':{conditions},
    'routing-comparison.json':{conditions:conditions.filter(c=>c.purpose!=='baseline'&&c.purpose!=='managed').map(c=>({condition_id:c.condition_id,label:c.purpose,purpose:'requested non-Nemotron pool',status:'completed',cleanup_confirmed:true,actual_selected_models:c.models,usage:[],native_decisions:[],evaluation:{passed:24,total:24,rows:[]}}))},
    'platform-condition.json':{condition_id:'managed-id',status:'completed',cleanup_confirmed:true,reply:'Historical managed summary.'},
    'application-turns.json':[{public_turn:2,inference_calls:0,missing_constraints:['budget_sgd','days']}],
    'usersim-quality-flags.json':[{turn_idx:2,rating:'failure',detail:'Historical baseline judgment.'}],
    'usersim-setup.json':{outcome:{n_turns:3}},
  }};
}
function documentFor(component:any,props:Record<string,any>){return new JSDOM(render(component,{props}).body).window.document;}

describe('saved original retail answer presentation',()=>{
  it('keeps all four core condition answers separate while retaining historical diagnostic data',()=>{
    const context=fixture();
    for(const purpose of visiblePurposes)for(const turnIndex of [0,2]){
      const conditionId=`${purpose}-id`,scope=resolveReviewScope('dreamjob',context,'run',null,conditionId,'standalone',turnIndex);
      const doc=documentFor(LessonFacts,{stageId:'run',scenarioId:'dreamjob',context,scope,persona:null,conditionId,turnIndex});
      const original=doc.querySelector('[data-testid="original-advisor-reply"]')!;
      expect(original.textContent).toContain(`${purpose} exact original turn ${turnIndex+1}.`);
      expect(original.textContent).toContain(`${purpose}-model`);
      expect(original.textContent).not.toContain('historical delivered');
      expect(original.getAttribute('data-condition')).toBe(conditionId);
      const history=doc.querySelector('[data-testid="historical-delivered-reply"]')!;
      expect(history.hasAttribute('open')).toBe(false);
      expect(history.textContent).toContain(`${purpose} historical delivered turn ${turnIndex+1}.`);
      const options=[...doc.querySelectorAll('select[aria-label="Advisor condition"] option')];
      expect(options.map(option=>option.getAttribute('value'))).toEqual(visiblePurposes.map(p=>`${p}-id`));
    }
    expect(context.context['model-reply-review.json'].conditions).toHaveLength(7);
  });
  it('labels every condition’s Turn 2 as an application clarification with zero advisor calls',()=>{
    const context=fixture();
    for(const purpose of visiblePurposes){
      const conditionId=`${purpose}-id`,scope=resolveReviewScope('dreamjob',context,'run',null,conditionId,'standalone',1);
      const doc=documentFor(LessonFacts,{stageId:'run',scenarioId:'dreamjob',context,scope,persona:null,conditionId,turnIndex:1});
      const original=doc.querySelector('[data-testid="original-advisor-reply"]')!;
      expect(original.textContent).toContain('APPLICATION CLARIFICATION · NO ADVISOR MODEL CALL');
      expect(original.textContent).not.toContain('Model:');
      expect(doc.body.textContent).toContain('Advisor model calls: 0');
      expect(doc.querySelector('[data-testid="historical-delivered-reply"]')).toBeNull();
    }
  });
  it('attributes learner generation and historical continuation only to the baseline UserSim run',()=>{
    const context=fixture();
    for(const purpose of visiblePurposes){
      const conditionId=`${purpose}-id`,scope=resolveReviewScope('dreamjob',context,'run',null,conditionId,'standalone',0);
      const doc=documentFor(LessonFacts,{stageId:'run',scenarioId:'dreamjob',context,scope,persona:null,conditionId});
      const body=doc.body.textContent||'';
      if(purpose==='baseline'){
        expect(body).toContain('UserSim continued from the historical application-delivered version');
        expect(body).toContain('UserSim saved 3 public turns');
        expect(body).not.toContain('UserSim was not rerun');
        expect(doc.querySelector('.learner span')?.textContent).toBe('LEARNER · USERSIM');
      }else{
        expect(body).toContain('This condition replayed the baseline’s saved learner messages.');
        expect(body).toContain('UserSim was not rerun for this condition');
        expect(body).not.toContain('UserSim continued from');
        expect(body).not.toContain('UserSim saved 3 public turns');
        expect(doc.querySelector('.learner span')?.textContent).toBe('LEARNER · SAVED USERSIM MESSAGE');
      }
    }
    for(const scenarioId of ['photography','boardgames']){
      const scope=resolveReviewScope(scenarioId,context,'run',null,'','standalone',0);
      const doc=documentFor(LessonFacts,{stageId:'run',scenarioId,context,scope,persona:null});
      expect(doc.querySelector('.learner span')?.textContent).toBe('LEARNER · USERSIM');
      expect(doc.body.textContent).toContain('UserSim saved 3 public turns. Step 6 explains its separate answer-quality judgments and any warnings alongside the application checks.');
    }
  });
  it('shows unavailable evidence instead of borrowing baseline answers for a missing comparison turn',()=>{
    const context=fixture();context.context['model-reply-review.json'].conditions[1].turns=[];
    const scope=resolveReviewScope('dreamjob',context,'run',null,'fixed-candidate-id','standalone',0);
    const doc=documentFor(LessonFacts,{stageId:'run',scenarioId:'dreamjob',context,scope,persona:null,conditionId:'fixed-candidate-id'});
    expect(doc.body.textContent).toContain('original advisor reply is unavailable');
    expect(doc.querySelector('[data-testid="original-advisor-reply"]')).toBeNull();
    expect(doc.body.textContent).not.toContain('baseline historical delivered');
  });
  it('separates original-model checks from unscored execution criteria and removes historical score claims',()=>{
    const context=fixture();
    for(const purpose of visiblePurposes){
      const conditionId=`${purpose}-id`,scope=resolveReviewScope('dreamjob',context,'evaluate',null,conditionId,'standalone',0);
      const doc=documentFor(RecordedObservations,{stageId:'evaluate',scenarioId:'dreamjob',context,scope,conditionId});
      expect(doc.querySelector('[data-testid="original-evaluation-summary"]')?.textContent).toContain(`${purpose==='baseline'?10:11} of 11`);
      expect(doc.querySelector('[data-testid="unscored-model-criteria"]')?.hasAttribute('open')).toBe(false);
      expect(doc.querySelectorAll('.category .criterion')).toHaveLength(11);
      expect(doc.querySelectorAll('[data-testid="unscored-model-criteria"] .criterion')).toHaveLength(13);
      expect(doc.querySelectorAll('select[aria-label="Evaluation advisor condition"] option')).toHaveLength(4);
      expect(doc.body.textContent).not.toMatch(/24(?: of |\/)24|0\/0 checked/);
      expect(doc.body.textContent?.includes('Historical baseline judgment.')).toBe(purpose==='baseline');
    }
  });
  it('uses selected original checks in routing comparisons and the managed original in deployment',()=>{
    const context=fixture();
    const scope=resolveReviewScope('dreamjob',context,'routing',null,'fixed-candidate-id','standalone',0);
    const routing=documentFor(RecordedObservations,{stageId:'routing',scenarioId:'dreamjob',context,scope,conditionId:'fixed-candidate-id'});
    expect(routing.querySelector('[data-testid="original-evaluation-summary"]')?.textContent).toContain('11 of 11');
    expect(routing.body.textContent).not.toMatch(/24(?: of |\/)24/);
    expect([...routing.querySelectorAll('select[aria-label="Routing comparison condition"] option')].map(option=>option.getAttribute('value'))).toEqual(['fixed-candidate-id','capable-access-id','switchyard-id']);
    const managedScope=resolveReviewScope('dreamjob',context,'deploy',null,'','managed',0);
    const managed=documentFor(RecordedObservations,{stageId:'deploy',scenarioId:'dreamjob',context,scope:managedScope});
    expect(managed.querySelector('[data-testid="original-managed-reply"]')?.textContent).toBe('Exact original managed answer.');
    expect(managed.body.textContent).toContain('158 words');
  });
  it('offers three public turns for every standalone core execution condition',()=>{
    const context=fixture();
    for(const purpose of visiblePurposes){
      const scope=resolveReviewScope('dreamjob',context,'investigate',null,`${purpose}-id`,'standalone',2);
      const doc=documentFor(ExecutionViewer,{scope,conditionId:scope.conditionId,turnIndex:2});
      expect([...doc.querySelectorAll('select[aria-label="Trace public turn"] option')].map(option=>option.textContent)).toEqual(['Turn 1','Turn 2','Turn 3']);
    }
    const scope=resolveReviewScope('dreamjob',context,'deploy',null,'','managed',0);
    expect(documentFor(ExecutionViewer,{scope}).querySelector('select[aria-label="Trace public turn"]')).toBeNull();
  });
});
