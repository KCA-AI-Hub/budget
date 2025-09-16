/**
 * Complete Budget Management System App
 * Integrates all implemented components with proper navigation
 */
import React, { useState, useEffect } from 'react';
import Dashboard from './components/Dashboard.jsx';
import DataEntry from './components/DataEntry.jsx';
import Analytics from './components/Analytics.jsx';
import Settings from './components/Settings.jsx';
import FileUpload from './components/FileUpload.jsx';

const App = () => {
  const [currentPage, setCurrentPage] = useState('dashboard');
  const [systemStatus, setSystemStatus] = useState(null);
  const [loading, setLoading] = useState(true);

  // Check system health on app load
  useEffect(() => {
    checkSystemHealth();
  }, []);

  const checkSystemHealth = async () => {
    try {
      const response = await fetch('/api/health');
      const data = await response.json();
      setSystemStatus(data);
      console.log('시스템 상태:', data);
    } catch (error) {
      console.error('백엔드 연결 실패:', error);
      setSystemStatus({ status: 'disconnected', error: error.message });
    } finally {
      setLoading(false);
    }
  };

  const handleFileUploadComplete = (result) => {
    console.log('파일 업로드 완료:', result);
    // Refresh dashboard data
    if (currentPage === 'dashboard') {
      window.location.reload(); // Simple refresh for now
    }
  };

  const Header = () => (
    <header className="border-b bg-white shadow-sm sticky top-0 z-50">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex h-16 items-center justify-between">
          {/* Logo and Title */}
          <div className="flex items-center space-x-4">
            <button
              onClick={() => setCurrentPage('dashboard')}
              className="flex items-center space-x-2 hover:opacity-80 transition-opacity"
            >
              <span className="text-2xl">📊</span>
              <div>
                <h1 className="text-xl font-bold text-gray-900">예산 관리 시스템</h1>
                <p className="text-xs text-gray-500">Budget Management System</p>
              </div>
            </button>
          </div>

          {/* Navigation */}
          <nav className="hidden md:flex md:space-x-1">
            <button
              onClick={() => setCurrentPage('dashboard')}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                currentPage === 'dashboard'
                  ? 'bg-blue-100 text-blue-700 border border-blue-200'
                  : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
              }`}
            >
              🏠 대시보드
            </button>
            <button
              onClick={() => setCurrentPage('data-entry')}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                currentPage === 'data-entry'
                  ? 'bg-green-100 text-green-700 border border-green-200'
                  : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
              }`}
            >
              ✏️ 데이터 입력
            </button>
            <button
              onClick={() => setCurrentPage('file-upload')}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                currentPage === 'file-upload'
                  ? 'bg-purple-100 text-purple-700 border border-purple-200'
                  : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
              }`}
            >
              📁 파일 업로드
            </button>
            <button
              onClick={() => setCurrentPage('analytics')}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                currentPage === 'analytics'
                  ? 'bg-orange-100 text-orange-700 border border-orange-200'
                  : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
              }`}
            >
              📈 분석
            </button>
            <button
              onClick={() => setCurrentPage('settings')}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                currentPage === 'settings'
                  ? 'bg-gray-100 text-gray-700 border border-gray-200'
                  : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
              }`}
            >
              ⚙️ 설정
            </button>
          </nav>

          {/* System Status */}
          <div className="flex items-center space-x-4">
            <div className="hidden sm:flex items-center space-x-2">
              <div className={`w-2 h-2 rounded-full ${
                systemStatus?.status === 'healthy' ? 'bg-green-500' :
                systemStatus?.status === 'degraded' ? 'bg-yellow-500' :
                'bg-red-500'
              }`}></div>
              <span className="text-sm text-gray-600">
                {systemStatus?.status === 'healthy' ? '정상' :
                 systemStatus?.status === 'degraded' ? '제한적' :
                 systemStatus?.status === 'disconnected' ? '연결 안됨' : '확인 중...'}
              </span>
            </div>
            <button
              onClick={checkSystemHealth}
              className="p-2 text-gray-400 hover:text-gray-600 transition-colors"
              title="시스템 상태 새로고침"
            >
              🔄
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Navigation */}
      <div className="md:hidden border-t bg-gray-50">
        <div className="container mx-auto px-4 py-2">
          <div className="flex space-x-1 overflow-x-auto">
            {[
              { id: 'dashboard', label: '🏠 대시보드', color: 'blue' },
              { id: 'data-entry', label: '✏️ 입력', color: 'green' },
              { id: 'file-upload', label: '📁 업로드', color: 'purple' },
              { id: 'analytics', label: '📈 분석', color: 'orange' },
              { id: 'settings', label: '⚙️ 설정', color: 'gray' }
            ].map((nav) => (
              <button
                key={nav.id}
                onClick={() => setCurrentPage(nav.id)}
                className={`px-3 py-2 rounded-md text-xs font-medium whitespace-nowrap transition-colors ${
                  currentPage === nav.id
                    ? `bg-${nav.color}-100 text-${nav.color}-700`
                    : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
                }`}
              >
                {nav.label}
              </button>
            ))}
          </div>
        </div>
      </div>
    </header>
  );

  const Footer = () => (
    <footer className="border-t bg-gray-50 mt-auto">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8 py-4">
        <div className="flex flex-col sm:flex-row justify-between items-center space-y-2 sm:space-y-0">
          <div className="text-sm text-gray-600">
            © 2024 예산 관리 시스템. All rights reserved.
          </div>
          <div className="flex items-center space-x-4 text-sm text-gray-600">
            <span>Version 1.0.0</span>
            {systemStatus?.version && (
              <span>Backend: {systemStatus.version}</span>
            )}
          </div>
        </div>
      </div>
    </footer>
  );

  const SystemAlert = () => {
    if (!systemStatus || systemStatus.status === 'healthy') return null;

    return (
      <div className={`border-l-4 p-4 ${
        systemStatus.status === 'degraded'
          ? 'bg-yellow-50 border-yellow-400'
          : 'bg-red-50 border-red-400'
      }`}>
        <div className="flex">
          <div className="flex-shrink-0">
            <span className="text-xl">
              {systemStatus.status === 'degraded' ? '⚠️' : '❌'}
            </span>
          </div>
          <div className="ml-3">
            <p className={`text-sm ${
              systemStatus.status === 'degraded' ? 'text-yellow-800' : 'text-red-800'
            }`}>
              {systemStatus.status === 'degraded'
                ? '시스템이 제한적으로 작동 중입니다. 일부 기능이 정상적으로 작동하지 않을 수 있습니다.'
                : '백엔드 서버에 연결할 수 없습니다. 네트워크 연결을 확인하거나 관리자에게 문의하세요.'
              }
            </p>
            {systemStatus.error && (
              <p className="text-xs mt-1 text-gray-600">
                오류: {systemStatus.error}
              </p>
            )}
          </div>
        </div>
      </div>
    );
  };

  const LoadingScreen = () => (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="text-center space-y-4">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
        <h2 className="text-xl font-semibold text-gray-900">시스템 로딩 중...</h2>
        <p className="text-gray-600">예산 관리 시스템을 초기화하고 있습니다.</p>
      </div>
    </div>
  );

  const renderCurrentPage = () => {
    switch (currentPage) {
      case 'dashboard':
        return <Dashboard />;
      case 'data-entry':
        return <DataEntry />;
      case 'file-upload':
        return (
          <div className="py-6">
            <h1 className="text-2xl font-bold mb-6">파일 업로드</h1>
            <FileUpload onUploadComplete={handleFileUploadComplete} />
          </div>
        );
      case 'analytics':
        return <Analytics />;
      case 'settings':
        return <Settings />;
      default:
        return <Dashboard />;
    }
  };

  if (loading) {
    return <LoadingScreen />;
  }

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      <Header />
      <SystemAlert />
      <main className="flex-1 container mx-auto px-4 sm:px-6 lg:px-8">
        {renderCurrentPage()}
      </main>
      <Footer />
    </div>
  );
};

export default App;