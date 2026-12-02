import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {expect,test,type Page} from '@playwright/test';

const repository='syseeker/persona-simulation-lab';
const readableEvidence=new RegExp(`^https://github\\.com/${repository}/blob/[a-f0-9]{40}/recordings/`);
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
  for(const url of evidence)expect(url).toMatch(readableEvidence);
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

for(const scenario of scenarios)test(`${scenario}: lessons and every Metadata condition open readable pinned GitHub evidence while code keeps line anchors`,async({page,request})=>{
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

test('the reported Designer configuration and generated output open readable GitHub file views backed by their exact recorded bytes',async({page,context,request})=>{
  test.skip(process.env.LAB_REVIEW_REMOTE_EVIDENCE!=='1','Set LAB_REVIEW_REMOTE_EVIDENCE=1 for the explicit two-file public-network check.');
  test.setTimeout(120000);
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
    expect(artifact).toBeDefined();expect(artifact.url).toMatch(readableEvidence);
    const parsed=new URL(artifact.url),[,revision,publicPath]=new RegExp(`^/${repository}/blob/([a-f0-9]{40})/(.+)$`).exec(decodeURIComponent(parsed.pathname))!;
    expect(publicPath).toBe('recordings/captures/dreamjob/8ce3ace2-0bb4-46f7-898c-795bc7da4794/baseline/36ce4b28-f20a-402b-9c25-b960aa5d7c40/'+filename);
    const committed=execFileSync('git',['show',`${revision}:${publicPath}`],{cwd:resolve('..')});
    expect(createHash('sha256').update(committed).digest('hex')).toBe(artifact.sha256);
    expect(committed.equals(readFileSync(resolve('..',publicPath)))).toBe(true);
    expect(()=>JSON.parse(committed.toString('utf8'))).not.toThrow();
    const link=page.locator('.metadata-page').locator(`a[href="${artifact.url}"]`).first();
    for(const details of await link.locator('xpath=ancestor::details').all()){
      if(await details.getAttribute('open')===null)await details.locator(':scope > summary').click();
    }
    await expect(link).toBeVisible();
    const [remote,initial]=await Promise.all([
      context.waitForEvent('page'),
      context.waitForEvent('response',response=>response.url()===artifact.url&&response.request().resourceType()==='document'),
      link.click()
    ]);
    const attempts:{attempt:number;url:string;status:number;content_type:string|undefined}[]=[];
    try{
      let file=initial;
      for(let attempt=1;attempt<=2;attempt++){
        attempts.push({attempt,url:file.url(),status:file.status(),content_type:file.headers()['content-type']});
        if(attempt===2||![429,503].includes(file.status()))break;
        const retryAfter=file.headers()['retry-after'],seconds=retryAfter?Number(retryAfter):2;
        if(!Number.isFinite(seconds)||seconds>5)break;
        await remote.waitForTimeout(Math.max(1000,seconds*1000));
        const retry=await remote.reload({waitUntil:'domcontentloaded',timeout:20000});
        expect(retry).not.toBeNull();file=retry!;
      }
      expect(file.ok(),JSON.stringify(attempts)).toBe(true);
      expect(file.headers()['content-type']).toContain('text/html');
      await remote.waitForLoadState('domcontentloaded');
      await expect(remote).toHaveURL(artifact.url);
      await expect(remote.locator('main')).toContainText(filename,{useInnerText:true});
      await expect(remote.getByText('Raw',{exact:true}).first()).toBeVisible();
      for(const field of ['preferred_brands','monthly_salary_range_sgd','learning_situation']){
        await expect(remote.locator('main')).toContainText(field,{useInnerText:true});
      }
      await expect(remote.locator('main')).toContainText(filename.includes('configuration')?'NeMo Data Designer':'hypothesis',{useInnerText:true});
      await expect(remote.locator('body')).not.toContainText('unicorn');
    }finally{
      const receipt=test.info().outputPath(filename+'-github-attempts.json');
      writeFileSync(receipt,JSON.stringify(attempts,null,2)+'\n');
      await test.info().attach(filename+'-github-attempts',{path:receipt,contentType:'application/json'});
      await remote.close();
    }
  }
});
