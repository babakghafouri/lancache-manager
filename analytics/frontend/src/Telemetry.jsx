import React,{createContext,useContext,useEffect,useMemo,useState} from 'react';
import {telemetryURL} from './api';
const NetworkContext=createContext(null),ResourcesContext=createContext(null),StorageContext=createContext(null);
const empty=()=>({data:null,error:'',loading:true});
function snapshotState(value){return {data:value||null,error:value?.error||'',loading:false};}
function appendState(previous,incoming){
 const old=previous.data||{},point=incoming?.point,oldPoints=old.points||[];
 const pointTime=point?.ts??point?.timestamp,lastTime=oldPoints.length?(oldPoints[oldPoints.length-1].ts??oldPoints[oldPoints.length-1].timestamp):null;
 const points=point&&pointTime!==lastTime?[...oldPoints,point].slice(-120):(incoming?.available===false?[]:oldPoints);
 const data={...old,...incoming,points};if(point&&!incoming.current)data.current=point;
 return {data,error:incoming?.error||'',loading:false};
}
export function TelemetryProvider({children,enabled=true,refresh=0}){
 const [network,setNetwork]=useState(empty),[resources,setResources]=useState(empty),[storage,setStorage]=useState(empty);
 const [networkInterface,setNetworkInterface]=useState(''),[storageDevice,setStorageDevice]=useState(''),[connection,setConnection]=useState('connecting');
 useEffect(()=>{
  if(!enabled){setConnection('paused');return}
  let socket,timer,closed=false,delay=1000;
  setConnection('connecting');setNetwork(s=>({...s,loading:true,error:''}));setResources(s=>({...s,loading:true,error:''}));setStorage(s=>({...s,loading:true,error:''}));
  const connect=()=>{
   if(closed)return;
   try{socket=new WebSocket(telemetryURL({interface:networkInterface,device:storageDevice}));}
   catch{setConnection('reconnecting');timer=setTimeout(connect,delay);delay=Math.min(delay*2,15000);return}
   socket.onmessage=event=>{let message;try{message=JSON.parse(event.data)}catch{return}
    if(message.type==='ready'){setNetwork(snapshotState(message.network));setResources(snapshotState(message.resources));setStorage(snapshotState(message.storage));setConnection('connected');delay=1000;}
    else if(message.type==='sample'){setNetwork(old=>appendState(old,message.network));setResources(old=>appendState(old,message.resources));setStorage(old=>appendState(old,message.storage));}
   };
   socket.onclose=()=>{if(!closed){setConnection('reconnecting');timer=setTimeout(connect,delay);delay=Math.min(delay*2,15000);}};
   socket.onerror=()=>socket.close();
  };
  connect();return ()=>{closed=true;clearTimeout(timer);socket?.close()};
 },[enabled,networkInterface,storageDevice,refresh]);
 const networkValue=useMemo(()=>({...network,interface:networkInterface,setInterface:setNetworkInterface,connection}),[network,networkInterface,connection]);
 const resourcesValue=useMemo(()=>({...resources,connection}),[resources,connection]);
 const storageValue=useMemo(()=>({...storage,device:storageDevice,setDevice:setStorageDevice,connection}),[storage,storageDevice,connection]);
 return <NetworkContext.Provider value={networkValue}><ResourcesContext.Provider value={resourcesValue}><StorageContext.Provider value={storageValue}>{children}</StorageContext.Provider></ResourcesContext.Provider></NetworkContext.Provider>;
}
export const useNetworkTelemetry=()=>useContext(NetworkContext)||empty();
export const useResourcesTelemetry=()=>useContext(ResourcesContext)||empty();
export const useStorageTelemetry=()=>useContext(StorageContext)||empty();
