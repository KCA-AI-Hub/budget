/**
 * Chart Visualization Components (T068)
 *
 * Reusable chart components for financial data visualization.
 * Includes various chart types with responsive design and accessibility.
 */
import React, { useState, useEffect } from 'react';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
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
import { TrendingUp, TrendingDown, BarChart3, PieChart as PieChartIcon } from 'lucide-react';

// Chart color palette
const CHART_COLORS = {
  primary: '#8884d8',
  success: '#82ca9d',
  warning: '#ffc658',
  danger: '#ff7c7c',
  info: '#8dd1e1',
  secondary: '#d084d8',
  dark: '#374151',
  light: '#f3f4f6'
};

const PALETTE = [
  CHART_COLORS.primary,
  CHART_COLORS.success,
  CHART_COLORS.warning,
  CHART_COLORS.danger,
  CHART_COLORS.info,
  CHART_COLORS.secondary
];

// Utility functions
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

// Custom Tooltip Component
const CustomTooltip = ({ active, payload, label, formatter }) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-white p-3 border border-gray-200 rounded-lg shadow-lg">
        <p className="font-medium text-gray-900">{label}</p>
        {payload.map((entry, index) => (
          <p key={index} style={{ color: entry.color }} className="text-sm">
            {entry.name}: {formatter ? formatter(entry.value) : entry.value}
          </p>
        ))}
      </div>
    );
  }
  return null;
};

// Revenue/Expense Trend Chart
export const RevenueTrendChart = ({ data, height = 400, className = '' }) => {
  if (!data || data.length === 0) {
    return (
      <Card className={className}>
        <CardHeader>
          <CardTitle>수익/비용 추이</CardTitle>
        </CardHeader>
        <CardContent>
          <Alert>
            <AlertDescription>표시할 데이터가 없습니다.</AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className={className}>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <TrendingUp className="h-5 w-5" />
          수익/비용 추이
        </CardTitle>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={height}>
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis
              dataKey="period"
              tick={{ fontSize: 12 }}
              tickLine={{ stroke: '#9ca3af' }}
            />
            <YAxis
              tickFormatter={formatCurrency}
              tick={{ fontSize: 12 }}
              tickLine={{ stroke: '#9ca3af' }}
            />
            <Tooltip
              content={<CustomTooltip formatter={formatCurrency} />}
            />
            <Legend />
            <Line
              type="monotone"
              dataKey="revenue"
              stroke={CHART_COLORS.success}
              strokeWidth={3}
              name="수익"
              dot={{ fill: CHART_COLORS.success, strokeWidth: 2, r: 4 }}
              activeDot={{ r: 6, stroke: CHART_COLORS.success, strokeWidth: 2 }}
            />
            <Line
              type="monotone"
              dataKey="expense"
              stroke={CHART_COLORS.danger}
              strokeWidth={3}
              name="비용"
              dot={{ fill: CHART_COLORS.danger, strokeWidth: 2, r: 4 }}
              activeDot={{ r: 6, stroke: CHART_COLORS.danger, strokeWidth: 2 }}
            />
            <Line
              type="monotone"
              dataKey="profit"
              stroke={CHART_COLORS.primary}
              strokeWidth={3}
              name="순이익"
              dot={{ fill: CHART_COLORS.primary, strokeWidth: 2, r: 4 }}
              activeDot={{ r: 6, stroke: CHART_COLORS.primary, strokeWidth: 2 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
};

// Business Area Performance Chart
export const BusinessAreaChart = ({ data, height = 400, className = '' }) => {
  if (!data || data.length === 0) {
    return (
      <Card className={className}>
        <CardHeader>
          <CardTitle>사업영역별 성과</CardTitle>
        </CardHeader>
        <CardContent>
          <Alert>
            <AlertDescription>표시할 데이터가 없습니다.</AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className={className}>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <BarChart3 className="h-5 w-5" />
          사업영역별 성과
        </CardTitle>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={height}>
          <BarChart data={data} margin={{ bottom: 80 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis
              dataKey="name"
              angle={-45}
              textAnchor="end"
              height={80}
              tick={{ fontSize: 11 }}
              interval={0}
            />
            <YAxis
              tickFormatter={formatCurrency}
              tick={{ fontSize: 12 }}
            />
            <Tooltip
              content={<CustomTooltip formatter={formatCurrency} />}
            />
            <Legend />
            <Bar
              dataKey="revenue"
              fill={CHART_COLORS.success}
              name="수익"
              radius={[2, 2, 0, 0]}
            />
            <Bar
              dataKey="expense"
              fill={CHART_COLORS.danger}
              name="비용"
              radius={[2, 2, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
};

// Profit Margin Pie Chart
export const ProfitMarginChart = ({ data, height = 400, className = '' }) => {
  if (!data || data.length === 0) {
    return (
      <Card className={className}>
        <CardHeader>
          <CardTitle>수익률 분포</CardTitle>
        </CardHeader>
        <CardContent>
          <Alert>
            <AlertDescription>표시할 데이터가 없습니다.</AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    );
  }

  // Filter out negative or zero margins for pie chart
  const validData = data.filter(item => item.profitMargin > 0);

  return (
    <Card className={className}>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <PieChartIcon className="h-5 w-5" />
          수익률 분포
        </CardTitle>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={height}>
          <PieChart>
            <Pie
              data={validData}
              cx="50%"
              cy="50%"
              outerRadius={Math.min(height * 0.3, 120)}
              dataKey="profitMargin"
              nameKey="name"
              label={({ name, profitMargin }) => `${name}: ${profitMargin.toFixed(1)}%`}
              labelLine={false}
            >
              {validData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={PALETTE[index % PALETTE.length]} />
              ))}
            </Pie>
            <Tooltip formatter={(value) => `${value.toFixed(1)}%`} />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
};

// Monthly Comparison Chart
export const MonthlyComparisonChart = ({ data, height = 400, className = '' }) => {
  const [comparisonType, setComparisonType] = useState('revenue');

  if (!data || data.length === 0) {
    return (
      <Card className={className}>
        <CardHeader>
          <CardTitle>월별 비교</CardTitle>
        </CardHeader>
        <CardContent>
          <Alert>
            <AlertDescription>표시할 데이터가 없습니다.</AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    );
  }

  const chartData = data.map(item => ({
    month: item.month,
    current: item[comparisonType] || 0,
    previous: item[`previous_${comparisonType}`] || 0,
  }));

  return (
    <Card className={className}>
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <span>월별 비교</span>
          <Select value={comparisonType} onValueChange={setComparisonType}>
            <SelectTrigger className="w-32">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="revenue">수익</SelectItem>
              <SelectItem value="expense">비용</SelectItem>
              <SelectItem value="profit">순이익</SelectItem>
            </SelectContent>
          </Select>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={height}>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="month" tick={{ fontSize: 12 }} />
            <YAxis tickFormatter={formatCurrency} tick={{ fontSize: 12 }} />
            <Tooltip content={<CustomTooltip formatter={formatCurrency} />} />
            <Legend />
            <Bar
              dataKey="current"
              fill={CHART_COLORS.primary}
              name="올해"
              radius={[2, 2, 0, 0]}
            />
            <Bar
              dataKey="previous"
              fill={CHART_COLORS.light}
              name="작년"
              radius={[2, 2, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
};

// Growth Rate Chart
export const GrowthRateChart = ({ data, height = 300, className = '' }) => {
  if (!data || data.length === 0) {
    return (
      <Card className={className}>
        <CardHeader>
          <CardTitle>성장률 추이</CardTitle>
        </CardHeader>
        <CardContent>
          <Alert>
            <AlertDescription>표시할 데이터가 없습니다.</AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className={className}>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <TrendingUp className="h-5 w-5" />
          성장률 추이
        </CardTitle>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={height}>
          <AreaChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="period" tick={{ fontSize: 12 }} />
            <YAxis
              tickFormatter={(value) => `${value}%`}
              tick={{ fontSize: 12 }}
            />
            <Tooltip
              formatter={(value) => [`${value.toFixed(1)}%`, '']}
              labelFormatter={(label) => `기간: ${label}`}
            />
            <Area
              type="monotone"
              dataKey="growthRate"
              stroke={CHART_COLORS.success}
              fill={CHART_COLORS.success}
              fillOpacity={0.3}
              strokeWidth={2}
            />
          </AreaChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
};

// Loading Skeleton for Charts
export const ChartSkeleton = ({ height = 400, className = '' }) => (
  <Card className={className}>
    <CardHeader>
      <Skeleton className="h-6 w-48" />
    </CardHeader>
    <CardContent>
      <Skeleton className={`w-full h-[${height}px]`} />
    </CardContent>
  </Card>
);

// Chart Container with Error Boundary
export const ChartContainer = ({
  children,
  loading = false,
  error = null,
  height = 400,
  className = ''
}) => {
  if (loading) {
    return <ChartSkeleton height={height} className={className} />;
  }

  if (error) {
    return (
      <Card className={className}>
        <CardContent className="flex items-center justify-center" style={{ height }}>
          <Alert variant="destructive">
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    );
  }

  return children;
};

// Export all components
export default {
  RevenueTrendChart,
  BusinessAreaChart,
  ProfitMarginChart,
  MonthlyComparisonChart,
  GrowthRateChart,
  ChartSkeleton,
  ChartContainer,
  formatCurrency,
  formatPercentage,
  CHART_COLORS,
  PALETTE
};