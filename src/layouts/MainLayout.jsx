import { useAuth, useLabTrack, useCart } from '../context/hooks';
import React, { useRef, useState } from 'react';
import './MainLayout.css';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { NotificationPanel } from '../components/notification/NotificationPanel';
import { SupportContacts } from '../components/common/SupportContacts';
import { Breadcrumb } from '../components/common/Breadcrumb';
import {
  LayoutDashboard,
  Building2,
  Package,
  Users,
  History,
  FileSpreadsheet,
  ArrowRightLeft,
  BarChart3,
  BrainCircuit,
  Bell,
  Settings,
  LogOut,
  User,
  Menu,
  X,
  Search,
  BookOpen,
  Send,
  CalendarCheck,
  PackagePlus,
  QrCode,
  Zap,
  ShoppingCart
} from 'lucide-react';

export const MainLayout = ({ children }) => {
  const { user, logout } = useAuth();
  const { cart } = useCart();
  const { notificationsList } = useLabTrack();
  const location = useLocation();
  const navigate = useNavigate();

  const [menuLocation, setMenuLocation] = useState(null);
  const [notificationLocation, setNotificationLocation] = useState(null);
  const menuToggle = useRef(null);
  const mobileMenuOpen = menuLocation === location;
  const showNotifications = notificationLocation === location;

  const closeOnEscape = (event) => {
    if (event.key !== 'Escape') return;
    if (mobileMenuOpen) {
      setMenuLocation(null);
      menuToggle.current?.focus();
    }
    setNotificationLocation(null);
  };

  const role = user?.role || 'student';
  const roleNotifications = notificationsList.filter(n => {
    if (n.targetRoles && n.targetRoles.length > 0 && !n.targetRoles.includes(role)) return false;
    if (role === 'admin') {
      const allowed = ['equipment_addition', 'bulk_import', 'bulk_event_issue', 'inter_lab_transfer', 'system'];
      if (n.category && !allowed.includes(n.category)) return false;
    }
    return true;
  });

  const unreadCount = roleNotifications.filter(n => !n.read).length;

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  // Nav Configurations by Role
  const getNavItems = () => {
    const role = user?.role || 'student';

    if (role === 'admin') {
      return [
        { label: 'Dashboard', path: '/admin/dashboard', icon: LayoutDashboard },
        { label: 'Labs', path: '/labs', icon: Building2 },
        { label: 'Event / Club Requests', path: '/event-issue', icon: CalendarCheck },
        { label: 'Equipment', path: '/equipment', icon: Package },
        { label: 'Users', path: '/users', icon: Users },
        { label: 'Transactions', path: '/transactions', icon: History },
        { label: 'Requests', path: '/requests', icon: FileSpreadsheet },
        { label: 'Inter-Lab Transfers', path: '/inter-lab-transfers', icon: ArrowRightLeft },
        { label: 'Reports & Analytics', path: '/reports', icon: BarChart3 },
        { label: 'Smart Procurement', path: '/smart-procurement', icon: BrainCircuit },
        { label: 'Notifications', path: '/notifications', icon: Bell, badge: unreadCount },
        { label: 'Settings', path: '/settings', icon: Settings }
      ];
    }

    if (role === 'assistant') {
      return [
        { label: 'Dashboard', path: '/assistant/dashboard', icon: LayoutDashboard },
        { label: 'Equipment', path: '/equipment', icon: Package },
        { label: 'Issue Equipment', path: '/issue-equipment', icon: QrCode },
        { label: 'Return Equipment', path: '/return-equipment', icon: History },
        { label: 'Bulk Import', path: '/bulk-import', icon: PackagePlus },
        { label: 'Event / Club Requests', path: '/event-issue', icon: CalendarCheck },
        { label: 'Requests', path: '/requests', icon: FileSpreadsheet },
        { label: 'Inter-Lab Transfers', path: '/inter-lab-transfers', icon: ArrowRightLeft },
        { label: 'Transactions', path: '/transactions', icon: History },
        { label: 'Notifications', path: '/notifications', icon: Bell, badge: unreadCount },
        { label: 'Profile', path: '/profile', icon: User }
      ];
    }

    if (role === 'faculty') {
      return [
        { label: 'Dashboard', path: '/faculty/dashboard', icon: LayoutDashboard },
        { label: 'Browse Equipment', path: '/browse-equipment', icon: Search },
        { label: 'Request Equipment', path: '/request-equipment', icon: Send },
        { label: 'My Borrowings', path: '/transactions', icon: BookOpen },
        { label: 'Requests & Approvals', path: '/requests', icon: FileSpreadsheet },
        { label: 'Quick Borrow', path: '/quick-borrow', icon: Zap },
        { label: 'Event / Club Requests', path: '/event-issue', icon: CalendarCheck },
        { label: 'Inter-Lab Requests', path: '/inter-lab-transfers', icon: ArrowRightLeft },
        { label: 'Notifications', path: '/notifications', icon: Bell, badge: unreadCount },
        { label: 'Profile', path: '/profile', icon: User }
      ];
    }

    // Student
    return [
      { label: 'Dashboard', path: '/student/dashboard', icon: LayoutDashboard },
      { label: 'Browse Equipment', path: '/browse-equipment', icon: Search },
      { label: 'Equipment Cart', path: '/cart', icon: ShoppingCart, badge: cart.count },
      { label: 'My Borrowings', path: '/transactions', icon: BookOpen },
      { label: 'My Requests', path: '/requests', icon: FileSpreadsheet },
      { label: 'Notifications', path: '/notifications', icon: Bell, badge: unreadCount },
      { label: 'Profile', path: '/profile', icon: User }
    ];
  };

  const navItems = getNavItems();

  return (
    <div className="app-container" onKeyDown={closeOnEscape}>
      {/* OFFICIAL UNIVERSITY TOP HEADER */}
      <header
        style={{
          backgroundColor: 'var(--color-bg-header)',
          borderBottom: '3px solid #1e40af',
          color: '#ffffff',
          position: 'sticky',
          top: 0,
          zIndex: 900
        }}
      >
        {/* Top institutional strip */}
        <div
          className="portal-top-strip"
          style={{
            backgroundColor: 'var(--color-bg-header-top)',
            padding: '4px 1.5rem',
            fontSize: '0.75rem',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            borderBottom: '1px solid rgba(255,255,255,0.1)'
          }}
        >
          <span>OFFICIAL UNIVERSITY LABORATORY MANAGEMENT PORTAL</span>
          <span>Academic Year {new Date().getFullYear()}–{new Date().getFullYear() + 1}</span>
        </div>

        {/* Main Header Bar */}
        <div
          className="portal-main-header"
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '0.75rem 1.5rem'
          }}
        >
          {/* Left Brand / Logo */}
          <div className="portal-header-brand-group">
            <button
              type="button"
              ref={menuToggle}
              onClick={() => {
                setMenuLocation(mobileMenuOpen ? null : location);
                setNotificationLocation(null);
              }}
              aria-label="Toggle navigation"
              aria-expanded={mobileMenuOpen}
              aria-controls="portal-navigation"
              className="btn btn-inverse btn-icon mobile-toggle-btn"
            >
              {mobileMenuOpen ? <X size={22} /> : <Menu size={22} />}
            </button>

            <Link to="/" aria-label="LabTrack home" className="header-brand" onClick={() => setMenuLocation(null)}>
              <img src="/labtrack-chip.svg" alt="" width="44" height="44" className="header-brand-icon" />
              <div>
                <div className="header-brand-name">
                  LabTrack
                </div>
                <div className="header-brand-subtitle">
                  Smart Laboratory Equipment Management System
                </div>
              </div>
            </Link>
          </div>

          {/* Right Controls */}
          <div className="portal-header-controls" style={{ display: 'flex', alignItems: 'center', gap: '1.25rem' }}>
            {role === 'student' && <Link to="/cart" style={{ color: '#fff', display: 'flex', alignItems: 'center', gap: '6px' }} aria-label={`Equipment cart, ${cart.count} units`}><ShoppingCart size={20} /><span>{cart.count}</span></Link>}
            {/* Notification Bell */}
            <div className="portal-notification-anchor">
              <button
                type="button"
                className="btn btn-inverse btn-icon"
                aria-label="Notifications"
                aria-expanded={showNotifications}
                onClick={() => {
                  setNotificationLocation(showNotifications ? null : location);
                  setMenuLocation(null);
                }}
                style={{
                  position: 'relative'
                }}
              >
                <Bell size={20} />
                {unreadCount > 0 && (
                  <span
                    style={{
                      position: 'absolute',
                      top: '2px',
                      right: '2px',
                      backgroundColor: '#ef4444',
                      color: '#ffffff',
                      fontSize: '0.65rem',
                      fontWeight: 700,
                      width: '16px',
                      height: '16px',
                      borderRadius: '50%',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center'
                    }}
                  >
                    {unreadCount}
                  </span>
                )}
              </button>

              {showNotifications && (
                <NotificationPanel onClose={() => setNotificationLocation(null)} />
              )}
            </div>

            {/* User Profile Tag */}
            <div className="portal-account-controls">
              <div className="portal-profile-label" style={{ textAlign: 'right' }}>
                <div style={{ fontSize: '0.85rem', fontWeight: 600, color: '#ffffff' }}>
                  {user?.name || 'Portal User'}
                </div>
                <div style={{ fontSize: '0.7rem', color: '#cbd5e1', textTransform: 'capitalize' }}>
                  Role: <span style={{ color: '#93c5fd', fontWeight: 600 }}>{user?.is_hod ? 'HOD' : user?.role || 'Guest'}</span>
                </div>
              </div>

              <button
                onClick={handleLogout}
                title="Logout"
                aria-label="Logout"
                className="btn btn-inverse btn-icon"
              >
                <LogOut size={16} />
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* BODY CONTENT AREA WITH SIDEBAR */}
      <div className="portal-body" style={{ display: 'flex', flex: 1 }}>
        {/* LEFT SIDEBAR NAVIGATION */}
        <aside
          style={{
            width: '240px',
            backgroundColor: 'var(--color-bg-sidebar)',
            borderRight: '1px solid var(--color-border)',
            padding: '1.25rem 0',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            minHeight: 'calc(100vh - 85px)'
          }}
          className={`portal-sidebar ${mobileMenuOpen ? 'is-open' : ''}`}
        >
          <div>
            <nav id="portal-navigation" aria-label="Main navigation" style={{ display: 'flex', flexDirection: 'column', gap: '2px' }}>
              {navItems.map((item) => {
                const Icon = item.icon;
                const isActive = location.pathname === item.path;

                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    onClick={() => setMenuLocation(null)}
                    aria-current={isActive ? 'page' : undefined}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: '0.65rem 1.25rem',
                      fontSize: '0.85rem',
                      fontWeight: isActive ? 600 : 500,
                      color: isActive ? '#1d4ed8' : '#334155',
                      backgroundColor: isActive ? '#eff6ff' : 'transparent',
                      borderLeft: isActive ? '4px solid #1d4ed8' : '4px solid transparent',
                      textDecoration: 'none',
                      transition: 'all 0.15s ease'
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                      <Icon size={18} style={{ color: isActive ? '#1d4ed8' : '#64748b' }} />
                      <span>{item.label}</span>
                    </div>
                    {item.badge > 0 && (
                      <span
                        style={{
                          backgroundColor: '#ef4444',
                          color: '#fff',
                          fontSize: '0.65rem',
                          padding: '2px 6px',
                          borderRadius: '9999px',
                          fontWeight: 700
                        }}
                      >
                        {item.badge}
                      </span>
                    )}
                  </Link>
                );
              })}
            </nav>
          </div>

          {/* Institutional Footer Widget */}
          <div style={{ padding: '1rem 1.25rem', borderTop: '1px solid #e2e8f0', fontSize: '0.75rem', color: '#64748b' }}>
            <div style={{ fontWeight: 600, color: '#0f172a' }}>LabTrack Portal v2.4</div>
            <SupportContacts />
          </div>
        </aside>

        {/* MAIN CONTENT AREA */}
        <main className="portal-main-content" style={{ flex: 1, padding: '1.5rem 2rem', backgroundColor: '#f8fafc' }}>
          <Breadcrumb />
          {children}
        </main>
      </div>
    </div>
  );
};
