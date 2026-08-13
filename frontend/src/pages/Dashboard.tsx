import { useEffect, useState } from 'react';
import { ArrowRight, Code2, FileText, Map, MessageCircle, Sparkles, UserRound, RefreshCw } from 'lucide-react';
import { Link } from 'react-router-dom';
import { getDashboard } from '../api/dashboard';
import { ApiError } from '../api/client';

function MetricCard({title,value,sub,Icon,path}:{title:string;value:any;sub:string;Icon:any;path:string}) {
  return <Link to={path} className="action-card" style={{textDecoration:'none',color:'inherit'}}>
    <div className="card-icon"><Icon size={21}/></div>
    <h2>{title}</h2>
    <p style={{fontSize:22,fontWeight:700,color:'#20304a',margin:'8px 0 3px'}}>{value}</p>
    <p>{sub}</p>
    <span style={{display:'flex',gap:6,alignItems:'center',color:'#1678df',fontSize:12,fontWeight:600,marginTop:'auto',paddingTop:16}}>Open <ArrowRight size={15}/></span>
  </Link>;
}

export function Dashboard(){
  const [data,setData]=useState<any>(null);
  const [error,setError]=useState('');
  async function load(){try{setError('');setData(await getDashboard())}catch(e){setError(e instanceof ApiError?e.message:'Unable to load dashboard.')}}
  useEffect(()=>{load()},[]);
  if(error) return <section className="empty-stage"><h2>Dashboard unavailable</h2><p>{error}</p><button className="primary" onClick={load}><RefreshCw size={16}/>Retry</button></section>;
  if(!data) return <section className="empty-stage"><h2>Loading your SAARTHI workspace…</h2><p>Getting your real career state from the backend.</p></section>;
  const p=data.profile||{}, r=data.resume||{}, c=data.coding_assessment||{}, i=data.interview||{}, s=data.skelly||{}, rm=data.roadmap||{}, a=data.next_action||{};
  return <>
    <header className="page-header"><div><p className="eyebrow">Your workspace</p><h1>{p.target_role?`${p.target_role} career command center`:'Career command center'}</h1><p className="muted">Your resume, interview, coding, SKEELY and roadmap state are coming directly from SAARTHI's backend.</p></div><Link className="secondary" to="/resume-creator"><Sparkles size={18}/>Create Resume</Link></header>
    <section className="welcome-band"><div><span className="status-dot"/>Next: <b>{a.message||'Continue your SAARTHI journey'}</b></div><button className="secondary" onClick={load}><RefreshCw size={15}/>Refresh</button></section>
    <section className="action-grid">
      <MetricCard title="Resume" value={r.score??'Not evaluated'} sub="Resume analysis score" Icon={FileText} path="/resume"/>
      <MetricCard title="Career Profile" value={p.target_role||'Set role'} sub="Your target role" Icon={UserRound} path="/career-profile"/>
      <MetricCard title="Interview" value={i.status||'Not started'} sub="Adaptive AI interview" Icon={MessageCircle} path="/interview"/>
      <MetricCard title="Coding" value={c.status||'Not started'} sub="AI-powered coding assessment" Icon={Code2} path="/coding-assessment"/>
      <MetricCard title="SKEELY" value={s.score??'Not available'} sub="Communication/body-language signal" Icon={UserRound} path="/interview"/>
      <MetricCard title="Roadmap" value={rm.progress!=null?`${rm.progress}%`:'Not generated'} sub="Personalized career roadmap" Icon={Map} path="/roadmap"/>
    </section>
    <section className="surface" style={{marginTop:18}}><p className="eyebrow">Career profile snapshot</p><div style={{display:'flex',gap:10,flexWrap:'wrap',marginTop:12}}>{(p.skills||[]).slice(0,10).map((x:any,n:number)=><span key={n} className="secondary" style={{minHeight:34}}>{typeof x==='string'?x:(x.name||JSON.stringify(x))}</span>)}{!(p.skills||[]).length&&<p className="muted">Complete your resume to build your profile.</p>}</div></section>
  </>;
}
