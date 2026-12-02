import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {expect,test,type Page} from '@playwright/test';

const repository='syseeker/persona-simulation-lab';
const rawEvidence=new RegExp(`^https://raw\\.githubusercontent\\.com/${repository}/[a-f0-9]{40}/recordings/`);
const scenarios=['photography','boardgames','dreamjob'];
async function stage(page:Page,target:number){
  const current=Number((await page.getByTestId('step-counter').innerText()).match(/Step (\d+)/)?.[1]);
  for(let index=0;index<Math.abs(target-current);index++)await page.getByRole('button',{name:current<target?'Next →':'← Back',exact:true}).click();
}
async function links(page:Page){
  return page.locator('a[href]').evaluateAll(elements=>elements.map(element=>(element as HTMLAnchorElement).href));
}
function evidenceLinks(urls:string[]){
  const evidence=urls.filter(url=>url.includes(`/${repository}/`)&&new URL(url).pathname.includes('/recordings/'));
  for(const url of evidence)expect(url).toMatch(rawEvidence);
  return evidence;
}
function sourceLinks(urls:string[]){
  const sources=urls.filter(url=>url.includes(`/${repository}/`)&&/#L\d+$/.test(url));
  for(const url of sources){
    const parsed=new URL(url);
    expect(parsed.hostname).toBe('github.com');
    expect(parsed.pathname).toMatch(new RegExp(`^/${repository}/blob/[a-f0-9]{40}/`));
  }
  return sources;
}
test.use({viewport:{width:1800,height:1100}});
test.beforeEach(async({page})=>{
  await page.route('**/api/**',async route=>{
    expect(route.request().method()).toBe('GET');
    expect(['/api/journey/lesson','/api/journey/demo-persona','/api/journey/metadata','/api/journey/execution'])
      .toContain(new URL(route.request().url()).pathname);
    await route.continue();
  });
});

for(const scenario of scenarios)test(`${scenario}: lessons and every Metadata condition open raw pinned evidence while code keeps line anchors`,async({page,request})=>{
  test.setTimeout(120000);
  const contextResponse=await request.get(`/api/journey/lesson?scenario_id=${scenario}`);
  const inventoryResponse=await request.get(`/api/journey/metadata?scenario_id=${scenario}`);
  expect(contextResponse.ok()).toBe(true);expect(inventoryResponse.ok()).toBe(true);
  const context=await contextResponse.json(),inventory=await inventoryResponse.json();
  expect(context.state).toBe('recorded');expect(context.inference_calls_for_inspection).toBe(0);
  expect(inventory.available).toBe(true);expect(inventory.inference_calls_for_inspection).toBe(0);
  const published=context.artifacts.filter((artifact:{url?:string})=>artifact.url).map((artifact:{url:string})=>artifact.url);
  expect(evidenceLinks(published).length).toBe(published.length);
  const code=Object.values(context.sources).filter((source:any)=>source.available).map((source:any)=>source.url) as string[];
  expect(sourceLinks(code).length).toBe(code.length);expect(code.length).toBeGreaterThan(0);
  await page.goto('/');
  if(scenario!=='photography')await page.getByLabel('Scenario',{exact:true}).selectOption(scenario);
  await expect(page.getByTestId('record-state')).toContainText(context.run_id.slice(0,8));
  let renderedEvidence=0,renderedCode=0;
  for(const audience of ['Simplified','Detailed']){
    await page.getByRole('button',{name:audience,exact:true}).click();await stage(page,1);
    for(let step=1;step<=9;step++){
      await stage(page,step);
      if(step===5)await expect(page.getByTestId('execution-viewer').locator('.observation')).toBeAttached();
      const urls=await links(page);renderedEvidence+=evidenceLinks(urls).length;renderedCode+=sourceLinks(urls).length;
    }
  }
  expect(renderedEvidence).toBeGreaterThan(0);expect(renderedCode).toBeGreaterThan(0);
  await page.getByRole('button',{name:/5\s+Metadata/}).click();
  await expect(page.locator('tr[data-requirement]').first()).toBeAttached();
  const choices=await page.getByRole('combobox',{name:'Condition',exact:true}).locator('option').evaluateAll(options=>options.map(option=>(option as HTMLOptionElement).value));
  expect(choices.length).toBe(inventory.conditions.length+1);
  for(const condition of choices){
    await page.getByRole('combobox',{name:'Condition',exact:true}).selectOption(condition);
    const urls=await page.locator('.metadata-page a[href]').evaluateAll(elements=>elements.map(element=>(element as HTMLAnchorElement).href));
    expect(urls.length).toBeGreaterThan(0);expect(evidenceLinks(urls).length).toBe(urls.length);
  }
});

test('the reported Designer configuration and its generated output open the exact public bytes without the GitHub file viewer',async({page,context,request})=>{
  test.skip(process.env.LAB_REVIEW_REMOTE_EVIDENCE!=='1','Set LAB_REVIEW_REMOTE_EVIDENCE=1 for the explicit two-file public-network check.');
  test.setTimeout(90000);
  const response=await request.get('/api/journey/metadata?scenario_id=dreamjob');
  expect(response.ok()).toBe(true);const inventory=await response.json();
  const artifacts=inventory.rows.flatMap((row:any)=>row.artifacts||[]);
  const filenames=['6a9679d12c2d011856533255-designer-configuration.projection.json',
    '2637d349362a16b5835a3857-designer-output.projection.json'];
  await page.goto('/');await page.getByLabel('Scenario',{exact:true}).selectOption('dreamjob');
  await expect(page.getByTestId('record-state')).toContainText('8ce3ace2');
  await page.getByRole('button',{name:/5\s+Metadata/}).click();
  await expect(page.locator('tr[data-requirement]').first()).toBeAttached();
  for(const filename of filenames){
    const artifact=artifacts.find((artifact:any)=>artifact.url?.endsWith('/'+filename));
    expect(artifact).toBeDefined();expect(artifact.url).toMatch(rawEvidence);
    await expect(page.locator('.metadata-page').locator(`a[href="${artifact.url}"]`).first()).toBeAttached();
    const remote=await context.newPage();
    try{
      const file=await remote.goto(artifact.url,{waitUntil:'domcontentloaded',timeout:30000});
      expect(file?.ok()).toBe(true);expect(file?.headers()['content-type']).not.toContain('text/html');
      const bytes=await file!.body();
      expect(createHash('sha256').update(bytes).digest('hex')).toBe(artifact.sha256);
      const publicPath=decodeURIComponent(new URL(artifact.url).pathname).split('/recordings/')[1];
      expect(bytes.equals(readFileSync(resolve('..','recordings',publicPath)))).toBe(true);
      expect(()=>JSON.parse(bytes.toString('utf8'))).not.toThrow();
      await expect(remote.locator('body')).not.toContainText('unicorn');
    }finally{await remote.close();}
  }
});
