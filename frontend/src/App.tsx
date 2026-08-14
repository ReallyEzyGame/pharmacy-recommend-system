import { useState } from 'react';
import { Search, Stethoscope, Activity, Settings, UserCircle, Menu, LogOut } from 'lucide-react';
import DrugSearch from './DrugSearch';
import HealthChat from './HealthChat';
import Auth from './Auth';
import useAuth from './store/UseAuth';
import './App.css';

function App() {
  const [activeTab, setActiveTab] = useState<'search' | 'chat'>('search');
  const { user, initialized, logout } = useAuth();

  if (!initialized) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh', backgroundColor: 'var(--bg-secondary)', color: 'var(--text-primary)' }}>
        Loading...
      </div>
    );
  }

  if (!user) {
    return <Auth />;
  }

  return (
    <div className="app-layout animate-fade-in">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="brand-icon">
            <Activity size={24} />
          </div>
          <span className="brand-title">MedRecommend</span>
        </div>
        
        <nav className="sidebar-nav">
          <div 
            className={`nav-item ${activeTab === 'search' ? 'active' : ''}`}
            onClick={() => setActiveTab('search')}
          >
            <Search className="icon" />
            <span>Drug Search</span>
          </div>
          <div 
            className={`nav-item ${activeTab === 'chat' ? 'active' : ''}`}
            onClick={() => setActiveTab('chat')}
          >
            <Stethoscope className="icon" />
            <span>AI Consultation</span>
          </div>
          
          <div style={{ flex: 1 }}></div>
          
          <div className="nav-item">
            <Settings className="icon" />
            <span>Settings</span>
          </div>
        </nav>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        {/* Topbar */}
        <header className="topbar">
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <button className="btn-icon" style={{ display: 'none' /* Show on mobile */ }}>
              <Menu size={20} />
            </button>
            <h1 className="topbar-title">
              {activeTab === 'search' ? 'Drug Search Database' : 'Healthcare Assistant'}
            </h1>
          </div>
          
          <div className="user-profile">
            <span style={{ fontSize: '0.9rem', fontWeight: 500 }}>{user.email || 'Dr. Smith'}</span>
            <div className="avatar">
              <UserCircle size={24} />
            </div>
            <button className="btn-icon" onClick={logout} title="Logout" style={{ marginLeft: '4px' }}>
              <LogOut size={20} />
            </button>
          </div>
        </header>

        {/* Dynamic Content Area */}
        <div className="content-area">
          {activeTab === 'search' ? <DrugSearch /> : <HealthChat />}
        </div>
      </main>
    </div>
  );
}

export default App;
