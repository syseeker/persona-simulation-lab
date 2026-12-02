import type {Node} from '@xyflow/svelte';

const card=(id:string,x:number,y:number,width:number,height:number,parentId?:string):Node=>({
  id,type:'component',position:{x,y},width,height,style:`width:${width}px;height:${height}px`,parentId,
  ...(parentId?{extent:'parent' as const}:{}),dragHandle:'.node-drag-handle',deletable:false,connectable:false,zIndex:2,data:{}
});
const zone=(id:string,title:string,x:number,y:number,width:number,height:number,kind:string,caption=''):Node=>({
  id,type:'zone',position:{x,y},width,height,style:`width:${width}px;height:${height}px`,
  dragHandle:'.zone-drag-handle',selectable:false,deletable:false,connectable:false,zIndex:0,
  data:{title,caption,kind,overlay:kind==='deployment'}
});

/** Saved positions remain authoritative. These defaults reserve space between
 * cards for connections, rather than using card interiors as routing lanes. */
export function integrationNodes(detailed:boolean,managed:boolean):Node[]{
  if(!detailed)return[
    zone('zone-sandbox','OpenShell · sandboxed advisor and course tools',680,-32,344,780,'deployment','Host simulator and model gateway stay outside'),
    ...(managed?[zone('zone-caller','Host caller · managed session',680,-232,344,172,'runtime','Checks stay outside OpenShell')]:[]),
    card('person',0,0,250,177),card('situation-block',0,280,250,177),card('learner',350,106,250,194),
    card('advisor',32,252,280,190,'zone-sandbox'),card('courses',32,540,280,188,'zone-sandbox'),
    card('guardrails',32,managed?52:64,280,108,managed?'zone-caller':'zone-sandbox'),card('models',1140,220,280,200),
    card('evidence',350,570,250,202),card('openshell',680,850,344,150),card('platform',1140,570,280,202)
  ];
  return[
    zone('zone-inputs','Test inputs and simulated learner',0,0,304,1308,'data'),
    zone('zone-sandbox','OpenShell · sandboxed workload',412,0,628,1167,'deployment','Advisor + selected harness + course tools'),
    ...(managed?[zone('zone-caller','Host caller · managed session',412,-222,628,194,'runtime','Input/output checks outside OpenShell')]:[]),
    zone('zone-models','Host-side model access',1148,0,304,916,'models','Credentials remain here'),
    zone('zone-evidence','Execution evidence and evaluation',1560,0,334,1084,'evidence'),
    card('personas',24,68,256,210,'zone-inputs'),card('situation',24,370,256,166,'zone-inputs'),
    card('designer',24,620,256,220,'zone-inputs'),card('usersim',24,956,256,290,'zone-inputs'),
    card('guardrails',32,managed?52:68,540,120,managed?'zone-caller':'zone-sandbox'),card('fabric',32,300,540,264,'zone-sandbox'),
    card('harness',32,670,250,205,'zone-sandbox'),card('mcp',346,670,250,205,'zone-sandbox'),
    card('catalogue',32,990,540,145,'zone-sandbox'),
    card('gateway',24,68,256,206,'zone-models'),card('litellm',24,402,256,160,'zone-models'),
    card('routing',24,646,256,210,'zone-models'),
    card('relay',24,68,286,224,'zone-evidence'),card('records',24,404,286,140,'zone-evidence'),
    card('checks',24,664,286,140,'zone-evidence'),card('helix',24,924,286,120,'zone-evidence'),
    card('openshell',1148,1000,304,294),card('platform',1560,1160,334,200)
  ];
}

/** Only the exact previous default positions are migrated. Any user-adjusted
 * position or partially saved layout keeps the existing restoration path. */
export function matchesPreviousDefaultLayout(positions:ReadonlyArray<{id:string;x:number;y:number}>,detailed:boolean,managed:boolean):boolean{
  const previous:(readonly[string,number,number])[]=detailed?[
    ['zone-inputs',0,0],['zone-sandbox',372,0],...(managed?[['zone-caller',372,-222] as const]:[]),
    ['zone-models',1044,0],['zone-evidence',1416,0],
    ['personas',24,68],['situation',24,332],['designer',24,552],['usersim',24,850],
    ['guardrails',32,managed?52:68],['fabric',32,258],['harness',32,608],['mcp',322,608],['catalogue',32,898],
    ['gateway',24,68],['litellm',24,348],['routing',24,582],['relay',24,68],['records',24,366],
    ['checks',24,580],['helix',24,794],['openshell',1044,900],['platform',1416,1012]
  ]:[
    ['zone-sandbox',620,-32],...(managed?[['zone-caller',620,-232] as const]:[]),
    ['person',0,0],['situation-block',0,248],['learner',310,106],['advisor',32,214],['courses',32,460],
    ['guardrails',32,managed?52:64],['models',1036,174],['evidence',310,490],['openshell',620,742],['platform',1036,490]
  ];
  if(positions.length!==previous.length)return false;
  const byId=new Map(positions.map(position=>[position.id,position]));
  return byId.size===previous.length&&previous.every(([id,x,y])=>byId.get(id)?.x===x&&byId.get(id)?.y===y);
}
