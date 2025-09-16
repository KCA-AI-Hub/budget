/**
 * Analytics Component
 *
 * Advanced analytics dashboard with revenue analysis, expense analysis,
 * profitability metrics, trend analysis, and comparative reports.
 */
import React, { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  Button,
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
  Alert,
  AlertDescription,
  Badge,
  Skeleton,
} from './ui/index.jsx';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  AreaChart,
  Area,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ComposedChart,
} from 'recharts';
import {
  TrendingUp,
  TrendingDown,
  DollarSign,
  PieChart as PieChartIcon,
  BarChart3,
  Calendar,
  Download,
} from 'lucide-react';

const Analytics = () => {
  const [selectedYear, setSelectedYear] = useState(new Date().getFullYear());
  const [selectedBusinessArea, setSelectedBusinessArea] = useState('');
  const [compareYear1, setCompareYear1] = useState(new Date().getFullYear() - 1);
  const [compareYear2, setCompareYear2] = useState(new Date().getFullYear());
  const [trendStartYear, setTrendStartYear] = useState(new Date().getFullYear() - 4);
  const [trendEndYear, setTrendEndYear] = useState(new Date().getFullYear());

  const [revenueAnalysis, setRevenueAnalysis] = useState(null);
  const [expenseAnalysis, setExpenseAnalysis] = useState(null);
  const [profitabilityAnalysis, setProfitabilityAnalysis] = useState(null);
  const [trendAnalysis, setTrendAnalysis] = useState(null);
  const [comparativeAnalysis, setComparativeAnalysis] = useState(null);
  const [businessAreas, setBusinessAreas] = useState([]);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const colors = ['#8884d8', '#82ca9d', '#ffc658', '#ff7c7c', '#8dd1e1', '#d084d0'];

  useEffect(() => {
    loadBusinessAreas();
  }, []);

  useEffect(() => {
    loadAnalyticsData();
  }, [selectedYear, selectedBusinessArea]);

  const loadBusinessAreas = async () => {
    // Mock data - replace with actual API call
    const mockAreas = [
      { id: 1, name: 'ai_technology', display_name: 'AI 기술' },
      { id: 2, name: 'cloud_services', display_name: '클라우드 서비스' },
      { id: 3, name: 'data_analytics', display_name: '데이터 분석' },
      { id: 4, name: 'security_solutions', display_name: '보안 솔루션' },
      { id: 5, name: 'other_business', display_name: '기타 사업' },
    ];
    setBusinessAreas(mockAreas);
  };

  const loadAnalyticsData = async () => {
    setLoading(true);
    setError(null);

    try {
      await Promise.all([
        loadRevenueAnalysis(),
        loadExpenseAnalysis(),
        loadProfitabilityAnalysis(),
      ]);
    } catch (err) {
      setError('분석 데이터를 불러오는데 실패했습니다.');
      console.error('Analytics data loading error:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadRevenueAnalysis = async () => {
    const params = new URLSearchParams({ year: selectedYear });
    if (selectedBusinessArea) params.append('business_area_id', selectedBusinessArea);

    const response = await fetch(`/api/analytics/revenue?${params}`);
    const data = await response.json();

    if (data.success) {
      setRevenueAnalysis(data.data);
    }
  };

  const loadExpenseAnalysis = async () => {
    const params = new URLSearchParams({ year: selectedYear });
    if (selectedBusinessArea) params.append('business_area_id', selectedBusinessArea);

    const response = await fetch(`/api/analytics/expenses?${params}`);
    const data = await response.json();

    if (data.success) {
      setExpenseAnalysis(data.data);
    }
  };

  const loadProfitabilityAnalysis = async () => {
    const params = new URLSearchParams({ year: selectedYear });
    if (selectedBusinessArea) params.append('business_area_id', selectedBusinessArea);

    const response = await fetch(`/api/analytics/profitability?${params}`);
    const data = await response.json();

    if (data.success) {
      setProfitabilityAnalysis(data.data);
    }
  };

  const loadTrendAnalysis = async () => {
    const params = new URLSearchParams({
      start_year: trendStartYear,
      end_year: trendEndYear,
    });
    if (selectedBusinessArea) params.append('business_area_id', selectedBusinessArea);

    const response = await fetch(`/api/analytics/trends?${params}`);
    const data = await response.json();

    if (data.success) {
      setTrendAnalysis(data.data);
    }
  };

  const loadComparativeAnalysis = async () => {
    const params = new URLSearchParams({
      year1: compareYear1,
      year2: compareYear2,
    });
    if (selectedBusinessArea) params.append('business_area_id', selectedBusinessArea);

    const response = await fetch(`/api/analytics/compare?${params}`);
    const data = await response.json();

    if (data.success) {
      setComparativeAnalysis(data.data);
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
    for (let year = currentYear - 10; year <= currentYear + 1; year++) {
      years.push(year);
    }
    return years;
  };

  const getBusinessAreaName = (id) => {
    const area = businessAreas.find(area => area.id === parseInt(id));
    return area ? area.display_name : '전체';
  };

  if (loading) {
    return (
      <div className="space-y-6 p-6">
        <Skeleton className="h-8 w-48" />
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {[...Array(3)].map((_, i) => (
            <Skeleton key={i} className="h-10" />
          ))}
        </div>
        <Skeleton className="h-96" />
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
        <h1 className="text-3xl font-bold">고급 분석</h1>
        <Button variant="outline">
          <Download className="mr-2 h-4 w-4" />
          보고서 내보내기
        </Button>
      </div>

      {/* Filters */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <label className="block text-sm font-medium mb-2">분석 연도</label>
          <Select value={selectedYear.toString()} onValueChange={(value) => setSelectedYear(parseInt(value))}>
            <SelectTrigger>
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

        <div>
          <label className="block text-sm font-medium mb-2">사업영역</label>
          <Select value={selectedBusinessArea} onValueChange={setSelectedBusinessArea}>
            <SelectTrigger>
              <SelectValue placeholder="전체 사업영역" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="">전체 사업영역</SelectItem>
              {businessAreas.map((area) => (
                <SelectItem key={area.id} value={area.id.toString()}>
                  {area.display_name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div className="flex items-end">
          <Button onClick={loadAnalyticsData} className="w-full">
            분석 새로고침
          </Button>
        </div>
      </div>

      <Tabs defaultValue="revenue" className="w-full">
        <TabsList className="grid w-full grid-cols-5">
          <TabsTrigger value="revenue">수익 분석</TabsTrigger>
          <TabsTrigger value="expenses">비용 분석</TabsTrigger>
          <TabsTrigger value="profitability">수익성 분석</TabsTrigger>
          <TabsTrigger value="trends" onClick={loadTrendAnalysis}>트렌드 분석</TabsTrigger>
          <TabsTrigger value="comparison" onClick={loadComparativeAnalysis}>비교 분석</TabsTrigger>
        </TabsList>

        {/* Revenue Analysis */}
        <TabsContent value="revenue">
          {revenueAnalysis ? (
            <div className="space-y-6">
              {/* Revenue Summary Cards */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">총 수익</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">{formatCurrency(revenueAnalysis.total_revenue)}</div>
                    <p className="text-xs text-muted-foreground">
                      월평균: {formatCurrency(revenueAnalysis.average_monthly_revenue)}
                    </p>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">성장률</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className={`text-2xl font-bold ${revenueAnalysis.growth_metrics?.growth_rate >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {revenueAnalysis.growth_metrics ? formatPercentage(revenueAnalysis.growth_metrics.growth_rate) : 'N/A'}
                    </div>
                    <p className="text-xs text-muted-foreground">전년 대비</p>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">최고 실적 월</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-lg font-bold">
                      {revenueAnalysis.top_performing_periods?.[0]?.month_name || 'N/A'}
                    </div>
                    <p className="text-xs text-muted-foreground">
                      {revenueAnalysis.top_performing_periods?.[0] &&
                        formatCurrency(revenueAnalysis.top_performing_periods[0].amount)}
                    </p>
                  </CardContent>
                </Card>
              </div>

              {/* Monthly Revenue Chart */}
              <Card>
                <CardHeader>
                  <CardTitle>월별 수익 추이</CardTitle>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={400}>
                    <AreaChart data={revenueAnalysis.monthly_breakdown}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month_name" />
                      <YAxis tickFormatter={(value) => formatCurrency(value)} />
                      <Tooltip formatter={(value) => formatCurrency(value)} />
                      <Area
                        type="monotone"
                        dataKey="amount"
                        stroke="#82ca9d"
                        fill="#82ca9d"
                        fillOpacity={0.6}
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Business Area Revenue Distribution */}
              {revenueAnalysis.business_area_breakdown && (
                <Card>
                  <CardHeader>
                    <CardTitle>사업영역별 수익 분포</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                      <ResponsiveContainer width="100%" height={300}>
                        <PieChart>
                          <Pie
                            data={revenueAnalysis.business_area_breakdown}
                            cx="50%"
                            cy="50%"
                            outerRadius={80}
                            dataKey="amount"
                            nameKey="display_name"
                            label={({ display_name, amount }) => `${display_name}: ${formatCurrency(amount)}`}
                          >
                            {revenueAnalysis.business_area_breakdown.map((entry, index) => (
                              <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
                            ))}
                          </Pie>
                          <Tooltip formatter={(value) => formatCurrency(value)} />
                        </PieChart>
                      </ResponsiveContainer>

                      <div className="space-y-2">
                        {revenueAnalysis.business_area_breakdown.map((area, index) => (
                          <div key={area.business_area_id} className="flex items-center justify-between p-2 border rounded">
                            <div className="flex items-center space-x-2">
                              <div
                                className="w-4 h-4 rounded"
                                style={{ backgroundColor: colors[index % colors.length] }}
                              />
                              <span className="text-sm">{area.display_name}</span>
                            </div>
                            <div className="text-right">
                              <div className="text-sm font-medium">{formatCurrency(area.amount)}</div>
                              <div className="text-xs text-gray-500">{area.record_count}건</div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}
            </div>
          ) : (
            <Card>
              <CardContent className="text-center py-12">
                <p className="text-gray-500">수익 분석 데이터를 불러올 수 없습니다. 데이터를 먼저 입력해주세요.</p>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Expense Analysis */}
        <TabsContent value="expenses">
          {expenseAnalysis && (
            <div className="space-y-6">
              {/* Expense Summary Cards */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">총 비용</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">{formatCurrency(expenseAnalysis.total_expense)}</div>
                    <p className="text-xs text-muted-foreground">
                      월평균: {formatCurrency(expenseAnalysis.average_monthly_expense)}
                    </p>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">비용 효율성</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">
                      {expenseAnalysis.efficiency_metrics?.efficiency_ratio?.toFixed(2) || 'N/A'}
                    </div>
                    <p className="text-xs text-muted-foreground">수익 대비 효율성</p>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">비용 증가율</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className={`text-2xl font-bold ${expenseAnalysis.growth_metrics?.growth_rate <= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {expenseAnalysis.growth_metrics ? formatPercentage(expenseAnalysis.growth_metrics.growth_rate) : 'N/A'}
                    </div>
                    <p className="text-xs text-muted-foreground">전년 대비</p>
                  </CardContent>
                </Card>
              </div>

              {/* Monthly Expense Chart */}
              <Card>
                <CardHeader>
                  <CardTitle>월별 비용 추이</CardTitle>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={400}>
                    <BarChart data={expenseAnalysis.monthly_breakdown}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month_name" />
                      <YAxis tickFormatter={(value) => formatCurrency(value)} />
                      <Tooltip formatter={(value) => formatCurrency(value)} />
                      <Bar dataKey="amount" fill="#ff7c7c" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          )}
        </TabsContent>

        {/* Profitability Analysis */}
        <TabsContent value="profitability">
          {profitabilityAnalysis && (
            <div className="space-y-6">
              {/* Profitability Summary */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">총 수익</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-xl font-bold">{formatCurrency(profitabilityAnalysis.total_revenue)}</div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">총 비용</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-xl font-bold">{formatCurrency(profitabilityAnalysis.total_expense)}</div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">순이익</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className={`text-xl font-bold ${profitabilityAnalysis.net_profit >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {formatCurrency(profitabilityAnalysis.net_profit)}
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">수익률</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className={`text-xl font-bold ${profitabilityAnalysis.gross_margin >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {profitabilityAnalysis.gross_margin.toFixed(1)}%
                    </div>
                  </CardContent>
                </Card>
              </div>

              {/* Monthly Profitability */}
              <Card>
                <CardHeader>
                  <CardTitle>월별 수익성 추이</CardTitle>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={400}>
                    <ComposedChart data={profitabilityAnalysis.monthly_profitability}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month_name" />
                      <YAxis yAxisId="left" tickFormatter={(value) => formatCurrency(value)} />
                      <YAxis yAxisId="right" orientation="right" tickFormatter={(value) => `${value}%`} />
                      <Tooltip
                        formatter={(value, name) => {
                          if (name === 'profit_margin') return [`${value.toFixed(1)}%`, '수익률'];
                          return [formatCurrency(value), name];
                        }}
                      />
                      <Legend />
                      <Bar yAxisId="left" dataKey="revenue" fill="#82ca9d" name="수익" />
                      <Bar yAxisId="left" dataKey="expense" fill="#ff7c7c" name="비용" />
                      <Line yAxisId="right" type="monotone" dataKey="profit_margin" stroke="#8884d8" strokeWidth={3} name="수익률" />
                    </ComposedChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Business Area Profitability Comparison */}
              {profitabilityAnalysis.business_area_comparison && (
                <Card>
                  <CardHeader>
                    <CardTitle>사업영역별 수익성 비교</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ResponsiveContainer width="100%" height={400}>
                      <BarChart data={profitabilityAnalysis.business_area_comparison}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="display_name" angle={-45} textAnchor="end" height={80} />
                        <YAxis tickFormatter={(value) => `${value}%`} />
                        <Tooltip formatter={(value) => `${value.toFixed(1)}%`} />
                        <Bar dataKey="profit_margin" fill="#8884d8" />
                      </BarChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>
              )}
            </div>
          )}
        </TabsContent>

        {/* Trend Analysis */}
        <TabsContent value="trends">
          <div className="space-y-4 mb-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">시작 연도</label>
                <Select value={trendStartYear.toString()} onValueChange={(value) => setTrendStartYear(parseInt(value))}>
                  <SelectTrigger>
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

              <div>
                <label className="block text-sm font-medium mb-2">종료 연도</label>
                <Select value={trendEndYear.toString()} onValueChange={(value) => setTrendEndYear(parseInt(value))}>
                  <SelectTrigger>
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
            </div>

            <Button onClick={loadTrendAnalysis}>트렌드 분석 실행</Button>
          </div>

          {trendAnalysis && (
            <div className="space-y-6">
              {/* Trend Summary */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">평균 수익 성장률</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className={`text-2xl font-bold ${trendAnalysis.trend_statistics?.average_revenue_growth >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {trendAnalysis.trend_statistics ? formatPercentage(trendAnalysis.trend_statistics.average_revenue_growth) : 'N/A'}
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">평균 비용 증가율</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className={`text-2xl font-bold ${trendAnalysis.trend_statistics?.average_expense_growth <= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {trendAnalysis.trend_statistics ? formatPercentage(trendAnalysis.trend_statistics.average_expense_growth) : 'N/A'}
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">평균 순이익 성장률</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className={`text-2xl font-bold ${trendAnalysis.trend_statistics?.average_profit_growth >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {trendAnalysis.trend_statistics ? formatPercentage(trendAnalysis.trend_statistics.average_profit_growth) : 'N/A'}
                    </div>
                  </CardContent>
                </Card>
              </div>

              {/* Multi-Year Trend Chart */}
              <Card>
                <CardHeader>
                  <CardTitle>다년도 재무 트렌드</CardTitle>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={400}>
                    <LineChart data={trendAnalysis.yearly_data}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="year" />
                      <YAxis tickFormatter={(value) => formatCurrency(value)} />
                      <Tooltip formatter={(value, name) => [formatCurrency(value), name]} />
                      <Legend />
                      <Line type="monotone" dataKey="revenue" stroke="#82ca9d" strokeWidth={2} name="수익" />
                      <Line type="monotone" dataKey="expense" stroke="#ff7c7c" strokeWidth={2} name="비용" />
                      <Line type="monotone" dataKey="net_profit" stroke="#8884d8" strokeWidth={2} name="순이익" />
                    </LineChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Growth Rate Chart */}
              <Card>
                <CardHeader>
                  <CardTitle>연도별 성장률</CardTitle>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={400}>
                    <BarChart data={trendAnalysis.yearly_data.filter(d => d.revenue_growth !== undefined)}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="year" />
                      <YAxis tickFormatter={(value) => `${value}%`} />
                      <Tooltip formatter={(value) => `${value?.toFixed(1)}%`} />
                      <Legend />
                      <Bar dataKey="revenue_growth" fill="#82ca9d" name="수익 성장률" />
                      <Bar dataKey="expense_growth" fill="#ff7c7c" name="비용 증가율" />
                      <Bar dataKey="profit_growth" fill="#8884d8" name="순이익 성장률" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          )}
        </TabsContent>

        {/* Comparative Analysis */}
        <TabsContent value="comparison">
          <div className="space-y-4 mb-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">비교 연도 1</label>
                <Select value={compareYear1.toString()} onValueChange={(value) => setCompareYear1(parseInt(value))}>
                  <SelectTrigger>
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

              <div>
                <label className="block text-sm font-medium mb-2">비교 연도 2</label>
                <Select value={compareYear2.toString()} onValueChange={(value) => setCompareYear2(parseInt(value))}>
                  <SelectTrigger>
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
            </div>

            <Button onClick={loadComparativeAnalysis}>비교 분석 실행</Button>
          </div>

          {comparativeAnalysis && (
            <div className="space-y-6">
              {/* Comparison Summary */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">수익 변화</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className={`text-xl font-bold ${comparativeAnalysis.differences.revenue >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {formatCurrency(comparativeAnalysis.differences.revenue)}
                    </div>
                    <p className="text-xs text-muted-foreground">
                      {formatPercentage(comparativeAnalysis.growth_rates.revenue)}
                    </p>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">비용 변화</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className={`text-xl font-bold ${comparativeAnalysis.differences.expense <= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {formatCurrency(comparativeAnalysis.differences.expense)}
                    </div>
                    <p className="text-xs text-muted-foreground">
                      {formatPercentage(comparativeAnalysis.growth_rates.expense)}
                    </p>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">순이익 변화</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className={`text-xl font-bold ${comparativeAnalysis.differences.net_profit >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {formatCurrency(comparativeAnalysis.differences.net_profit)}
                    </div>
                    <p className="text-xs text-muted-foreground">
                      {formatPercentage(comparativeAnalysis.growth_rates.net_profit)}
                    </p>
                  </CardContent>
                </Card>
              </div>

              {/* Year Comparison Chart */}
              <Card>
                <CardHeader>
                  <CardTitle>{compareYear1}년 vs {compareYear2}년 비교</CardTitle>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={400}>
                    <BarChart
                      data={[
                        {
                          category: '수익',
                          [`${compareYear1}년`]: comparativeAnalysis.year1_data.revenue,
                          [`${compareYear2}년`]: comparativeAnalysis.year2_data.revenue,
                        },
                        {
                          category: '비용',
                          [`${compareYear1}년`]: comparativeAnalysis.year1_data.expense,
                          [`${compareYear2}년`]: comparativeAnalysis.year2_data.expense,
                        },
                        {
                          category: '순이익',
                          [`${compareYear1}년`]: comparativeAnalysis.year1_data.net_profit,
                          [`${compareYear2}년`]: comparativeAnalysis.year2_data.net_profit,
                        },
                      ]}
                    >
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="category" />
                      <YAxis tickFormatter={(value) => formatCurrency(value)} />
                      <Tooltip formatter={(value) => formatCurrency(value)} />
                      <Legend />
                      <Bar dataKey={`${compareYear1}년`} fill="#8884d8" />
                      <Bar dataKey={`${compareYear2}년`} fill="#82ca9d" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Monthly Comparison */}
              {comparativeAnalysis.monthly_comparison && (
                <Card>
                  <CardHeader>
                    <CardTitle>월별 비교</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ResponsiveContainer width="100%" height={400}>
                      <LineChart data={comparativeAnalysis.monthly_comparison}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="month_name" />
                        <YAxis tickFormatter={(value) => formatCurrency(value)} />
                        <Tooltip formatter={(value, name) => [formatCurrency(value), name]} />
                        <Legend />
                        <Line type="monotone" dataKey={`${compareYear1}_revenue`} stroke="#8884d8" name={`${compareYear1}년 수익`} />
                        <Line type="monotone" dataKey={`${compareYear2}_revenue`} stroke="#82ca9d" name={`${compareYear2}년 수익`} />
                      </LineChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>
              )}
            </div>
          )}
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default Analytics;