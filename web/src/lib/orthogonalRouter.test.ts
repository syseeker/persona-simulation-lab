import{describe,it,expect}from'vitest';
import{integrationNodes,matchesPreviousDefaultLayout}from'./integrationLayout';
import{edgesFor,simpleBlocks}from'./lessonArchitecture';
import{routeConnections,routingObstacles,absoluteRectangles,rectanglesOverlap,segmentHitsRect,type RoutingLink,type GeometryNode,type Point,type Rect}from'./orthogonalRouter';

function distanceToSegment(box:Rect,a:Point,b:Point):number{
  const left=Math.min(a.x,b.x),right=Math.max(a.x,b.x),top=Math.min(a.y,b.y),bottom=Math.max(a.y,b.y);
  return Math.hypot(Math.max(left-box.x-box.width,box.x-right,0),Math.max(top-box.y-box.height,box.y-bottom,0));
}

function links(scenario:string,detailed:boolean):RoutingLink[]{
  const membership=new Map(simpleBlocks(scenario).flatMap(b=>b.members.map(id=>[id,b.id]))),grouped=new Map<string,RoutingLink>();
  for(const e of edgesFor(scenario)){const source=detailed?e.source:membership.get(e.source)||e.source,target=detailed?e.target:membership.get(e.target)||e.target;
    const label=detailed?e.label:({'person-situation':'Same person + learning goal','situation-learner':'Private test context','learner-advisor':'Public learner message','advisor-learner':'Public advisor reply','harness-tools':'Course tool connection / facts','harness-model':'Model connection / calls','harness-relay':'Observed execution','supervisor-workload':'Enforced access'}as Record<string,string>)[e.id]||e.label;
    if(source===target)continue;const id=`${source}-${target}-${e.kind}`;if(!grouped.has(id))grouped.set(id,{...e,id,source,target,label});}
  return[...grouped.values()];
}
function verify(nodes:GeometryNode[],connections:RoutingLink[]){
  const routed=routeConnections(nodes,connections),obstacles=routingObstacles(nodes);
  expect(routed.map(r=>r.id).sort()).toEqual(connections.map(r=>r.id).sort());
  for(const edge of routed){
    expect(edge.path).not.toContain('NaN');expect(edge.labelBox,`${edge.id} has a visible label`).toBeDefined();
    for(let i=1;i<edge.points.length;i++){
      const a=edge.points[i-1],b=edge.points[i];expect(a.x===b.x||a.y===b.y,`${edge.id}: orthogonal`).toBe(true);
      for(const obstacle of obstacles)expect(segmentHitsRect(a,b,obstacle),`${edge.id} crosses ${obstacle.id}`).toBe(false);
    }
    if(edge.labelBox){
      for(const obstacle of obstacles)expect(rectanglesOverlap(edge.labelBox,obstacle),`${edge.id} label covers ${obstacle.id}`).toBe(false);
      expect(Math.min(...edge.points.slice(1).map((p,index)=>distanceToSegment(edge.labelBox!,edge.points[index],p))),`${edge.id} label stays beside its own connection`).toBeLessThanOrEqual(5.01);
    }
  }
  for(let i=0;i<routed.length;i++)for(let j=i+1;j<routed.length;j++){
    const a=routed[i],b=routed[j];if(a.labelBox&&b.labelBox)expect(rectanglesOverlap(a.labelBox,b.labelBox),`${a.id}/${b.id} labels overlap`).toBe(false);
    for(const[label,other]of[[a,b],[b,a]])if(label.labelBox)for(let k=1;k<other.points.length;k++)expect(segmentHitsRect(other.points[k-1],other.points[k],label.labelBox),`${other.id} crosses ${label.id} label`).toBe(false);
  }
  return routed;
}
describe('obstacle-aware architecture connections',()=>{
  for(const scenario of['photography','boardgames','dreamjob'])for(const detailed of[false,true]){
    it(`routes every ${scenario} ${detailed?'detailed':'simplified'} path and label outside cards`,()=>{
      const nodes=integrationNodes(detailed,false),routed=verify(nodes,links(scenario,detailed)),rectangles=absoluteRectangles(nodes);
      const bounds={left:Math.min(...rectangles.map(r=>r.x)),right:Math.max(...rectangles.map(r=>r.x+r.width)),top:Math.min(...rectangles.map(r=>r.y)),bottom:Math.max(...rectangles.map(r=>r.y+r.height))};
      // Labels must not send ordinary connections around the whole drawing.
      for(const edge of routed)for(const point of edge.points){expect(point.x).toBeGreaterThanOrEqual(bounds.left-20);expect(point.x).toBeLessThanOrEqual(bounds.right+20);expect(point.y).toBeGreaterThanOrEqual(bounds.top-20);expect(point.y).toBeLessThanOrEqual(bounds.bottom+20);}
      expect(routed.reduce((sum,edge)=>sum+edge.points.length-2,0)).toBeLessThanOrEqual(detailed?64:40);
      expect(Math.max(...routed.map(edge=>edge.points.length-2))).toBeLessThanOrEqual(detailed?6:8);
      expect(bounds.right-bounds.left).toBeLessThanOrEqual(detailed?1900:1430);
      expect(bounds.bottom-bounds.top).toBeLessThanOrEqual(detailed?1360:1040);
    });
  }
  for(const detailed of[false,true])it(`routes the separate managed caller ${detailed?'detailed':'simplified'} boundary`,()=>verify(integrationNodes(detailed,true),links('dreamjob',detailed)));
  it('reroutes after a group moves, including its children',()=>{
    const nodes=integrationNodes(true,false).map(n=>n.id==='zone-inputs'?{...n,position:{x:n.position.x-120,y:n.position.y+80}}:n);
    verify(nodes,links('dreamjob',true));
  });
  it('reroutes a valid manually moved component and retains its exact position',()=>{
    const nodes=integrationNodes(false,false).map(n=>n.id==='models'?{...n,position:{x:n.position.x+150,y:n.position.y-120}}:n);
    const position={...nodes.find(n=>n.id==='models')!.position};verify(nodes,links('boardgames',false));expect(nodes.find(n=>n.id==='models')!.position).toEqual(position);
  });
  it('is deterministic and keeps reverse directions on separate ports',()=>{
    const nodes=integrationNodes(false,false),connections=links('photography',false),first=routeConnections(nodes,connections);
    expect(routeConnections(nodes,connections)).toEqual(first);
    const request=first.find(e=>e.source==='learner'&&e.target==='advisor')!,reply=first.find(e=>e.source==='advisor'&&e.target==='learner')!;
    expect(request.points[0]).not.toEqual(reply.points.at(-1));
  });
  it('uses the straight gap between aligned cards even when the text is wider than that gap',()=>{
    const nodes:GeometryNode[]=[{id:'a',position:{x:0,y:0},width:250,height:170},{id:'b',position:{x:0,y:270},width:250,height:170}];
    const [edge]=verify(nodes,[{id:'a-b',source:'a',target:'b',label:'Selected source identity and original hash'}]);
    expect(edge.points).toHaveLength(2);expect(edge.labelBox!.y).toBeGreaterThanOrEqual(170);expect(edge.labelBox!.y+edge.labelBox!.height).toBeLessThanOrEqual(270);
  });
  it('migrates exact previous defaults while preserving even a one-pixel custom move',()=>{
    const positions=[['zone-sandbox',620,-32],['person',0,0],['situation-block',0,248],['learner',310,106],['advisor',32,214],['courses',32,460],['guardrails',32,64],['models',1036,174],['evidence',310,490],['openshell',620,742],['platform',1036,490]].map(([id,x,y])=>({id:String(id),x:Number(x),y:Number(y)}));
    expect(matchesPreviousDefaultLayout(positions,false,false)).toBe(true);
    expect(matchesPreviousDefaultLayout(positions.map(p=>p.id==='models'?{...p,x:p.x+1}:p),false,false)).toBe(false);
    expect(matchesPreviousDefaultLayout(positions.slice(1),false,false)).toBe(false);
    expect(matchesPreviousDefaultLayout([...positions.slice(1),positions[1]],false,false)).toBe(false);
    expect(matchesPreviousDefaultLayout(positions,false,true)).toBe(false);
    const managed=[...positions.filter(p=>p.id!=='guardrails'),{id:'guardrails',x:32,y:52},{id:'zone-caller',x:620,y:-232}];
    expect(matchesPreviousDefaultLayout(managed,false,true)).toBe(true);
    const detailed=[['zone-inputs',0,0],['zone-sandbox',372,0],['zone-models',1044,0],['zone-evidence',1416,0],['personas',24,68],['situation',24,332],['designer',24,552],['usersim',24,850],['guardrails',32,68],['fabric',32,258],['harness',32,608],['mcp',322,608],['catalogue',32,898],['gateway',24,68],['litellm',24,348],['routing',24,582],['relay',24,68],['records',24,366],['checks',24,580],['helix',24,794],['openshell',1044,900],['platform',1416,1012]].map(([id,x,y])=>({id:String(id),x:Number(x),y:Number(y)}));
    expect(matchesPreviousDefaultLayout(detailed,true,false)).toBe(true);
    const detailedManaged=[...detailed.filter(p=>p.id!=='guardrails'),{id:'guardrails',x:32,y:52},{id:'zone-caller',x:372,y:-222}];
    expect(matchesPreviousDefaultLayout(detailedManaged,true,true)).toBe(true);
    expect(matchesPreviousDefaultLayout(detailedManaged.map(p=>p.id==='zone-sandbox'?{...p,y:p.y-1}:p),true,true)).toBe(false);
    expect(matchesPreviousDefaultLayout(integrationNodes(false,false).map(n=>({id:n.id,...n.position})),false,false)).toBe(false);
  });
});
