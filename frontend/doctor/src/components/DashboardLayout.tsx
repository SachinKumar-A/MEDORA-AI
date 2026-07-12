import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Activity, LayoutDashboard, Users, Search, Bell, BarChart2, 
  Settings, LogOut, Sun, Moon, Menu, X, ArrowUpRight, UserCheck 
} from 'lucide-react';
import { useQueue } from '../context/QueueContext';
import { useTheme } from '../context/ThemeContext';
import { NotificationsPanel } from './NotificationsPanel';
import { Badge } from './ui/Badge';

interface DashboardLayoutProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  children: React.ReactNode;
  onViewPatient: (patientId: string) => void;
}

export const DashboardLayout: React.FC<DashboardLayoutProps> = ({
  activeTab,
  setActiveTab,
  children,
  onViewPatient,
}) => {
  const { currentUser, logout, notifications, patients } = useQueue();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();

  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [profileDropdownOpen, setProfileDropdownOpen] = useState(false);

  const unreadCount = notifications.filter(n => !n.read).length;

  const menuItems = [
    { id: 'dashboard', label: 'Dashboard', icon: <LayoutDashboard size={18} /> },
    { id: 'queue', label: 'Patient Queue', icon: <Users size={18} /> },
    { id: 'search', label: 'Search Patients', icon: <Search size={18} /> },
    { id: 'analytics', label: 'Analytics', icon: <BarChart2 size={18} /> },
    { id: 'notifications', label: 'Notifications', icon: <Bell size={18} />, badge: unreadCount },
    { id: 'settings', label: 'Settings', icon: <Settings size={18} /> },
  ];

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const handleTabClick = (tabId: string) => {
    setActiveTab(tabId);
    setMobileMenuOpen(false);
  };

  return (
    <div className="min-h-screen flex flex-col bg-light-bg dark:bg-dark-bg text-light-text dark:text-dark-text transition-colors duration-300">
      
      {/* Top Header Bar */}
      <header className="sticky top-0 z-30 flex items-center justify-between px-4 lg:px-8 py-3.5 bg-white/80 dark:bg-dark-card/85 backdrop-blur border-b border-light-border dark:border-dark-border">
        
        {/* Left: Hamburger & Logo */}
        <div className="flex items-center gap-3.5">
          <button
            onClick={() => setMobileMenuOpen(true)}
            className="lg:hidden p-2 rounded-xl border border-light-border dark:border-dark-border text-light-muted dark:text-dark-muted hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors focus:outline-none"
          >
            <Menu size={18} />
          </button>
          
          <div className="flex items-center gap-2">
            <div className="h-8 w-8 bg-primary flex items-center justify-center rounded-xl shadow-glow-primary">
              <Activity className="text-white h-4.5 w-4.5" />
            </div>
            <div className="hidden sm:block">
              <span className="font-bold tracking-tight text-md">MEDORA</span>
              <span className="text-primary font-bold text-md"> Doctor</span>
            </div>
          </div>
          <div className="h-4 w-px bg-light-border dark:bg-dark-border hidden md:block"></div>
          <span className="text-xs font-bold text-light-muted dark:text-dark-muted hidden md:inline-flex items-center gap-1.5 bg-slate-100 dark:bg-slate-800 px-2.5 py-1 rounded-lg">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
            Triage Desk Active
          </span>
        </div>

        {/* Middle: Search Box Shortcut */}
        <div className="flex-1 max-w-md mx-8 hidden md:block">
          <div 
            onClick={() => handleTabClick('search')}
            className="group w-full flex items-center gap-2.5 px-3.5 py-2 border border-light-border dark:border-dark-border rounded-xl bg-slate-50/50 dark:bg-slate-900/30 hover:bg-white dark:hover:bg-dark-card text-light-muted dark:text-dark-muted text-xs cursor-pointer select-none transition-all shadow-sm"
          >
            <Search size={14} className="group-hover:text-primary transition-colors" />
            <span>Search patient ID, name, or symptoms...</span>
          </div>
        </div>

        {/* Right: Actions (Theme, Bell, Profile) */}
        <div className="flex items-center gap-3">
          
          {/* Theme Switcher */}
          <button
            onClick={toggleTheme}
            className="p-2.5 rounded-xl border border-light-border dark:border-dark-border text-light-muted dark:text-dark-muted hover:bg-slate-50 dark:hover:bg-slate-850 transition-colors focus:outline-none"
            title="Toggle Theme"
          >
            {theme === 'dark' ? <Sun size={16} className="text-warning" /> : <Moon size={16} />}
          </button>

          {patients.filter(p => p.riskLevel === 'Critical' && p.status !== 'Completed').length > 0 && (
            <div className="hidden sm:inline-flex items-center gap-2 rounded-full border border-critical/20 bg-critical/10 px-3 py-2 text-[11px] font-semibold text-critical animate-pulse-slow">
              <span>🚨</span>
              <span>{patients.filter(p => p.riskLevel === 'Critical' && p.status !== 'Completed').length} Critical Alerts</span>
            </div>
          )}

          {/* Notifications Bell */}
          <button
            onClick={() => setNotificationsOpen(true)}
            className="p-2.5 rounded-xl border border-light-border dark:border-dark-border text-light-muted dark:text-dark-muted hover:bg-slate-50 dark:hover:bg-slate-850 transition-colors focus:outline-none relative"
            title="Notifications"
          >
            <Bell size={16} />
            {unreadCount > 0 && (
              <span className="absolute top-1 right-1 flex h-4 w-4 transform translate-x-1 -translate-y-1">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-critical opacity-75"></span>
                <span className="relative inline-flex rounded-full h-4 w-4 bg-critical text-[9px] font-black text-white items-center justify-center">
                  {unreadCount}
                </span>
              </span>
            )}
          </button>

          {/* Profile Dropdown */}
          <div className="relative">
            <button
              onClick={() => setProfileDropdownOpen(!profileDropdownOpen)}
              className="flex items-center gap-2.5 p-1 pr-3 rounded-full border border-light-border dark:border-dark-border hover:bg-slate-50 dark:hover:bg-slate-850 transition-colors focus:outline-none"
            >
              <img
                src={currentUser?.avatar}
                alt={currentUser?.name}
                className="h-7 w-7 rounded-full object-cover border border-primary/20"
              />
              <span className="text-xs font-bold text-light-text dark:text-dark-text hidden sm:block">
                Dr. Blackwell
              </span>
            </button>

            {/* Profile Menu */}
            <AnimatePresence>
              {profileDropdownOpen && (
                <>
                  <div className="fixed inset-0 z-35" onClick={() => setProfileDropdownOpen(false)}></div>
                  <motion.div
                    initial={{ opacity: 0, y: 10, scale: 0.95 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    exit={{ opacity: 0, y: 10, scale: 0.95 }}
                    transition={{ duration: 0.15 }}
                    className="absolute right-0 mt-2 w-56 rounded-2xl bg-light-card dark:bg-dark-card border border-light-border dark:border-dark-border shadow-2xl p-2 z-40"
                  >
                    <div className="p-3 border-b border-light-border dark:border-dark-border mb-1">
                      <p className="text-xs font-bold text-light-text dark:text-dark-text">{currentUser?.name}</p>
                      <p className="text-[10px] text-light-muted dark:text-dark-muted mt-0.5">{currentUser?.email}</p>
                      <p className="text-[9px] text-primary font-bold bg-primary/10 px-2 py-0.5 rounded border border-primary/20 inline-block mt-2">
                        {currentUser?.role}
                      </p>
                    </div>
                    <button
                      onClick={() => {
                        handleTabClick('settings');
                        setProfileDropdownOpen(false);
                      }}
                      className="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors text-left"
                    >
                      <UserCheck size={14} />
                      <span>Account Settings</span>
                    </button>
                    <button
                      onClick={handleLogout}
                      className="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs hover:bg-critical/10 dark:hover:bg-critical/20 text-critical font-bold transition-colors text-left mt-1"
                    >
                      <LogOut size={14} />
                      <span>Logout Workspace</span>
                    </button>
                  </motion.div>
                </>
              )}
            </AnimatePresence>
          </div>

        </div>

      </header>

      {/* Main Body Layout */}
      <div className="flex-1 flex overflow-hidden">
        
        {/* Left Desktop Sidebar Navigation */}
        <aside className="w-64 bg-white dark:bg-dark-card border-r border-light-border dark:border-dark-border hidden lg:flex flex-col justify-between p-6">
          
          {/* Sidebar Menu */}
          <div className="space-y-1 relative">
            {menuItems.map((item) => {
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => handleTabClick(item.id)}
                  className={`w-full flex items-center justify-between px-3.5 py-3 rounded-xl text-xs font-bold transition-all relative z-10 ${
                    isActive 
                      ? 'text-primary' 
                      : 'text-light-muted dark:text-dark-muted hover:text-light-text dark:hover:text-dark-text hover:bg-slate-50 dark:hover:bg-slate-850'
                  }`}
                >
                  <div className="flex items-center gap-3">
                    {item.icon}
                    <span>{item.label}</span>
                  </div>
                  {item.badge !== undefined && item.badge > 0 && (
                    <Badge variant="critical" className="h-5 shrink-0 px-2">
                      {item.badge}
                    </Badge>
                  )}
                  {isActive && (
                    <motion.div
                      layoutId="active-indicator"
                      className="absolute inset-0 bg-primary/8 dark:bg-primary/10 border-l-2 border-primary rounded-xl z-[-1]"
                      transition={{ type: 'spring', stiffness: 350, damping: 30 }}
                    />
                  )}
                </button>
              );
            })}
          </div>

          {/* Sidebar Footer */}
          <div className="pt-6 border-t border-light-border dark:border-dark-border">
            <div className="bg-slate-50 dark:bg-slate-900/30 border border-light-border dark:border-dark-border rounded-2xl p-4 text-xs">
              <span className="font-bold text-light-text dark:text-dark-text block mb-1">Queue Health</span>
              <p className="text-[10px] text-light-muted dark:text-dark-muted mb-3 leading-relaxed">
                Triage accuracy meets hospital directives. Keep patient lists prioritized.
              </p>
              <button
                onClick={handleLogout}
                className="w-full flex items-center justify-center gap-2 py-2 border border-slate-200 dark:border-slate-800 rounded-xl hover:bg-critical/10 dark:hover:bg-critical/20 text-critical font-bold transition-all focus:outline-none"
              >
                <LogOut size={13} />
                <span>Secure Sign Out</span>
              </button>
            </div>
          </div>

        </aside>

        {/* Responsive Mobile Drawer Navigation */}
        <AnimatePresence>
          {mobileMenuOpen && (
            <div className="fixed inset-0 z-50 lg:hidden">
              {/* Backdrop */}
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                onClick={() => setMobileMenuOpen(false)}
                className="fixed inset-0 bg-slate-900/60 dark:bg-black/85 backdrop-blur-sm"
              />

              {/* Sidebar Menu Panel */}
              <motion.aside
                initial={{ x: '-100%' }}
                animate={{ x: 0 }}
                exit={{ x: '-100%' }}
                transition={{ type: 'tween', duration: 0.3 }}
                className="relative w-64 h-full bg-light-card dark:bg-dark-card border-r border-light-border dark:border-dark-border p-6 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between pb-6 border-b border-light-border dark:border-dark-border mb-6">
                    <div className="flex items-center gap-2">
                      <div className="h-8 w-8 bg-primary flex items-center justify-center rounded-xl">
                        <Activity className="text-white h-4.5 w-4.5" />
                      </div>
                      <span className="font-bold text-sm">MedixVerse.ai</span>
                    </div>
                    <button
                      onClick={() => setMobileMenuOpen(false)}
                      className="p-1 rounded-lg border border-light-border dark:border-dark-border text-light-muted dark:text-dark-muted hover:bg-slate-50 dark:hover:bg-slate-850"
                    >
                      <X size={16} />
                    </button>
                  </div>

                  <div className="space-y-1">
                    {menuItems.map((item) => {
                      const isActive = activeTab === item.id;
                      return (
                        <button
                          key={item.id}
                          onClick={() => handleTabClick(item.id)}
                          className={`w-full flex items-center justify-between px-3.5 py-3 rounded-xl text-xs font-bold transition-all relative ${
                            isActive 
                              ? 'text-primary bg-primary/5 dark:bg-primary/10 border-l-2 border-primary' 
                              : 'text-light-muted dark:text-dark-muted hover:bg-slate-50 dark:hover:bg-slate-850'
                          }`}
                        >
                          <div className="flex items-center gap-3">
                            {item.icon}
                            <span>{item.label}</span>
                          </div>
                          {item.badge !== undefined && item.badge > 0 && (
                            <Badge variant="critical" className="h-5">
                              {item.badge}
                            </Badge>
                          )}
                        </button>
                      );
                    })}
                  </div>
                </div>

                <button
                  onClick={handleLogout}
                  className="w-full flex items-center justify-center gap-2 py-2.5 border border-slate-200 dark:border-slate-800 rounded-xl hover:bg-critical/10 dark:hover:bg-critical/20 text-critical font-bold transition-all"
                >
                  <LogOut size={14} />
                  <span>Secure Sign Out</span>
                </button>
              </motion.aside>
            </div>
          )}
        </AnimatePresence>

        {/* Scrollable Core Workspace */}
        <main className="flex-1 overflow-y-auto px-4 lg:px-8 py-6 bg-slate-50/50 dark:bg-slate-950/15">
          {children}
        </main>

      </div>

      {/* Notifications Right Panel Slider */}
      <NotificationsPanel
        isOpen={notificationsOpen}
        onClose={() => setNotificationsOpen(false)}
        onViewPatient={onViewPatient}
      />

    </div>
  );
};
