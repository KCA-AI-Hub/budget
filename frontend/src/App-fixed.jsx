import React, { useState } from 'react';

const App = () => {
  const [currentPage, setCurrentPage] = useState('welcome');

  const Welcome = () => (
    <div className="space-y-8 p-6">
      <div className="text-center space-y-4">
        <h1 className="text-4xl font-bold">예산 관리 시스템에 오신 것을 환영합니다</h1>
        <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
          효율적인 재무 관리와 데이터 분석으로 비즈니스 인사이트를 확보하세요.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg border shadow-sm p-6 text-center">
          <div className="text-blue-600 text-4xl mb-4">📊</div>
          <h3 className="text-lg font-semibold">데이터베이스</h3>
          <p className="text-sm text-gray-600">연결됨</p>
        </div>

        <div className="bg-white rounded-lg border shadow-sm p-6 text-center">
          <div className="text-green-600 text-4xl mb-4">📈</div>
          <h3 className="text-lg font-semibold">API 서비스</h3>
          <p className="text-sm text-gray-600">실행 중</p>
        </div>

        <div className="bg-white rounded-lg border shadow-sm p-6 text-center">
          <div className="text-purple-600 text-4xl mb-4">👤</div>
          <h3 className="text-lg font-semibold">활성 사용자</h3>
          <p className="text-sm text-gray-600">1명</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg border shadow-sm p-6">
          <h3 className="text-lg font-semibold mb-4">빠른 시작</h3>
          <div className="space-y-3">
            <button
              onClick={() => setCurrentPage('data-entry')}
              className="w-full text-left p-3 border rounded-md hover:bg-gray-50"
            >
              📊 새 데이터 입력
            </button>
            <button
              onClick={() => setCurrentPage('analytics')}
              className="w-full text-left p-3 border rounded-md hover:bg-gray-50"
            >
              📈 분석 보고서 보기
            </button>
            <button
              onClick={() => setCurrentPage('settings')}
              className="w-full text-left p-3 border rounded-md hover:bg-gray-50"
            >
              ⚙️ 시스템 설정
            </button>
          </div>
        </div>

        <div className="bg-white rounded-lg border shadow-sm p-6">
          <h3 className="text-lg font-semibold mb-4">시스템 정보</h3>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span>마지막 백업:</span>
              <span>{new Date().toLocaleString('ko-KR')}</span>
            </div>
            <div className="flex justify-between">
              <span>시스템 버전:</span>
              <span>1.0.0</span>
            </div>
            <div className="flex justify-between">
              <span>데이터베이스:</span>
              <span>SQLite</span>
            </div>
            <div className="flex justify-between">
              <span>업타임:</span>
              <span>24h 7m</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );

  const DataEntry = () => (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">데이터 입력</h1>
        <button
          onClick={() => setCurrentPage('welcome')}
          className="px-4 py-2 bg-gray-200 rounded-md hover:bg-gray-300"
        >
          ← 홈으로
        </button>
      </div>
      <div className="bg-white rounded-lg border shadow-sm p-6">
        <p className="text-gray-600">데이터 입력 기능이 여기에 구현됩니다.</p>
      </div>
    </div>
  );

  const Analytics = () => (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">분석 보고서</h1>
        <button
          onClick={() => setCurrentPage('welcome')}
          className="px-4 py-2 bg-gray-200 rounded-md hover:bg-gray-300"
        >
          ← 홈으로
        </button>
      </div>
      <div className="bg-white rounded-lg border shadow-sm p-6">
        <p className="text-gray-600">분석 차트와 보고서가 여기에 표시됩니다.</p>
      </div>
    </div>
  );

  const Settings = () => (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">시스템 설정</h1>
        <button
          onClick={() => setCurrentPage('welcome')}
          className="px-4 py-2 bg-gray-200 rounded-md hover:bg-gray-300"
        >
          ← 홈으로
        </button>
      </div>
      <div className="bg-white rounded-lg border shadow-sm p-6">
        <p className="text-gray-600">시스템 설정 옵션이 여기에 표시됩니다.</p>
      </div>
    </div>
  );

  const Header = () => (
    <header className="border-b bg-white shadow-sm">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex h-16 items-center justify-between">
          <div className="flex items-center space-x-4">
            <button
              onClick={() => setCurrentPage('welcome')}
              className="flex items-center space-x-2"
            >
              <span className="text-2xl">📊</span>
              <div>
                <h1 className="text-xl font-bold">예산 관리 시스템</h1>
                <p className="text-xs text-gray-500">Budget Management System</p>
              </div>
            </button>
          </div>

          <nav className="hidden md:flex md:space-x-8">
            <button
              onClick={() => setCurrentPage('welcome')}
              className={`px-3 py-2 rounded-md text-sm font-medium ${
                currentPage === 'welcome' ? 'bg-blue-100 text-blue-700' : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              🏠 대시보드
            </button>
            <button
              onClick={() => setCurrentPage('data-entry')}
              className={`px-3 py-2 rounded-md text-sm font-medium ${
                currentPage === 'data-entry' ? 'bg-blue-100 text-blue-700' : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              📊 데이터 입력
            </button>
            <button
              onClick={() => setCurrentPage('analytics')}
              className={`px-3 py-2 rounded-md text-sm font-medium ${
                currentPage === 'analytics' ? 'bg-blue-100 text-blue-700' : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              📈 분석
            </button>
            <button
              onClick={() => setCurrentPage('settings')}
              className={`px-3 py-2 rounded-md text-sm font-medium ${
                currentPage === 'settings' ? 'bg-blue-100 text-blue-700' : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              ⚙️ 설정
            </button>
          </nav>

          <div className="flex items-center space-x-4">
            <span className="text-sm text-gray-500">사용자</span>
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
          </div>
        </div>
      </div>
    </footer>
  );

  const renderCurrentPage = () => {
    switch (currentPage) {
      case 'data-entry':
        return <DataEntry />;
      case 'analytics':
        return <Analytics />;
      case 'settings':
        return <Settings />;
      default:
        return <Welcome />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      <Header />
      <main className="flex-1 container mx-auto px-4 sm:px-6 lg:px-8">
        {renderCurrentPage()}
      </main>
      <Footer />
    </div>
  );
};

export default App;