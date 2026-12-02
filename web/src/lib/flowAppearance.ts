/** The map and its legend share the same visual meaning. */
export const flowAppearance = {
  prep: {label:'Preparation',color:'#477b66',dasharray:'12 7'},
  request: {label:'Request / response',color:'#3c6c95',dasharray:'none'},
  telemetry: {label:'Evidence',color:'#7b5da6',dasharray:'4 5'},
  control: {label:'Deployment control',color:'#9d7436',dasharray:'1 5'},
} as const;
export type FlowKind = keyof typeof flowAppearance;
