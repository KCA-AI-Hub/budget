import React from 'react';

const App = () => {
  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          예산 관리 시스템
        </h1>
        <p className="text-lg text-gray-600 mb-8">
          Budget Management System이 성공적으로 로드되었습니다!
        </p>
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold mb-4">시스템 상태</h2>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span>프론트엔드:</span>
              <span className="text-green-600">✅ 작동중</span>
            </div>
            <div className="flex justify-between">
              <span>백엔드:</span>
              <span className="text-green-600">✅ 작동중</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default App;