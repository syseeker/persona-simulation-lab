import {describe,it,expect} from 'vitest';
import {resolveReviewScope,routingExecuted,conditionInfo,visibleReviewConditions} from './reviewScope';
const context={run_id:'retail-run',trace:{run:{condition_id:'baseline-id'}},context:{
  'routing-comparison.json':{conditions:[{condition_id:'fixed-id',label:'fixed-candidate',purpose:'requested non-Nemotron pool'},{condition_id:'routed-id',label:'switchyard',purpose:'requested non-Nemotron pool'}]},
  'platform-condition.json':{condition_id:'managed-id'}
}};
describe('review evidence condition identity',()=>{
  it('keeps deployment standalone until the managed condition is selected',()=>{
    expect(resolveReviewScope('dreamjob',context,'deploy',null,'','standalone',0)).toMatchObject({conditionId:'baseline-id',purpose:'baseline',deployment:'standalone',publicTurn:1});
    expect(resolveReviewScope('dreamjob',context,'deploy',null,'','managed',0)).toMatchObject({conditionId:'managed-id',purpose:'managed'});
  });
  it('inspects platform links in the managed condition and never substitutes a routing condition',()=>{
    expect(resolveReviewScope('dreamjob',context,'build','platform','fixed-id','standalone',0).conditionId).toBe('managed-id');
  });
  it('preserves an explicit comparison for execution inspection and only marks routed work as routed',()=>{
    const fixed=resolveReviewScope('dreamjob',context,'investigate',null,'fixed-id','standalone',1);
    expect(fixed.conditionId).toBe('fixed-id');expect(routingExecuted(fixed)).toBe(false);
    expect(routingExecuted(resolveReviewScope('dreamjob',context,'routing',null,'routed-id','standalone',0))).toBe(true);
  });
  it('uses the selected advisor condition for original replies and their evaluation',()=>{
    for(const stage of ['run','evaluate']){
      expect(resolveReviewScope('dreamjob',context,stage,null,'fixed-id','standalone',2)).toMatchObject({conditionId:'fixed-id',purpose:'fixed-candidate',publicTurn:3});
      expect(routingExecuted(resolveReviewScope('dreamjob',context,stage,null,'routed-id','standalone',0))).toBe(true);
    }
    expect(resolveReviewScope('dreamjob',context,'build',null,'fixed-id','standalone',0).purpose).toBe('baseline');
  });
  it('rejects foreign comparison IDs and supplies plain-language purposes',()=>{
    expect(resolveReviewScope('dreamjob',context,'routing',null,'foreign-id','standalone',0).conditionId).toBe('baseline-id');
    expect(conditionInfo('available-switchyard').description).toContain('different pool');
  });
  it('shows the four core choices in teaching order without deleting historical diagnostics',()=>{
    const conditions=['available-fixed','switchyard','baseline','capable-access','available-switchyard','fixed-candidate','managed'].map(purpose=>({purpose}));
    expect(visibleReviewConditions(conditions).map(c=>c.purpose)).toEqual(['baseline','fixed-candidate','capable-access','switchyard']);
    expect(visibleReviewConditions(conditions,false).map(c=>c.purpose)).toEqual(['fixed-candidate','capable-access','switchyard']);
    expect(conditions).toHaveLength(7);
    expect(conditionInfo('capable-access').label).toBe('Mistral fixed');
    const saved={...context,context:{...context.context,'routing-comparison.json':{conditions:[{condition_id:'diagnostic-id',label:'available-fixed'}]}}};
    expect(resolveReviewScope('dreamjob',saved,'run',null,'diagnostic-id','standalone',0)).toMatchObject({conditionId:'baseline-id',purpose:'baseline'});
  });
  it('resolves routing identity labels separately from descriptive purpose text',()=>{
    const conditions=[
      {condition_id:'fixed-id',label:'fixed-candidate',purpose:'requested non-Nemotron pool'},
      {condition_id:'mistral-id',label:'capable-access',purpose:'second model candidate check'},
      {condition_id:'routed-id',label:'switchyard',purpose:'requested non-Nemotron pool'},
      {condition_id:'diagnostic-id',label:'available-fixed',purpose:'separate available-inventory diagnostic'},
    ];
    expect(visibleReviewConditions(conditions,false).map(c=>c.condition_id)).toEqual(['fixed-id','mistral-id','routed-id']);
    const recorded={...context,context:{...context.context,'routing-comparison.json':{conditions}}};
    for(const stage of ['run','investigate','evaluate','routing']){
      expect(resolveReviewScope('dreamjob',recorded,stage,null,'fixed-id','standalone',0)).toMatchObject({conditionId:'fixed-id',purpose:'fixed-candidate'});
      expect(resolveReviewScope('dreamjob',recorded,stage,null,'mistral-id','standalone',2)).toMatchObject({conditionId:'mistral-id',purpose:'capable-access',publicTurn:3});
    }
    expect(conditions[0].purpose).toBe('requested non-Nemotron pool');
    expect(visibleReviewConditions([{label:'available-fixed',purpose:'baseline'}])).toEqual([]);
  });
});
