// 토스뱅크 스타일 예산관리 시스템 JavaScript
document.addEventListener('DOMContentLoaded', function() {
    console.log('예산관리 시스템이 로드되었습니다.');
    
    // 네비게이션 활성화 설정
    setupNavigation();
    
    // 차트 초기화
    initializeCharts();
    
    // 차트 기간 변경 이벤트
    setupChartControls();
    
    // 페이지 로드 애니메이션
    setupPageAnimations();
    
    // 파일 업로드 이벤트 설정
    setupFileUpload();
    
    // 초기 데이터 로드
    loadInitialData();
});

// 전역 변수
let businessData = {};
let uploadedFile = null;
let previewData = [];

// 네비게이션 설정
function setupNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            // 모든 링크에서 active 클래스 제거
            navLinks.forEach(l => l.classList.remove('active'));
            
            // 클릭된 링크에 active 클래스 추가
            this.classList.add('active');
            
            const targetId = this.getAttribute('href');
            const targetSection = document.querySelector(targetId);
            
            if (targetSection) {
                targetSection.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// 파일 업로드 설정
function setupFileUpload() {
    const fileInput = document.getElementById('excel-file');
    const uploadArea = document.getElementById('file-upload-area');
    
    // 파일 선택 이벤트
    fileInput.addEventListener('change', handleFileSelect);
    
    // 드래그 앤 드롭 이벤트
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
    
    // 클릭으로 파일 선택
    uploadArea.addEventListener('click', () => fileInput.click());
}

// 드래그 오버 이벤트
function handleDragOver(e) {
    e.preventDefault();
    e.currentTarget.classList.add('dragover');
}

// 드래그 리브 이벤트
function handleDragLeave(e) {
    e.currentTarget.classList.remove('dragover');
}

// 드롭 이벤트
function handleDrop(e) {
    e.preventDefault();
    e.currentTarget.classList.remove('dragover');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

// 파일 선택 이벤트
function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        handleFile(file);
    }
}

// 파일 처리
function handleFile(file) {
    if (!file.name.match(/\.(xlsx|xls)$/)) {
        alert('엑셀 파일(.xlsx, .xls)만 업로드 가능합니다.');
        return;
    }
    
    uploadedFile = file;
    showFileInfo(file);
    document.getElementById('process-excel').disabled = false;
}

// 파일 정보 표시
function showFileInfo(file) {
    const fileInfo = document.getElementById('file-info');
    const fileName = document.getElementById('file-name');
    const fileSize = document.getElementById('file-size');
    const uploadTime = document.getElementById('upload-time');
    
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    uploadTime.textContent = new Date().toLocaleString('ko-KR');
    
    fileInfo.style.display = 'block';
}

// 파일 크기 포맷팅
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// 엑셀 파일 처리
function processExcelFile() {
    if (!uploadedFile) return;
    
    const reader = new FileReader();
    reader.onload = function(e) {
        try {
            const data = new Uint8Array(e.target.result);
            const workbook = XLSX.read(data, { type: 'array' });
            const firstSheetName = workbook.SheetNames[0];
            const worksheet = workbook.Sheets[firstSheetName];
            const jsonData = XLSX.utils.sheet_to_json(worksheet, { header: 1 });
            
            processExcelData(jsonData);
        } catch (error) {
            console.error('엑셀 파일 처리 오류:', error);
            alert('엑셀 파일 처리 중 오류가 발생했습니다. 파일 형식을 확인해주세요.');
        }
    };
    
    reader.readAsArrayBuffer(uploadedFile);
}

// 엑셀 데이터 처리
function processExcelData(jsonData) {
    if (jsonData.length < 2) {
        alert('데이터가 충분하지 않습니다. 헤더와 데이터 행이 필요합니다.');
        return;
    }
    
    const headers = jsonData[0];
    const dataRows = jsonData.slice(1);
    
    // 데이터 검증 및 변환
    previewData = [];
    
    dataRows.forEach((row, index) => {
        if (row.length >= 4) {
            const year = parseInt(row[0]) || new Date().getFullYear();
            const business = row[1] || `사업${index + 1}`;
            const revenue = parseFloat(row[2]) || 0;
            const expense = parseFloat(row[3]) || 0;
            
            if (revenue > 0 || expense > 0) {
                previewData.push({
                    year: year,
                    business: business,
                    revenue: revenue,
                    expense: expense,
                    profit: revenue - expense,
                    margin: revenue > 0 ? ((revenue - expense) / revenue * 100).toFixed(1) : 0
                });
            }
        }
    });
    
    if (previewData.length > 0) {
        showDataPreview();
    } else {
        alert('유효한 데이터를 찾을 수 없습니다. 파일 형식을 확인해주세요.');
    }
}

// 데이터 미리보기 표시
function showDataPreview() {
    const previewSection = document.getElementById('data-preview');
    const previewTableBody = document.getElementById('preview-table-body');
    
    // 테이블 데이터 생성
    previewTableBody.innerHTML = '';
    previewData.forEach(item => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${item.year}</td>
            <td>${item.business}</td>
            <td>${item.revenue.toLocaleString()}</td>
            <td>${item.expense.toLocaleString()}</td>
            <td class="${item.profit >= 0 ? 'positive' : 'negative'}">${item.profit >= 0 ? '+' : ''}${item.profit.toLocaleString()}</td>
            <td class="${item.margin >= 0 ? 'positive' : 'negative'}">${item.margin >= 0 ? '+' : ''}${item.margin}%</td>
        `;
        previewTableBody.appendChild(row);
    });
    
    previewSection.style.display = 'block';
}

// 데이터 확정 및 분석
function confirmDataImport() {
    if (previewData.length === 0) return;
    
    // 데이터를 businessData에 저장
    previewData.forEach(item => {
        if (!businessData[item.year]) {
            businessData[item.year] = {};
        }
        businessData[item.year][item.business] = {
            revenue: item.revenue,
            expense: item.expense,
            profit: item.profit,
            margin: item.margin
        };
    });
    
    // 대시보드 업데이트
    updateDashboard();
    
    // 차트 업데이트
    updateCharts();
    
    // 성공 메시지
    alert('데이터가 성공적으로 임포트되었습니다!');
    
    // 미리보기 섹션 숨기기
    document.getElementById('data-preview').style.display = 'none';
    
    // 파일 정보 초기화
    clearExcelData();
}

// 대시보드 업데이트
function updateDashboard() {
    const currentYear = new Date().getFullYear();
    const yearData = businessData[currentYear];
    
    if (!yearData) return;
    
    let totalRevenue = 0;
    let totalExpense = 0;
    
    Object.values(yearData).forEach(business => {
        totalRevenue += business.revenue;
        totalExpense += business.expense;
    });
    
    const netProfit = totalRevenue - totalExpense;
    const profitMargin = totalRevenue > 0 ? (netProfit / totalRevenue * 100) : 0;
    
    // 요약 카드 업데이트
    document.getElementById('total-revenue').textContent = `₩${(totalRevenue / 100).toFixed(1)}억`;
    document.getElementById('total-expense').textContent = `₩${(totalExpense / 100).toFixed(1)}억`;
    document.getElementById('net-profit').textContent = `₩${(netProfit / 100).toFixed(1)}억`;
    document.getElementById('profit-margin').textContent = `${profitMargin.toFixed(1)}%`;
    
    // 비즈니스 테이블 업데이트
    updateBusinessTable(yearData);
}

// 비즈니스 테이블 업데이트
function updateBusinessTable(yearData) {
    const tableBody = document.getElementById('business-table-body');
    tableBody.innerHTML = '';
    
    Object.entries(yearData).forEach(([business, data]) => {
        const row = document.createElement('tr');
        const statusClass = getStatusClass(data.margin);
        
        row.innerHTML = `
            <td><strong>${business}</strong></td>
            <td>${(data.revenue / 100).toFixed(1)}</td>
            <td>${(data.expense / 100).toFixed(1)}</td>
            <td class="${data.profit >= 0 ? 'positive' : 'negative'}">${data.profit >= 0 ? '+' : ''}${(data.profit / 100).toFixed(1)}</td>
            <td class="${data.margin >= 0 ? 'positive' : 'negative'}">${data.margin >= 0 ? '+' : ''}${data.margin}%</td>
            <td class="positive">+15.2%</td>
            <td><span class="status-badge ${statusClass}">${getStatusText(data.margin)}</span></td>
        `;
        
        tableBody.appendChild(row);
    });
}

// 상태 클래스 반환
function getStatusClass(margin) {
    if (margin >= 40) return 'status-explosive';
    if (margin >= 25) return 'status-growth';
    if (margin >= 15) return 'status-stable';
    if (margin >= 0) return 'status-growth';
    return 'status-decline';
}

// 상태 텍스트 반환
function getStatusText(margin) {
    if (margin >= 40) return '급성장';
    if (margin >= 25) return '성장';
    if (margin >= 15) return '안정';
    if (margin >= 0) return '성장';
    return '감소';
}

// 차트 업데이트
function updateCharts() {
    // 기존 차트 제거
    if (window.revenueExpenseChart) {
        window.revenueExpenseChart.destroy();
    }
    if (window.revenuePieChart) {
        window.revenuePieChart.destroy();
    }
    
    // 새로운 차트 생성
    createRevenueExpenseChart();
    createRevenuePieChart();
}

// 수동 데이터 저장
function saveManualData() {
    const year = document.getElementById('analysis-year').value;
    const data = {
        'AI 기술': {
            revenue: parseFloat(document.getElementById('ai-revenue').value) || 0,
            expense: parseFloat(document.getElementById('ai-expense').value) || 0
        },
        '클라우드 서비스': {
            revenue: parseFloat(document.getElementById('cloud-revenue').value) || 0,
            expense: parseFloat(document.getElementById('cloud-expense').value) || 0
        },
        '데이터 분석': {
            revenue: parseFloat(document.getElementById('data-revenue').value) || 0,
            expense: parseFloat(document.getElementById('data-expense').value) || 0
        },
        '보안 솔루션': {
            revenue: parseFloat(document.getElementById('security-revenue').value) || 0,
            expense: parseFloat(document.getElementById('security-expense').value) || 0
        },
        '기타 사업': {
            revenue: parseFloat(document.getElementById('other-revenue').value) || 0,
            expense: parseFloat(document.getElementById('other-expense').value) || 0
        }
    };
    
    // 수익률과 순이익 계산
    Object.keys(data).forEach(business => {
        const businessData = data[business];
        businessData.profit = businessData.revenue - businessData.expense;
        businessData.margin = businessData.revenue > 0 ? 
            (businessData.profit / businessData.revenue * 100) : 0;
    });
    
    // businessData에 저장
    if (!businessData[year]) {
        businessData[year] = {};
    }
    businessData[year] = data;
    
    // 대시보드 업데이트
    updateDashboard();
    
    // 차트 업데이트
    updateCharts();
    
    alert('데이터가 성공적으로 저장되었습니다!');
}

// 수동 데이터 초기화
function clearManualData() {
    const inputs = [
        'ai-revenue', 'ai-expense',
        'cloud-revenue', 'cloud-expense',
        'data-revenue', 'data-expense',
        'security-revenue', 'security-expense',
        'other-revenue', 'other-expense'
    ];
    
    inputs.forEach(id => {
        document.getElementById(id).value = '';
    });
}

// 엑셀 데이터 초기화
function clearExcelData() {
    uploadedFile = null;
    previewData = [];
    
    document.getElementById('excel-file').value = '';
    document.getElementById('file-info').style.display = 'none';
    document.getElementById('process-excel').disabled = true;
    document.getElementById('data-preview').style.display = 'none';
}

// 엑셀 템플릿 다운로드
function downloadExcelTemplate() {
    const templateData = [
        ['연도', '사업명', '수익(억원)', '지출(억원)'],
        [2024, 'AI 기술', 996, 598],
        [2024, '클라우드 서비스', 712, 481],
        [2024, '데이터 분석', 569, 385],
        [2024, '보안 솔루션', 427, 298],
        [2024, '기타 사업', 133, 161],
        [2023, 'AI 기술', 865, 520],
        [2023, '클라우드 서비스', 631, 425],
        [2023, '데이터 분석', 491, 334],
        [2023, '보안 솔루션', 350, 258],
        [2023, '기타 사업', 123, 148]
    ];
    
    const ws = XLSX.utils.aoa_to_sheet(templateData);
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, ws, '예산데이터');
    
    XLSX.writeFile(wb, '예산관리_템플릿.xlsx');
}

// 데이터 미리보기 편집
function editPreviewData() {
    // 간단한 편집 모드 (실제로는 모달이나 인라인 편집 구현)
    alert('데이터 편집 기능은 향후 업데이트 예정입니다.');
}

// 데이터 새로고침
function refreshData() {
    // 현재 데이터로 차트와 테이블 새로고침
    updateDashboard();
    updateCharts();
    alert('데이터가 새로고침되었습니다!');
}

// 초기 데이터 로드
function loadInitialData() {
    // 기본 데이터 설정
    businessData = {
        2024: {
            'AI 기술': { revenue: 99600, expense: 59800, profit: 39800, margin: 40.0 },
            '클라우드 서비스': { revenue: 71200, expense: 48100, profit: 23100, margin: 32.4 },
            '데이터 분석': { revenue: 56900, expense: 38500, profit: 18400, margin: 32.3 },
            '보안 솔루션': { revenue: 42700, expense: 29800, profit: 12900, margin: 30.2 },
            '기타 사업': { revenue: 13300, expense: 16100, profit: -2800, margin: -21.1 }
        }
    };
    
    // 대시보드 초기화
    updateDashboard();
}

// 차트 초기화
function initializeCharts() {
    // 월별 수익/지출 추이 차트
    createRevenueExpenseChart();
    
    // 사업별 수익 비중 차트
    createRevenuePieChart();
    
    // 수익 성장률 분석 차트
    createRevenueGrowthChart();
    
    // 계절별 수익 패턴 차트
    createSeasonalRevenueChart();
    
    // 지출 카테고리별 분석 차트
    createExpenseCategoryChart();
    
    // 향후 예측 차트
    createForecastChart();
}

// 월별 수익/지출 추이 차트
function createRevenueExpenseChart() {
    const ctx = document.getElementById('revenueExpenseChart');
    if (!ctx) return;
    
    const months = ['1월', '2월', '3월', '4월', '5월', '6월', '7월', '8월', '9월', '10월', '11월', '12월'];
    const revenueData = [180, 195, 210, 225, 240, 255, 270, 285, 300, 315, 330, 345];
    const expenseData = [120, 130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230];
    
    window.revenueExpenseChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: months,
            datasets: [
                {
                    label: '수익',
                    data: revenueData,
                    borderColor: '#0064FF',
                    backgroundColor: 'rgba(0, 100, 255, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4
                },
                {
                    label: '지출',
                    data: expenseData,
                    borderColor: '#FF3B30',
                    backgroundColor: 'rgba(255, 59, 48, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        usePointStyle: true,
                        padding: 20,
                        font: {
                            size: 12,
                            weight: '500'
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    },
                    ticks: {
                        callback: function(value) {
                            return value + '억원';
                        }
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            },
            interaction: {
                intersect: false,
                mode: 'index'
            }
        }
    });
}

// 사업별 수익 비중 차트
function createRevenuePieChart() {
    const ctx = document.getElementById('revenuePieChart');
    if (!ctx) return;
    
    const businessData = {
        labels: ['AI 기술', '클라우드 서비스', '데이터 분석', '보안 솔루션', '기타'],
        datasets: [{
            data: [35, 25, 20, 15, 5],
            backgroundColor: [
                '#0064FF',
                '#00C851',
                '#FF9500',
                '#8A5CC4',
                '#FF3B30'
            ],
            borderWidth: 0,
            hoverOffset: 4
        }]
    };
    
    window.revenuePieChart = new Chart(ctx, {
        type: 'pie',
        data: businessData,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        usePointStyle: true,
                        padding: 20,
                        font: {
                            size: 12,
                            weight: '500'
                        }
                    }
                }
            }
        }
    });
}

// 수익 성장률 분석 차트
function createRevenueGrowthChart() {
    const ctx = document.getElementById('revenueGrowthChart');
    if (!ctx) return;
    
    const years = ['2020', '2021', '2022', '2023', '2024'];
    const growthRates = [8.5, 12.3, 15.7, 18.2, 22.1];
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: years,
            datasets: [{
                label: '연간 성장률 (%)',
                data: growthRates,
                backgroundColor: '#00C851',
                borderRadius: 8,
                borderSkipped: false
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    },
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// 계절별 수익 패턴 차트
function createSeasonalRevenueChart() {
    const ctx = document.getElementById('seasonalRevenueChart');
    if (!ctx) return;
    
    const quarters = ['Q1', 'Q2', 'Q3', 'Q4'];
    const revenueData = [585, 615, 645, 675];
    
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: quarters,
            datasets: [{
                data: revenueData,
                backgroundColor: [
                    '#0064FF',
                    '#00C851',
                    '#FF9500',
                    '#8A5CC4'
                ],
                borderWidth: 0,
                hoverOffset: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        usePointStyle: true,
                        padding: 20,
                        font: {
                            size: 12,
                            weight: '500'
                        }
                    }
                }
            }
        }
    });
}

// 지출 카테고리별 분석 차트
function createExpenseCategoryChart() {
    const ctx = document.getElementById('expenseCategoryChart');
    if (!ctx) return;
    
    const categories = ['인건비', '운영비', '투자비', '마케팅', '기타'];
    const expenseData = [28.5, 45.2, 26.3, 15.8, 12.2];
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: categories,
            datasets: [{
                label: '지출 비율 (%)',
                data: expenseData,
                backgroundColor: [
                    '#0064FF',
                    '#00C851',
                    '#FF9500',
                    '#8A5CC4',
                    '#FF3B30'
                ],
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    },
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                },
                y: {
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// 향후 예측 차트
function createForecastChart() {
    const ctx = document.getElementById('forecastChart');
    if (!ctx) return;
    
    const months = ['1월', '2월', '3월', '4월', '5월', '6월', '7월', '8월', '9월', '10월', '11월', '12월'];
    const actualRevenue = [345, 360, 375, 390, 405, 420, 435, 450, 465, 480, 495, 510];
    const forecastRevenue = [510, 525, 540, 555, 570, 585, 600, 615, 630, 645, 660, 675];
    const actualExpense = [230, 240, 250, 260, 270, 280, 290, 300, 310, 320, 330, 340];
    const forecastExpense = [340, 350, 360, 370, 380, 390, 400, 410, 420, 430, 440, 450];
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: months,
            datasets: [
                {
                    label: '실제 수익',
                    data: actualRevenue,
                    borderColor: '#0064FF',
                    backgroundColor: 'rgba(0, 100, 255, 0.1)',
                    borderWidth: 3,
                    fill: false,
                    tension: 0.4
                },
                {
                    label: '예측 수익',
                    data: forecastRevenue,
                    borderColor: '#0064FF',
                    backgroundColor: 'rgba(0, 100, 255, 0.05)',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    fill: false,
                    tension: 0.4
                },
                {
                    label: '실제 지출',
                    data: actualExpense,
                    borderColor: '#FF3B30',
                    backgroundColor: 'rgba(255, 59, 48, 0.1)',
                    borderWidth: 3,
                    fill: false,
                    tension: 0.4
                },
                {
                    label: '예측 지출',
                    data: forecastExpense,
                    borderColor: '#FF3B30',
                    backgroundColor: 'rgba(255, 59, 48, 0.05)',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    fill: false,
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        usePointStyle: true,
                        padding: 20,
                        font: {
                            size: 12,
                            weight: '500'
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    },
                    ticks: {
                        callback: function(value) {
                            return value + '억원';
                        }
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            },
            interaction: {
                intersect: false,
                mode: 'index'
            }
        }
    });
}

// 차트 뷰 토글
function toggleChartView(type) {
    if (!window.revenuePieChart) return;
    
    if (type === 'bar') {
        window.revenuePieChart.destroy();
        createRevenueBarChart();
    } else {
        if (window.revenueBarChart) {
            window.revenueBarChart.destroy();
        }
        createRevenuePieChart();
    }
}

// 수익 막대 차트 생성
function createRevenueBarChart() {
    const ctx = document.getElementById('revenuePieChart');
    if (!ctx) return;
    
    const businessData = {
        labels: ['AI 기술', '클라우드 서비스', '데이터 분석', '보안 솔루션', '기타'],
        datasets: [{
            label: '수익 (억원)',
            data: [996, 712, 569, 427, 133],
            backgroundColor: [
                '#0064FF',
                '#00C851',
                '#FF9500',
                '#8A5CC4',
                '#FF3B30'
            ],
            borderRadius: 8,
            borderSkipped: false
        }]
    };
    
    window.revenueBarChart = new Chart(ctx, {
        type: 'bar',
        data: businessData,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    },
                    ticks: {
                        callback: function(value) {
                            return value + '억원';
                        }
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// 차트 컨트롤 설정
function setupChartControls() {
    const periodSelect = document.getElementById('chart-period');
    if (periodSelect) {
        periodSelect.addEventListener('change', function() {
            updateChartPeriod(this.value);
        });
    }
}

// 차트 기간 업데이트
function updateChartPeriod(months) {
    console.log(`${months}개월 데이터로 차트 업데이트`);
    // 실제 구현에서는 서버에서 해당 기간 데이터를 가져와 차트를 업데이트
}

// 데이터 내보내기
function exportData() {
    const data = {
        timestamp: new Date().toISOString(),
        summary: {
            totalRevenue: 2847,
            totalExpense: 1923,
            netProfit: 924,
            profitMargin: 32.5
        },
        businessPerformance: [
            {
                name: 'AI 기술',
                revenue: 996,
                expense: 598,
                profit: 398,
                margin: 40.0
            },
            {
                name: '클라우드 서비스',
                revenue: 712,
                expense: 481,
                profit: 231,
                margin: 32.4
            }
        ]
    };
    
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `budget_report_${new Date().toISOString().split('T')[0]}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    // 사용자에게 알림
    alert('데이터가 성공적으로 내보내졌습니다.');
}

// 페이지 애니메이션 설정
function setupPageAnimations() {
    // 간단한 페이드인 효과
    const sections = document.querySelectorAll('.section');
    sections.forEach((section, index) => {
        section.style.opacity = '0';
        section.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            section.style.transition = 'all 0.6s ease-out';
            section.style.opacity = '1';
            section.style.transform = 'translateY(0)';
        }, index * 100);
    });
}

// 스크롤 이벤트
window.addEventListener('scroll', function() {
    const header = document.querySelector('.header');
    const scrollTop = window.pageYOffset;
    
    if (scrollTop > 100) {
        header.style.backgroundColor = 'rgba(255, 255, 255, 0.95)';
        header.style.backdropFilter = 'blur(10px)';
    } else {
        header.style.backgroundColor = 'var(--bg-primary)';
        header.style.backdropFilter = 'none';
    }
});

// 키보드 단축키
document.addEventListener('keydown', function(e) {
    // Ctrl + D: 대시보드로 이동
    if (e.ctrlKey && e.key === 'd') {
        e.preventDefault();
        document.querySelector('#dashboard').scrollIntoView({ behavior: 'smooth' });
    }
    
    // Ctrl + I: 데이터 입력으로 이동
    if (e.ctrlKey && e.key === 'i') {
        e.preventDefault();
        document.querySelector('#data-input').scrollIntoView({ behavior: 'smooth' });
    }
    
    // Ctrl + R: 수익 분석으로 이동
    if (e.ctrlKey && e.key === 'r') {
        e.preventDefault();
        document.querySelector('#revenue').scrollIntoView({ behavior: 'smooth' });
    }
    
    // Ctrl + E: 지출 분석으로 이동
    if (e.ctrlKey && e.key === 'e') {
        e.preventDefault();
        document.querySelector('#expense').scrollIntoView({ behavior: 'smooth' });
    }
    
    // Ctrl + F: 향후 예측으로 이동
    if (e.ctrlKey && e.key === 'f') {
        e.preventDefault();
        document.querySelector('#forecast').scrollIntoView({ behavior: 'smooth' });
    }
});

// 전역 함수로 노출
window.toggleChartView = toggleChartView;
window.exportData = exportData;
window.saveManualData = saveManualData;
window.clearManualData = clearManualData;
window.processExcelFile = processExcelFile;
window.clearExcelData = clearExcelData;
window.downloadExcelTemplate = downloadExcelTemplate;
window.confirmDataImport = confirmDataImport;
window.editPreviewData = editPreviewData;
window.refreshData = refreshData;

