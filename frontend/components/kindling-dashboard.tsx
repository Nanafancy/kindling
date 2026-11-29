'use client'

import { useState } from 'react'
import {
  Activity, ArrowDownLeft, ArrowUpRight, Bell, ChevronDown, ChevronRight,
  CircleHelp, Command, CreditCard, Flame, LayoutDashboard, LifeBuoy,
  MoreHorizontal, Plus, Search, Settings2, ShieldCheck, SlidersHorizontal,
  Users, Wallet, X,
} from 'lucide-react'



const campaigns = [
  { name: 'First Spark', initials: 'FS', tone: 'orange', detail: 'New wallet onboarding', state: 'Active', spent: 6840, budget: 10000, users: '2,481', tx: '18,392' },
  { name: 'Community Builders', initials: 'CB', tone: 'purple', detail: 'Developer grants · Q4', state: 'Active', spent: 4225, budget: 8000, users: '1,209', tx: '9,841' },
  { name: 'Africa Launch', initials: 'AL', tone: 'blue', detail: 'Regional growth initiative', state: 'Active', spent: 1860, budget: 5000, users: '864', tx: '5,214' },
  { name: 'Testnet Explorers', initials: 'TE', tone: 'green', detail: 'Sepolia-to-Stellar pilot', state: 'Paused', spent: 940, budget: 2500, users: '392', tx: '2,106' },
]
const activity = [
  { initials: 'FS', title: 'First Spark', subtitle: 'New wallet sponsored', amount: '−0.00001 XLM', time: 'Just now', color: 'orange', icon: ArrowUpRight },
  { initials: 'CB', title: 'Community Builders', subtitle: 'Trustline created', amount: '−0.00001 XLM', time: '2 min ago', color: 'purple', icon: ArrowUpRight },
  { initials: 'FS', title: 'First Spark', subtitle: 'New wallet sponsored', amount: '−0.00001 XLM', time: '5 min ago', color: 'orange', icon: ArrowUpRight },
  { initials: 'AL', title: 'Africa Launch', subtitle: 'Campaign topped up', amount: '+500 USDC', time: '12 min ago', color: 'blue', icon: ArrowDownLeft },
]

function Brand() {
  return <div className="brand"><span className="brand-mark"><Flame size={20} fill="currentColor" /></span><span>kindling</span><span className="brand-beta">BETA</span></div>
}

function Sidebar({ active, onNavigate }: { active: string; onNavigate: (item: string) => void }) {
  const primary = [
    { name: 'Overview', icon: LayoutDashboard }, { name: 'Campaigns', icon: Flame },
    { name: 'Usage', icon: Activity }, { name: 'Wallet', icon: Wallet },
  ]
  return <aside className="sidebar">
    <Brand />
    <button className="workspace-switch"><span className="workspace-avatar">N</span><span className="workspace-copy"><strong>Northstar Labs</strong><small>Sponsor workspace</small></span><ChevronDown size={15} /></button>
    <div className="nav-label">WORKSPACE</div>
    <nav className="nav-list" aria-label="Main navigation">{primary.map(({ name, icon: Icon }) => <button key={name} className={`nav-item ${active === name ? 'selected' : ''}`} onClick={() => onNavigate(name)}><Icon size={17} /><span>{name}</span>{name === 'Campaigns' && <span className="nav-count">4</span>}</button>)}</nav>
    <div className="nav-label nav-label-spaced">PREFERENCES</div>
    <nav className="nav-list" aria-label="Preferences"><button className={`nav-item ${active === 'Settings' ? 'selected' : ''}`} onClick={() => onNavigate('Settings')}><Settings2 size={17} /><span>Settings</span></button><button className={`nav-item ${active === 'Help center' ? 'selected' : ''}`} onClick={() => onNavigate('Help center')}><LifeBuoy size={17} /><span>Help center</span></button></nav>
    <div className="sidebar-bottom"><div className="network-card"><div className="network-top"><span className="network-dot" /> Stellar testnet <ChevronDown size={14} /></div><p>Your campaigns are running on testnet.</p><button onClick={() => onNavigate('Network')}>Network settings <ChevronRight size={13} /></button></div><button className="profile"><span className="profile-avatar">JD</span><span className="profile-copy"><strong>Jordan Davis</strong><small>jordan@northstar.xyz</small></span><MoreHorizontal size={17} /></button></div>
  </aside>
}

function SpendChart() {
  const bars = [36, 48, 42, 57, 47, 65, 54, 72, 57, 80, 62, 74, 52, 68, 82, 60, 73, 88, 65, 77, 92, 69, 83, 71, 95, 75, 87, 69, 80, 97]
  return <div className="chart-wrap"><div className="chart-ylabels"><span>$800</span><span>$600</span><span>$400</span><span>$200</span><span>$0</span></div><div className="chart-content"><div className="chart-grid"><i /><i /><i /><i /><i /></div><div className="chart-bars" aria-label="Daily sponsored spend chart">{bars.map((height, index) => <div key={index} className={`chart-bar ${index > 23 ? 'chart-bar-current' : ''}`} style={{ height: `${height}%` }} title={`Day ${index + 1}`} />)}</div><div className="chart-xlabels"><span>Oct 1</span><span>Oct 8</span><span>Oct 15</span><span>Oct 22</span><span>Oct 30</span></div></div></div>
}

function CreateCampaignModal({ close }: { close: () => void }) {
  return <div className="modal-backdrop" role="presentation" onClick={close}><section className="create-modal" role="dialog" aria-modal="true" aria-labelledby="modal-title" onClick={(event) => event.stopPropagation()}><div className="modal-heading"><div><div className="eyebrow">NEW SPONSORSHIP</div><h2 id="modal-title">Create a campaign</h2></div><button className="icon-button" onClick={close} aria-label="Close"><X size={18} /></button></div><p className="modal-description">Set a budget and rules for the transactions you want to sponsor.</p><label className="form-label">Campaign name<input autoFocus placeholder="e.g. First Spark" /></label><label className="form-label">What are you funding?<select defaultValue="onboarding"><option value="onboarding">New wallet onboarding</option><option value="trustlines">Trustline creation</option><option value="community">Community program</option></select></label><div className="form-row"><label className="form-label">Budget<input placeholder="5,000" inputMode="decimal" /></label><label className="form-label">Currency<select defaultValue="USDC"><option>USDC</option><option>XLM</option></select></label></div><div className="policy-note"><ShieldCheck size={17} /><span>On-chain policies protect your budget. You can configure caps and expiry in the next step.</span></div><button className="primary-button modal-submit" onClick={close}>Continue to policies <ChevronRight size={16} /></button></section></div>
}

export default function KindlingDashboard() {
  const [active, setActive] = useState('Overview')
  const [period, setPeriod] = useState('Last 30 days')
  const [showCreate, setShowCreate] = useState(false)
  const [search, setSearch] = useState('')
  const [notice, setNotice] = useState('')
  const filteredCampaigns = campaigns.filter((campaign) => `${campaign.name} ${campaign.detail}`.toLowerCase().includes(search.toLowerCase()))
  return <div className="app-shell">
    <Sidebar active={active} onNavigate={setActive} />
    <main className="main-area">
      <header className="topbar"><div className="breadcrumb"><span>Northstar Labs</span><ChevronRight size={14} /><strong>{active}</strong></div><div className="topbar-actions"><span className="network-pill"><i /> Stellar testnet</span><button className="icon-button notification-button" aria-label="Notifications" onClick={() => setNotice('You’re all caught up.')}><Bell size={17} /><i /></button><span className="top-avatar">JD</span></div></header>
      <div className="dashboard-content">
        <div className="page-heading"><div><div className="eyebrow">MONDAY, OCTOBER 30, 2025 <span className="live-label"><i /> LIVE</span></div><h1>Your impact, at a glance.</h1><p>Here&apos;s what&apos;s happening across your sponsorship campaigns.</p></div><button className="primary-button" onClick={() => setShowCreate(true)}><Plus size={17} /> Create campaign</button></div>
        {notice && <div className="inline-notice" role="status">{notice}<button onClick={() => setNotice('')} aria-label="Dismiss"><X size={14} /></button></div>}
        <section className="stats-grid" aria-label="Campaign metrics">
          <article className="stat-card"><div className="stat-top"><span>Total sponsored</span><span className="stat-icon ember"><CreditCard size={17} /></span></div><strong className="stat-value">$12,925<span>.40</span></strong><div className="stat-foot"><span className="trend positive"><ArrowUpRight size={13} /> 12.8%</span><span>vs. last month</span><span className="stat-spark spark-orange">⌁</span></div></article>
          <article className="stat-card"><div className="stat-top"><span>People onboarded</span><span className="stat-icon violet"><Users size={17} /></span></div><strong className="stat-value">4,946</strong><div className="stat-foot"><span className="trend positive"><ArrowUpRight size={13} /> 8.2%</span><span>vs. last month</span><span className="stat-spark spark-purple">⌁</span></div></article>
          <article className="stat-card"><div className="stat-top"><span>Transactions sponsored</span><span className="stat-icon blue"><Activity size={17} /></span></div><strong className="stat-value">35,553</strong><div className="stat-foot"><span className="trend positive"><ArrowUpRight size={13} /> 18.6%</span><span>vs. last month</span><span className="stat-spark spark-blue">⌁</span></div></article>
          <article className="stat-card"><div className="stat-top"><span>Remaining budget</span><span className="stat-icon green"><Wallet size={17} /></span></div><strong className="stat-value">$8,134<span>.60</span></strong><div className="stat-foot"><span className="budget-inline"><span><i /></span> 39% used</span><button className="text-link" onClick={() => setActive('Wallet')}>Manage <ChevronRight size={13} /></button></div></article>
        </section>
        <section className="insights-grid">
          <article className="panel spend-panel"><div className="panel-heading"><div><div className="panel-title">Sponsorship spend</div><div className="panel-subtitle">Track your campaign spend over time</div></div><label className="select-wrap"><span className="sr-only">Spend chart period</span><select value={period} onChange={(event) => setPeriod(event.target.value)}><option>Last 30 days</option><option>Last 7 days</option><option>Last 90 days</option></select><ChevronDown size={13} /></label></div><div className="chart-summary"><strong>$4,284.20</strong><span className="trend positive"><ArrowUpRight size={13} /> 12.8%</span><span className="summary-caption">vs. previous period</span></div><SpendChart /><div className="chart-legend"><i /> Daily spend <span className="legend-separator" /><span className="legend-note">All campaigns · USD</span></div></article>
          <article className="panel activity-panel"><div className="panel-heading"><div><div className="panel-title">Recent activity</div><div className="panel-subtitle">Live updates from your campaigns</div></div><button className="icon-button subtle" aria-label="Activity options" onClick={() => setNotice('Activity is up to date.')}><MoreHorizontal size={19} /></button></div><div className="activity-list">{activity.map((item, index) => { const Icon = item.icon; return <div className="activity-row" key={`${item.title}-${index}`}><div className={`campaign-avatar ${item.color}`}>{item.initials}</div><div className="activity-copy"><strong>{item.title}</strong><span>{item.subtitle}</span></div><div className="activity-detail"><strong className={item.amount.startsWith('+') ? 'amount-in' : ''}><Icon size={13} />{item.amount}</strong><span>{item.time}</span></div></div> })}</div><button className="view-all" onClick={() => setActive('Usage')}>View all activity <ChevronRight size={14} /></button></article>
        </section>
        <section className="panel campaigns-panel"><div className="campaigns-heading"><div><div className="panel-title">Your campaigns <span className="table-count">04</span></div><div className="panel-subtitle">Manage and monitor your active sponsorships</div></div><div className="table-actions"><label className="search-box"><Search size={15} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search campaigns" aria-label="Search campaigns" /></label><button className="filter-button" onClick={() => setNotice('Showing all campaigns.') }><SlidersHorizontal size={15} /><span>Filters</span></button><button className="icon-button subtle" aria-label="More campaign options" onClick={() => setNotice('Campaign options opened.')}><MoreHorizontal size={19} /></button></div></div><div className="table-scroll"><table><thead><tr><th>CAMPAIGN</th><th>STATUS</th><th>BUDGET USED</th><th>USERS</th><th>TRANSACTIONS</th><th aria-label="Actions" /></tr></thead><tbody>{filteredCampaigns.map((campaign) => <tr key={campaign.name} onClick={() => setNotice(`${campaign.name} campaign selected.`)}><td><div className="campaign-cell"><span className={`campaign-avatar ${campaign.tone}`}>{campaign.initials}</span><span><strong>{campaign.name}</strong><small>{campaign.detail}</small></span></div></td><td><span className={`status-badge ${campaign.state === 'Paused' ? 'paused' : ''}`}><i />{campaign.state}</span></td><td><div className="budget-cell"><div className="budget-numbers"><strong>${campaign.spent.toLocaleString()}</strong><span>of ${campaign.budget.toLocaleString()}</span></div><div className="progress-track"><i style={{ width: `${campaign.spent / campaign.budget * 100}%` }} /></div></div></td><td className="table-number">{campaign.users}</td><td className="table-number">{campaign.tx}</td><td><button className="row-more" aria-label={`More options for ${campaign.name}`} onClick={(event) => { event.stopPropagation(); setNotice(`Options for ${campaign.name}.`) }}><MoreHorizontal size={18} /></button></td></tr>)}</tbody></table>{filteredCampaigns.length === 0 && <div className="empty-search">No campaigns match “{search}”.</div>}</div><div className="table-footer"><span>Showing <strong>{filteredCampaigns.length}</strong> of <strong>4</strong> campaigns</span><button onClick={() => setActive('Campaigns')}>View all campaigns <ChevronRight size={14} /></button></div></section>
        <footer className="footer-note"><span><ShieldCheck size={14} /> Protected by on-chain policies</span><span><span className="footer-dot" /> All systems operational</span><button onClick={() => setNotice('Kindling sponsorships are enforced by auditable Soroban policies.') }><CircleHelp size={14} /> How sponsorship works</button><span className="footer-shortcut"><Command size={12} /> K</span></footer>
      </div>
    </main>
    {showCreate && <CreateCampaignModal close={() => setShowCreate(false)} />}
  </div>
}
