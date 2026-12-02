import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {marked} from 'marked';
import {expect,test,type Page} from '@playwright/test';

const run='8ce3ace2-0bb4-46f7-898c-795bc7da4794';
const reviewed=JSON.parse(process.env.LAB_REVIEW_EXPECTED_DEMOS||'{}');
const normalize=(text:string)=>text.replace(/\s+/g,' ').trim();
const sha=(text:string)=>createHash('sha256').update(text).digest('hex');
async function stage(page:Page,target:number){
  const current=Number((await page.getByTestId('step-counter').innerText()).match(/Step (\d+)/)?.[1]);
  for(let n=0;n<Math.abs(target-current);n++)await page.getByRole('button',{name:current<target?'Next →':'← Back',exact:true}).click();
  await expect(page.getByTestId('step-counter')).toHaveText(`Step ${target} of 9`);
}

for(const audience of ['Simplified','Detailed'])test(`${audience}: original answers and their own checks replace retail templates and old score`,async({page})=>{
  test.skip(reviewed.dreamjob!==run,'Supply the explicitly reviewed retail demo to inspect historical native answers.');
  test.setTimeout(90000);
  page.setDefaultTimeout(10000);
  const errors:string[]=[],requests:string[]=[];
  page.on('pageerror',error=>errors.push(error.message));
  await page.route('**/api/**',async route=>{
    const request=route.request(),url=new URL(request.url());
    expect(request.method()).toBe('GET');
    expect(['/api/journey/lesson','/api/journey/demo-persona','/api/journey/metadata','/api/journey/execution']).toContain(url.pathname);
    requests.push(url.pathname);await route.continue();
  });
  await page.setViewportSize({width:1800,height:1100});
  await page.goto('/');
  await page.getByLabel('Scenario',{exact:true}).selectOption('dreamjob');
  await expect(page.getByTestId('record-state')).toContainText(run.slice(0,8));
  const response=await page.request.get('/api/journey/lesson?scenario_id=dreamjob');
  expect(response.ok()).toBe(true);const lesson=await response.json();
  expect(lesson.inference_calls_for_inspection).toBe(0);
  const conditions=lesson.context['model-reply-review.json'].conditions;
  const standalone=conditions.filter((c:any)=>['baseline','fixed-candidate','switchyard','capable-access'].includes(c.purpose));
  expect(standalone).toHaveLength(4);
  await page.getByRole('button',{name:audience,exact:true}).click();
  await stage(page,4);
  await expect(page.getByLabel('Advisor condition',{exact:true}).locator('option')).toHaveCount(4);
  for(const condition of standalone){
    console.log(`${audience}: reviewing original answers for ${condition.purpose}`);
    await page.getByLabel('Advisor condition',{exact:true}).selectOption(condition.condition_id);
    await expect(page.getByRole('button',{name:'Turn 1',exact:true})).toHaveClass(/pressed/);
    for(const turn of condition.turns){
      await page.getByRole('button',{name:`Turn ${turn.public_turn}`,exact:true}).click();
      const article=page.getByTestId('original-advisor-reply');
      await expect(article).toHaveAttribute('data-condition',condition.condition_id);
      await expect(article).toHaveAttribute('data-turn',String(turn.public_turn));
      const expected=await page.evaluate(html=>new DOMParser().parseFromString(html,'text/html').body.textContent||'',marked.parse(turn.content,{async:false}));
      expect(normalize(await article.locator(':scope > div').textContent()||'')).toBe(normalize(expected));
      if(turn.execution_kind==='application_clarification'){
        await expect(article).toContainText('NO ADVISOR MODEL CALL');
        await expect(page.getByTestId('historical-delivered-reply')).toHaveCount(0);
        await expect(page.getByTestId('scenario-facts')).toContainText('Advisor model calls: 0');
        await expect(page.getByRole('note')).toContainText('No advisor model, Fabric invocation or course-tool call');
      }else{
        expect(sha(turn.content)).toBe(turn.model_proposal_sha256);
        expect(turn.content).not.toBe(turn.delivered_content);
        await expect(article).toContainText(turn.models[0]);
        const historical=page.getByTestId('historical-delivered-reply');
        await expect(historical).not.toHaveAttribute('open');
        await historical.locator('summary').click();
        const delivered=await page.evaluate(html=>new DOMParser().parseFromString(html,'text/html').body.textContent||'',marked.parse(turn.delivered_content,{async:false}));
        expect(normalize(await historical.locator('.conversation-message').textContent()||'')).toBe(normalize(delivered));
        await historical.locator('summary').click();
        await expect(page.getByRole('note')).toHaveCount(0);
      }
    }
  }
  await page.getByLabel('Advisor condition',{exact:true}).selectOption(standalone.find((c:any)=>c.purpose==='capable-access').condition_id);
  await page.getByRole('button',{name:'Turn 3',exact:true}).click();
  await page.screenshot({path:resolve('..','.private/review/2026-12-02-original-retail-replies',`${audience.toLowerCase()}-mistral-original.png`)});
  await page.setViewportSize({width:1050,height:900});
  const bounds=await page.getByTestId('original-advisor-reply').boundingBox();
  const panel=await page.getByTestId('journey-panel').boundingBox();
  expect(bounds!.x+bounds!.width).toBeLessThanOrEqual(panel!.x+panel!.width+1);
  await page.setViewportSize({width:1800,height:1100});
  await stage(page,6);
  console.log(`${audience}: reviewing original-answer criteria`);
  for(const condition of standalone){
    await page.getByLabel('Evaluation advisor condition').selectOption(condition.condition_id);
    const summary=page.getByTestId('original-evaluation-summary');
    await expect(summary).toContainText(`${condition.evaluation.passed} of 11`);
    await expect(summary).toContainText(`${condition.evaluation.failed} failed`);
    await expect(page.getByTestId('unscored-model-criteria')).not.toHaveAttribute('open');
    await expect(page.getByTestId('scenario-facts')).not.toContainText(/24\s*(?:\/|of)\s*24|24 of 24|Historical application-delivery checks/);
    if(condition.purpose==='baseline'){
      await page.getByTestId('scenario-facts').locator('details.criterion > summary').filter({hasText:'Turn 3 stays within the 180-word response limit'}).click();
      await expect(page.getByTestId('scenario-facts')).toContainText('Observed 237 words');
    }
  }
  await stage(page,7);
  console.log(`${audience}: reviewing routing criteria`);
  await expect(page.getByLabel('Routing comparison condition').locator('option')).toHaveCount(3);
  for(const condition of standalone.filter((c:any)=>c.purpose!=='baseline')){
    await page.getByLabel('Routing comparison condition').selectOption(condition.condition_id);
    await expect(page.getByTestId('original-evaluation-summary')).toContainText('11 of 11');
    await expect(page.getByTestId('scenario-facts')).not.toContainText(/24 of 24|24\/24|Saved-answer checks/);
  }
  await stage(page,9);await page.getByLabel('Deployment condition').selectOption('managed');
  const managed=conditions.find((c:any)=>c.purpose==='managed');
  const original=page.getByTestId('original-managed-reply');
  await expect(original).toBeVisible();
  const expectedManaged=await page.evaluate(html=>new DOMParser().parseFromString(html,'text/html').body.textContent||'',marked.parse(managed.turns[0].content,{async:false}));
  expect(normalize(await original.textContent()||'')).toBe(normalize(expectedManaged));
  expect(errors).toEqual([]);expect(requests.length).toBeGreaterThan(0);
  await page.screenshot({path:resolve('..','.private/review/2026-12-02-original-retail-replies',`${audience.toLowerCase()}-managed-original.png`)});
});

test('each visible execution condition has three distinct, evidence-linked turn views',async({page})=>{
  test.skip(reviewed.dreamjob!==run,'Supply the explicitly reviewed retail demo.');
  test.setTimeout(90000);page.setDefaultTimeout(10000);
  await page.route('**/api/**',async route=>{expect(route.request().method()).toBe('GET');await route.continue();});
  await page.goto('/');await page.getByLabel('Scenario',{exact:true}).selectOption('dreamjob');
  await expect(page.getByTestId('record-state')).toContainText(run.slice(0,8));
  await stage(page,5);
  const selector=page.getByLabel('Execution condition');
  await expect(selector.locator('option')).toHaveCount(4);
  const ids=await selector.locator('option').evaluateAll(options=>options.map(option=>(option as HTMLOptionElement).value));
  for(const id of ids){
    await selector.selectOption(id);
    await expect(page.getByLabel('Trace public turn')).toHaveValue('0');
    const views:any[]=[];
    for(let turn=1;turn<=3;turn++){
      await page.getByLabel('Trace public turn').selectOption(String(turn-1));
      const response=await page.request.get(`/api/journey/execution?scenario_id=dreamjob&condition_id=${id}&public_turn=${turn}`);
      expect(response.ok()).toBe(true);const data=await response.json();views.push(data);
      expect(data.selected_turn.number).toBe(turn);
      expect(data.inference_calls_for_inspection).toBe(0);
      await expect(page.getByTestId('execution-viewer')).toHaveAttribute('data-condition',id);
      if(turn===2){
        expect(data.correlation.status).toBe('application-only');expect(data.spans).toEqual([]);expect(data.tools).toEqual([]);
        await expect(page.getByTestId('execution-viewer')).toContainText('There is no native agent subtree for this clarification');
      }else{
        expect(data.correlation.status).toBe('turn-linked');
        expect(data.spans.length).toBeGreaterThan(0);
        const toolName=turn===1?'get_course_details':'search_courses';
        expect(data.tools.some((tool:any)=>tool.name.endsWith(toolName))).toBe(true);
        await expect(page.getByTestId('execution-viewer').locator('.tool-fact').first()).toContainText(toolName);
      }
    }
    const first=new Set(views[0].spans.map((span:any)=>span.id));
    expect(views[2].spans.some((span:any)=>first.has(span.id))).toBe(false);
    expect(views[0].condition_span_count).toBe(views[2].condition_span_count);
    expect(views[0].usage.summary).toEqual(views[2].usage.summary);
  }
});

test('published answer supplement contains exact final text without private prompts or reasoning',async({request})=>{
  test.skip(reviewed.dreamjob!==run,'Supply the explicitly reviewed retail demo.');
  const response=await request.get('/api/journey/lesson?scenario_id=dreamjob');expect(response.ok()).toBe(true);
  const lesson=await response.json(),review=lesson.context['model-reply-review.json'];
  const file=JSON.parse(readFileSync(resolve('..','recordings/model-reply-review/dreamjob',run,'model-reply-review.json'),'utf8'));
  expect(review).toEqual(file);
  expect(review.conditions).toHaveLength(7);
  const serialized=JSON.stringify(review);
  expect(serialized).not.toMatch(/reasoning_content|behavioral_profile|persona_text|original_persona|\/home\/|-----BEGIN .*PRIVATE KEY-----/);
  expect(review.conditions.flatMap((c:any)=>c.turns).filter((t:any)=>t.execution_kind!=='application_clarification')).toHaveLength(13);
});
