/**
 * Dashboard Component
 *
 * Main dashboard with financial summary, charts, and key metrics.
 * Provides overview of revenue, expenses, profit, and business area performance.
 */
import React, { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
  Alert,
  AlertDescription,
  Skeleton,
} from './ui/index.jsx';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { TrendingUp, TrendingDown, DollarSign, PieChart as PieChartIcon } from 'lucide-react';

const Dashboard = () => {
  const [dashboardData, setDashboardData] = useState(null);
  const [monthlyTrends, setMonthlyTrends] = useState(null);
  const [businessAreas, setBusinessAreas] = useState(null);
  const [forecastSummary, setForecastSummary] = useState(null);
  const [selectedYear, setSelectedYear] = useState(2024);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Color palette for charts
  const colors = ['#8884d8', '#82ca9d', '#ffc658', '#ff7c7c', '#8dd1e1'];

  useEffect(() => {
    loadDashboardData();
  }, [selectedYear]);

  const loadDashboardData = async () => {
    setLoading(true);
    setError(null);

    try {
      // 핵심 데이터 먼저 로드 (summary + monthly trends)
      await Promise.all([
        loadSummaryData(),
        loadMonthlyTrends()
      ]);

      // 부가 데이터는 별도로 로드 (실패해도 메인 기능은 동작)
      await loadBusinessAreaData();
      await loadForecastData();

    } catch (err) {
      setError(`대시보드 데이터 로딩 중 오류가 발생했습니다: ${err.message}`);
      console.error('Dashboard data loading error:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadSummaryData = async () => {
    const response = await fetch(`/api/dashboard/summary?year=${selectedYear}`);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    const data = await response.json();

    if (data.success) {
      // 백엔드 데이터 구조에 맞게 변환
      const transformedData = {
        total_revenue: data.data.total_revenue,
        total_expense: data.data.total_expenses,
        net_profit: data.data.net_profit,
        profit_margin: data.data.profit_margin,
        growth_metrics: {
          revenue_growth: data.data.yoy_revenue_growth || 0,
          expense_growth: data.data.yoy_expense_growth || 0,
          profit_growth: 0 // 계산 필요시 추가
        }
      };
      setDashboardData(transformedData);
    } else {
      throw new Error(data.error || '데이터를 불러올 수 없습니다');
    }
  };

  const loadMonthlyTrends = async () => {
    const response = await fetch(`/api/dashboard/charts/monthly-trends?year=${selectedYear}`);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    const data = await response.json();

    if (data.success && data.data) {
      // 백엔드 데이터 구조를 차트에 맞게 변환
      const revenueData = data.data.datasets[0].data;
      const expenseData = data.data.datasets[1].data;
      const labels = data.data.labels;

      const monthlyTrends = labels.map((label, index) => {
        const revenue = revenueData[index] || 0;
        const expense = expenseData[index] || 0;
        return {
          month_name: label,
          revenue: revenue,
          expense: expense,
          profit: revenue - expense
        };
      });

      setMonthlyTrends({ monthly_trends: monthlyTrends });
    } else {
      throw new Error(data.error || '월별 트렌드 데이터를 불러올 수 없습니다');
    }
  };

  const loadBusinessAreaData = async () => {
    try {
      // summary 데이터에서 business_areas 정보 가져오기
      const response = await fetch(`/api/dashboard/summary?year=${selectedYear}`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();

      if (data.success && data.data.business_areas) {
        // 백엔드 데이터 구조에 맞게 변환
        const businessAreasData = data.data.business_areas.map(area => ({
          name: area.name,
          display_name: area.name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
          total_revenue: area.revenue,
          total_expense: area.expenses,
          profit_margin: area.profit_margin
        }));

        setBusinessAreas({ business_areas: businessAreasData });
      } else {
        // 데이터가 없는 경우 빈 배열로 설정
        setBusinessAreas({ business_areas: [] });
      }
    } catch (error) {
      console.warn('사업영역 데이터 로딩 실패, 빈 데이터로 설정:', error.message);
      setBusinessAreas({ business_areas: [] });
    }
  };

  const loadForecastData = async () => {
    try {
      const response = await fetch('/api/dashboard/forecast-summary?months_ahead=6');
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();

      if (data.success) {
        setForecastSummary(data.data);
      } else {
        throw new Error(data.error || '예측 데이터를 불러올 수 없습니다');
      }
    } catch (error) {
      console.warn('예측 데이터 로딩 실패, 예측 섹션 숨김:', error.message);
      setForecastSummary(null);
    }
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('ko-KR', {
      style: 'currency',
      currency: 'KRW',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(amount);
  };

  const formatPercentage = (value) => {
    return `${value >= 0 ? '+' : ''}${value.toFixed(1)}%`;
  };

  const generateYearOptions = () => {
    const currentYear = new Date().getFullYear();
    const years = [];
    for (let year = currentYear - 5; year <= currentYear + 1; year++) {
      years.push(year);
    }
    return years;
  };

  if (loading) {
    return (
      <div className="space-y-6 p-6">
        <div className="flex justify-between items-center">
          <Skeleton className="h-8 w-48" />
          <Skeleton className="h-10 w-32" />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[...Array(4)].map((_, i) => (
            <Skeleton key={i} className="h-32" />
          ))}
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {[...Array(3)].map((_, i) => (
            <Skeleton key={i} className="h-96" />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <Alert className="m-6">
        <AlertDescription>{error}</AlertDescription>
      </Alert>
    );
  }

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold">대시보드</h1>
        <Select value={selectedYear.toString()} onValueChange={(value) => setSelectedYear(parseInt(value))}>
          <SelectTrigger className="w-32">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {generateYearOptions().map((year) => (
              <SelectItem key={year} value={year.toString()}>
                {year}년
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      {/* Summary Cards */}
      {dashboardData && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">총 수익</CardTitle>
              <DollarSign className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatCurrency(dashboardData.total_revenue)}</div>
              {dashboardData.growth_metrics && (
                <p className={`text-xs ${dashboardData.growth_metrics.revenue_growth >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                  {dashboardData.growth_metrics.revenue_growth >= 0 ? (
                    <TrendingUp className="inline h-3 w-3 mr-1" />
                  ) : (
                    <TrendingDown className="inline h-3 w-3 mr-1" />
                  )}
                  {formatPercentage(dashboardData.growth_metrics.revenue_growth)} 전년 대비
                </p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">총 비용</CardTitle>
              <PieChartIcon className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatCurrency(dashboardData.total_expense)}</div>
              {dashboardData.growth_metrics && (
                <p className={`text-xs ${dashboardData.growth_metrics.expense_growth <= 0 ? 'text-green-600' : 'text-red-600'}`}>
                  {dashboardData.growth_metrics.expense_growth >= 0 ? (
                    <TrendingUp className="inline h-3 w-3 mr-1" />
                  ) : (
                    <TrendingDown className="inline h-3 w-3 mr-1" />
                  )}
                  {formatPercentage(dashboardData.growth_metrics.expense_growth)} 전년 대비
                </p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">순이익</CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className={`text-2xl font-bold ${dashboardData.net_profit >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {formatCurrency(dashboardData.net_profit)}
              </div>
              {dashboardData.growth_metrics && (
                <p className={`text-xs ${dashboardData.growth_metrics.profit_growth >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                  {dashboardData.growth_metrics.profit_growth >= 0 ? (
                    <TrendingUp className="inline h-3 w-3 mr-1" />
                  ) : (
                    <TrendingDown className="inline h-3 w-3 mr-1" />
                  )}
                  {formatPercentage(dashboardData.growth_metrics.profit_growth)} 전년 대비
                </p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">수익률</CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className={`text-2xl font-bold ${dashboardData.profit_margin >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {dashboardData.profit_margin.toFixed(1)}%
              </div>
              <p className="text-xs text-muted-foreground">
                수익 대비 순이익률
              </p>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Monthly Trends Chart */}
        {monthlyTrends && (
          <Card className="col-span-1 lg:col-span-2">
            <CardHeader>
              <CardTitle>월별 수익/비용 추이</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={400}>
                <LineChart data={monthlyTrends.monthly_trends}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month_name" />
                  <YAxis tickFormatter={(value) => formatCurrency(value)} />
                  <Tooltip
                    formatter={(value, name) => [formatCurrency(value), name]}
                    labelFormatter={(label) => `${label}`}
                  />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="revenue"
                    stroke="#82ca9d"
                    strokeWidth={2}
                    name="수익"
                  />
                  <Line
                    type="monotone"
                    dataKey="expense"
                    stroke="#ff7c7c"
                    strokeWidth={2}
                    name="비용"
                  />
                  <Line
                    type="monotone"
                    dataKey="profit"
                    stroke="#8884d8"
                    strokeWidth={2}
                    name="순이익"
                  />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        )}

        {/* Business Area Performance */}
        {businessAreas && businessAreas.business_areas && businessAreas.business_areas.length > 0 ? (
          <Card>
            <CardHeader>
              <CardTitle>사업영역별 성과</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={businessAreas.business_areas}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis
                    dataKey="display_name"
                    angle={-45}
                    textAnchor="end"
                    height={80}
                  />
                  <YAxis tickFormatter={(value) => formatCurrency(value)} />
                  <Tooltip
                    formatter={(value, name) => [formatCurrency(value), name]}
                  />
                  <Legend />
                  <Bar dataKey="total_revenue" fill="#82ca9d" name="수익" />
                  <Bar dataKey="total_expense" fill="#ff7c7c" name="비용" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        ) : (
          <Card>
            <CardHeader>
              <CardTitle>사업영역별 성과</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-center h-48 text-gray-500">
                <p>사업영역 데이터를 불러올 수 없습니다.</p>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Profit Margin by Business Area */}
        {businessAreas && businessAreas.business_areas && businessAreas.business_areas.length > 0 ? (
          <Card>
            <CardHeader>
              <CardTitle>사업영역별 수익률</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={businessAreas.business_areas.filter(area => area.profit_margin > 0)}
                    cx="50%"
                    cy="50%"
                    outerRadius={80}
                    dataKey="profit_margin"
                    nameKey="display_name"
                    label={({ display_name, profit_margin }) => `${display_name}: ${profit_margin.toFixed(1)}%`}
                  >
                    {businessAreas.business_areas.filter(area => area.profit_margin > 0).map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value) => `${value.toFixed(1)}%`} />
                </PieChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        ) : (
          <Card>
            <CardHeader>
              <CardTitle>사업영역별 수익률</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-center h-48 text-gray-500">
                <p>수익률 데이터를 불러올 수 없습니다.</p>
              </div>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Forecast Summary */}
      {forecastSummary && (
        <Card>
          <CardHeader>
            <CardTitle>6개월 예측 요약</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="text-center">
                <p className="text-sm text-muted-foreground">예상 수익</p>
                <p className="text-lg font-semibold text-green-600">
                  {formatCurrency(forecastSummary.total_revenue_forecast)}
                </p>
              </div>
              <div className="text-center">
                <p className="text-sm text-muted-foreground">예상 비용</p>
                <p className="text-lg font-semibold text-red-600">
                  {formatCurrency(forecastSummary.total_expense_forecast)}
                </p>
              </div>
              <div className="text-center">
                <p className="text-sm text-muted-foreground">예상 순이익</p>
                <p className={`text-lg font-semibold ${forecastSummary.net_profit_forecast >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                  {formatCurrency(forecastSummary.net_profit_forecast)}
                </p>
              </div>
            </div>
            <div className="mt-4 text-center">
              <p className="text-xs text-muted-foreground">
                신뢰도: {(forecastSummary.confidence_level * 100).toFixed(1)}%
              </p>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default Dashboard;