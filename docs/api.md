# Budget Management System API Documentation

**Version**: 1.0.0
**Base URL**: `http://localhost:5000/api`
**Authentication**: None required

---

## Table of Contents

1. [Dashboard Endpoints](#dashboard-endpoints)
2. [Data Management Endpoints](#data-management-endpoints)
3. [Analytics Endpoints](#analytics-endpoints)
4. [Forecast Endpoints](#forecast-endpoints)
5. [Settings Endpoints](#settings-endpoints)
6. [Utility Endpoints](#utility-endpoints)
7. [Error Handling](#error-handling)
8. [Response Format](#response-format)

---

## Dashboard Endpoints

### GET /api/dashboard/summary

Get comprehensive dashboard summary for specified year.

**Query Parameters**:
- `year` (optional): Target year (defaults to current year)

**Response**:
```json
{
  "success": true,
  "data": {
    "year": 2024,
    "total_revenue": 1250000000,
    "total_expenses": 950000000,
    "net_profit": 300000000,
    "profit_margin": 24.0,
    "yoy_revenue_growth": 15.5,
    "yoy_expense_growth": 12.3,
    "revenue_trend": "up",
    "expense_trend": "up",
    "profit_trend": "up",
    "business_areas": [
      {
        "business_area_id": 1,
        "name": "AI 기술",
        "revenue": 450000000,
        "expenses": 320000000,
        "profit": 130000000,
        "profit_margin": 28.89
      }
    ],
    "last_updated": "2024-12-16T10:30:00"
  },
  "message": "Dashboard summary retrieved successfully",
  "timestamp": "2024-12-16T10:30:00Z",
  "version": "1.0.0"
}
```

### GET /api/dashboard/charts/monthly-trends

Get monthly revenue and expense trends for chart display.

**Query Parameters**:
- `year` (required): Target year for trends

**Response**:
```json
{
  "success": true,
  "data": {
    "chart_type": "line",
    "labels": ["2024-01", "2024-02", "2024-03"],
    "datasets": [
      {
        "label": "수익",
        "data": [100000000, 120000000, 110000000],
        "backgroundColor": "#3B82F6",
        "borderColor": "#1E40AF"
      },
      {
        "label": "지출",
        "data": [80000000, 90000000, 85000000],
        "backgroundColor": "#EF4444",
        "borderColor": "#DC2626"
      }
    ]
  }
}
```

### GET /api/dashboard/charts/business-distribution

Get business area revenue distribution for pie/bar charts.

**Query Parameters**:
- `chart_type` (required): "pie" or "bar"
- `year` (optional): Filter by specific year
- `metric` (optional): "revenue", "expenses", "profit" (default: revenue)

**Response**:
```json
{
  "success": true,
  "data": {
    "chart_type": "pie",
    "labels": ["AI 기술", "클라우드 서비스", "데이터 분석"],
    "datasets": [
      {
        "label": "사업별 수익 비중",
        "data": [450000000, 320000000, 280000000],
        "backgroundColor": ["#3B82F6", "#10B981", "#F59E0B"],
        "borderColor": "#FFFFFF"
      }
    ]
  },
  "message": "Business revenue distribution retrieved successfully",
  "timestamp": "2024-12-16T10:30:00Z",
  "version": "1.0.0"
}
```

### GET /api/dashboard/business-performance

Get comprehensive business area performance metrics.

**Query Parameters**:
- `year` (optional): Filter by specific year
- `period` (optional): "monthly" or "quarterly" (default: monthly)

**Response**:
```json
{
  "success": true,
  "data": {
    "year": 2024,
    "period_type": "monthly",
    "business_areas": [
      {
        "business_area_id": 1,
        "business_area_name": "AI 기술",
        "total_revenue": 450000000,
        "total_expenses": 320000000,
        "net_profit": 130000000,
        "profit_margin": 28.89,
        "period_breakdown": [
          {
            "period": "2024-01",
            "revenue": 40000000,
            "expenses": 28000000,
            "profit": 12000000
          }
        ]
      }
    ],
    "summary": {
      "total_areas": 5,
      "last_updated": "2024-12-16T10:30:00"
    }
  }
}
```

---

## Data Management Endpoints

### POST /api/data/manual

Add financial data manually.

**Request Body**:
```json
{
  "business_area_id": 1,
  "year": 2024,
  "month": 12,
  "record_type": "revenue",
  "amount": 50000000,
  "description": "Q4 AI 솔루션 매출",
  "tags": "AI, 솔루션, Q4"
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "record_id": 123,
    "message": "Financial record created successfully"
  }
}
```

### POST /api/data/upload

Upload Excel file for bulk data import.

**Request**: Multipart form data with file
- `file`: Excel file (.xlsx, .xls)
- `business_area_id` (optional): Default business area

**Response**:
```json
{
  "success": true,
  "data": {
    "upload_id": "uuid-123",
    "file_name": "financial_data.xlsx",
    "preview": {
      "total_rows": 150,
      "valid_rows": 147,
      "errors": [
        {
          "row": 5,
          "error": "Invalid amount format"
        }
      ]
    }
  }
}
```

### POST /api/data/upload/confirm

Confirm and process uploaded Excel data.

**Request Body**:
```json
{
  "upload_id": "uuid-123",
  "confirm": true,
  "skip_errors": false
}
```

### GET /api/data/template

Download Excel template for data upload.

**Query Parameters**:
- `format` (optional): "xlsx" or "csv" (default: xlsx)

**Response**: File download

---

## Analytics Endpoints

### GET /api/analytics/revenue

Get revenue analysis and insights.

**Query Parameters**:
- `year` (optional): Target year
- `business_area_id` (optional): Filter by business area
- `group_by` (optional): "month", "quarter", "business_area"

**Response**:
```json
{
  "success": true,
  "data": {
    "total_revenue": 1250000000,
    "period_analysis": [
      {
        "period": "2024-Q1",
        "revenue": 300000000,
        "growth_rate": 15.5
      }
    ],
    "business_area_breakdown": [
      {
        "business_area_id": 1,
        "name": "AI 기술",
        "revenue": 450000000,
        "percentage": 36.0
      }
    ],
    "insights": [
      "AI 기술 부문이 전체 수익의 36%를 차지합니다",
      "Q4 수익이 전년 동기 대비 20% 증가했습니다"
    ]
  }
}
```

### GET /api/analytics/expenses

Get expense analysis and insights.

**Query Parameters**:
- `year` (optional): Target year
- `business_area_id` (optional): Filter by business area
- `category` (optional): Expense category filter

**Response**:
```json
{
  "success": true,
  "data": {
    "total_expenses": 950000000,
    "expense_categories": [
      {
        "category": "인건비",
        "amount": 400000000,
        "percentage": 42.1
      }
    ],
    "cost_efficiency": {
      "cost_per_revenue": 0.76,
      "efficiency_trend": "improving"
    }
  }
}
```

---

## Forecast Endpoints

### POST /api/forecast/generate

Generate financial forecasts using ML models.

**Request Body**:
```json
{
  "forecast_type": "revenue",
  "business_areas": [1, 2, 3],
  "forecast_months": 6,
  "confidence_level": 0.85,
  "model_preferences": ["lstm", "arima"]
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "forecast_id": "uuid-456",
    "forecast_type": "revenue",
    "target_periods": 6,
    "model_used": "lstm",
    "confidence_level": 0.85,
    "predictions": [
      {
        "period": "2025-01",
        "predicted_value": 105000000,
        "confidence_interval": {
          "lower": 95000000,
          "upper": 115000000
        }
      }
    ],
    "accuracy_metrics": {
      "mape": 8.5,
      "rmse": 5200000
    }
  }
}
```

### GET /api/forecast/insights

Get forecast insights and recommendations.

**Query Parameters**:
- `forecast_id` (optional): Specific forecast ID
- `business_area_id` (optional): Filter by business area

**Response**:
```json
{
  "success": true,
  "data": {
    "summary": {
      "next_6_months_revenue": 630000000,
      "growth_prediction": "stable",
      "risk_factors": ["seasonal_variation", "market_uncertainty"]
    },
    "recommendations": [
      "Q1에 마케팅 투자를 늘려 수익 증대를 도모하세요",
      "AI 기술 부문의 성장세가 지속될 것으로 예상됩니다"
    ]
  }
}
```

---

## Settings Endpoints

### GET /api/settings

Get user settings and preferences.

**Response**:
```json
{
  "success": true,
  "data": {
    "ui": {
      "theme": "light",
      "language": "ko",
      "dashboard_refresh_interval": 300
    },
    "notifications": {
      "email_alerts": true,
      "budget_threshold_alerts": true,
      "forecast_updates": false
    },
    "data": {
      "default_currency": "KRW",
      "fiscal_year_start": "01-01",
      "auto_backup": true
    }
  }
}
```

### POST /api/settings

Update user settings.

**Request Body**:
```json
{
  "ui": {
    "theme": "dark",
    "language": "en"
  },
  "notifications": {
    "email_alerts": false
  }
}
```

---

## Utility Endpoints

### GET /api/health

Health check endpoint.

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2024-12-16T10:30:00Z",
  "version": "1.0.0",
  "database": "connected",
  "cache": {
    "status": "active",
    "hit_rate": 85.2
  }
}
```

### GET /api/export/excel

Export data to Excel file.

**Query Parameters**:
- `type`: "dashboard", "revenue", "expenses", "forecast"
- `year` (optional): Target year
- `business_area_id` (optional): Filter by business area

**Response**: Excel file download

---

## Error Handling

### Error Response Format

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid year format: abc. Must be a 4-digit integer.",
    "details": {
      "parameter": "year",
      "value": "abc"
    }
  },
  "timestamp": "2024-12-16T10:30:00Z",
  "version": "1.0.0"
}
```

### Common Error Codes

- `VALIDATION_ERROR`: Request validation failed
- `NOT_FOUND`: Resource not found
- `INTERNAL_ERROR`: Server internal error
- `UNAUTHORIZED`: Authentication required
- `FORBIDDEN`: Access denied
- `RATE_LIMIT_EXCEEDED`: Too many requests

### HTTP Status Codes

- `200`: Success
- `201`: Created
- `400`: Bad Request
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Not Found
- `429`: Too Many Requests
- `500`: Internal Server Error

---

## Response Format

### Standard Response Structure

```json
{
  "success": boolean,
  "data": object | array | null,
  "message": string,
  "timestamp": string,
  "version": string
}
```

### Response Headers

- `Content-Type`: application/json
- `X-API-Version`: 1.0.0
- `X-Response-Time`: Response time in milliseconds
- `X-Rate-Limit-Remaining`: Remaining requests in current window
- `Cache-Control`: Cache directives for client caching

---

## Rate Limiting

- **Limit**: 100 requests per minute per IP
- **Headers**:
  - `X-RateLimit-Limit`: Request limit
  - `X-RateLimit-Remaining`: Remaining requests
  - `X-RateLimit-Reset`: Reset timestamp

---

## Caching

- **Dashboard data**: 5 minutes
- **Static data** (business areas): 1 hour
- **Analytics**: 10 minutes
- **Settings**: 30 minutes

Use `Cache-Control: no-cache` header to bypass cache.

---

## Performance

- **Target response time**: < 200ms for most endpoints
- **Pagination**: Supported for large datasets
- **Compression**: Gzip compression enabled
- **Connection**: Keep-alive supported

---

## Development

- **Base URL (Dev)**: `http://localhost:5000/api`
- **Base URL (Prod)**: `https://budget.company.com/api`
- **API Documentation**: Available at `/docs` (Swagger UI)
- **Health Check**: Available at `/health`

---

## Changelog

### Version 1.0.0 (2024-12-16)
- Initial API release
- Dashboard endpoints
- Data management endpoints
- Analytics and forecasting
- Settings management
- Utility functions