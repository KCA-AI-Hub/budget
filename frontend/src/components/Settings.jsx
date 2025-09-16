/**
 * Settings Component
 *
 * User preferences and system configuration management.
 * Provides interface for UI settings, notifications, data preferences, and export options.
 */
import React, { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  Button,
  Input,
  Label,
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
  Switch,
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
  Alert,
  AlertDescription,
  Badge,
  Separator,
  Slider,
} from './ui/index.jsx';
import {
  Settings as SettingsIcon,
  Save,
  RotateCcw,
  Download,
  Upload,
  CheckCircle,
  AlertCircle,
  Palette,
  Bell,
  Database,
  FileText,
  Globe,
} from 'lucide-react';

const Settings = () => {
  const [settings, setSettings] = useState({});
  const [settingsSchema, setSettingsSchema] = useState({});
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState(null);
  const [hasChanges, setHasChanges] = useState(false);
  const [exportData, setExportData] = useState(null);
  const [importFile, setImportFile] = useState(null);

  useEffect(() => {
    loadSettings();
    loadSettingsSchema();
  }, []);

  const loadSettings = async () => {
    try {
      setLoading(true);
      const response = await fetch('/api/settings/');
      const data = await response.json();

      if (data.success) {
        setSettings(data.settings);
        setHasChanges(false);
      } else {
        setMessage({ type: 'error', text: data.error });
      }
    } catch (error) {
      setMessage({ type: 'error', text: '설정을 불러오는데 실패했습니다.' });
    } finally {
      setLoading(false);
    }
  };

  const loadSettingsSchema = async () => {
    try {
      const response = await fetch('/api/settings/schema');
      const data = await response.json();

      if (data.success) {
        setSettingsSchema(data.data.schema);
      }
    } catch (error) {
      console.error('Failed to load settings schema:', error);
    }
  };

  const updateSetting = (category, key, value) => {
    setSettings(prev => ({
      ...prev,
      [category]: {
        ...prev[category],
        [key]: value
      }
    }));
    setHasChanges(true);
  };

  const saveSettings = async () => {
    try {
      setLoading(true);
      const response = await fetch('/api/settings/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          settings: settings
        }),
      });

      const data = await response.json();

      if (data.success) {
        setMessage({ type: 'success', text: '설정이 저장되었습니다.' });
        setHasChanges(false);
      } else {
        setMessage({ type: 'error', text: data.error || '설정 저장에 실패했습니다.' });
      }
    } catch (error) {
      setMessage({ type: 'error', text: '설정 저장에 실패했습니다.' });
    } finally {
      setLoading(false);
    }
  };

  const resetSettings = async (categories = null) => {
    if (!confirm('설정을 초기화하시겠습니까? 이 작업은 되돌릴 수 없습니다.')) {
      return;
    }

    try {
      setLoading(true);
      const response = await fetch('/api/settings/reset', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          categories: categories
        }),
      });

      const data = await response.json();

      if (data.success) {
        setMessage({ type: 'success', text: '설정이 초기화되었습니다.' });
        loadSettings();
      } else {
        setMessage({ type: 'error', text: data.error });
      }
    } catch (error) {
      setMessage({ type: 'error', text: '설정 초기화에 실패했습니다.' });
    } finally {
      setLoading(false);
    }
  };

  const exportSettings = async () => {
    try {
      const response = await fetch('/api/settings/export');
      const data = await response.json();

      if (data.success) {
        setExportData(data.export_data);

        // Download as JSON file
        const blob = new Blob([JSON.stringify(data.export_data, null, 2)], {
          type: 'application/json'
        });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `settings-export-${new Date().toISOString().split('T')[0]}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        setMessage({ type: 'success', text: '설정이 내보내기되었습니다.' });
      } else {
        setMessage({ type: 'error', text: data.error });
      }
    } catch (error) {
      setMessage({ type: 'error', text: '설정 내보내기에 실패했습니다.' });
    }
  };

  const importSettings = async (file, overwrite = false) => {
    try {
      const text = await file.text();
      const importData = JSON.parse(text);

      const response = await fetch('/api/settings/import', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          import_data: importData,
          overwrite: overwrite
        }),
      });

      const data = await response.json();

      if (data.success) {
        setMessage({
          type: 'success',
          text: `${data.total_imported}개의 설정이 가져와졌습니다.`
        });
        loadSettings();
      } else {
        setMessage({ type: 'error', text: data.error });
      }
    } catch (error) {
      setMessage({ type: 'error', text: '설정 가져오기에 실패했습니다.' });
    }
  };

  const handleFileImport = (event) => {
    const file = event.target.files[0];
    if (file) {
      setImportFile(file);
    }
  };

  const renderSettingInput = (category, key, value, schema) => {
    const schemaInfo = schema?.[category]?.[key];
    if (!schemaInfo) return null;

    const currentValue = value ?? '';

    switch (schemaInfo.type) {
      case 'boolean':
        return (
          <div className="flex items-center justify-between">
            <Label htmlFor={`${category}-${key}`} className="text-sm font-medium">
              {getSettingDisplayName(category, key)}
            </Label>
            <Switch
              id={`${category}-${key}`}
              checked={currentValue}
              onCheckedChange={(checked) => updateSetting(category, key, checked)}
            />
          </div>
        );

      case 'number':
        if (schemaInfo.min !== undefined && schemaInfo.max !== undefined) {
          return (
            <div className="space-y-2">
              <Label htmlFor={`${category}-${key}`} className="text-sm font-medium">
                {getSettingDisplayName(category, key)}: {currentValue}
              </Label>
              <Slider
                id={`${category}-${key}`}
                min={schemaInfo.min}
                max={schemaInfo.max}
                step={0.01}
                value={[currentValue]}
                onValueChange={(values) => updateSetting(category, key, values[0])}
                className="w-full"
              />
            </div>
          );
        } else {
          return (
            <div className="space-y-2">
              <Label htmlFor={`${category}-${key}`} className="text-sm font-medium">
                {getSettingDisplayName(category, key)}
              </Label>
              <Input
                id={`${category}-${key}`}
                type="number"
                value={currentValue}
                onChange={(e) => updateSetting(category, key, parseFloat(e.target.value))}
              />
            </div>
          );
        }

      case 'string':
        if (schemaInfo.allowed_values) {
          return (
            <div className="space-y-2">
              <Label htmlFor={`${category}-${key}`} className="text-sm font-medium">
                {getSettingDisplayName(category, key)}
              </Label>
              <Select
                value={currentValue}
                onValueChange={(value) => updateSetting(category, key, value)}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {schemaInfo.allowed_values.map((option) => (
                    <SelectItem key={option} value={option}>
                      {getOptionDisplayName(category, key, option)}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          );
        } else {
          return (
            <div className="space-y-2">
              <Label htmlFor={`${category}-${key}`} className="text-sm font-medium">
                {getSettingDisplayName(category, key)}
              </Label>
              <Input
                id={`${category}-${key}`}
                type={schemaInfo.validation === 'email' ? 'email' : 'text'}
                value={currentValue}
                onChange={(e) => updateSetting(category, key, e.target.value)}
                placeholder={schemaInfo.validation === 'email' ? 'example@email.com' : ''}
              />
            </div>
          );
        }

      default:
        return null;
    }
  };

  const getSettingDisplayName = (category, key) => {
    const names = {
      ui: {
        theme: '테마',
        auto_refresh: '자동 새로고침',
        refresh_interval: '새로고침 주기',
        default_chart_type: '기본 차트 유형',
        currency_display: '통화 표시',
        date_format: '날짜 형식',
        number_format: '숫자 형식',
        language: '언어'
      },
      notifications: {
        email_enabled: '이메일 알림 활성화',
        email_address: '이메일 주소',
        profit_threshold: '수익 알림 임계값',
        growth_threshold: '성장률 알림 임계값',
        alert_frequency: '알림 빈도',
        alert_types: '알림 유형',
        critical_alerts: '중요 알림',
        performance_alerts: '성능 알림'
      },
      data: {
        default_currency: '기본 통화',
        fiscal_year_start: '회계연도 시작월',
        auto_backup: '자동 백업',
        data_retention_months: '데이터 보존 기간 (월)',
        decimal_places: '소수점 자릿수',
        auto_calculate: '자동 계산',
        data_validation: '데이터 검증 수준'
      },
      export: {
        default_format: '기본 내보내기 형식',
        include_charts: '차트 포함',
        include_metadata: '메타데이터 포함',
        compression: '압축',
        date_range_default: '기본 날짜 범위'
      }
    };

    return names[category]?.[key] || key;
  };

  const getOptionDisplayName = (category, key, option) => {
    const options = {
      ui: {
        theme: { light: '밝은 테마', dark: '어두운 테마', auto: '시스템 설정' },
        refresh_interval: { daily: '매일', weekly: '매주', monthly: '매월', manual: '수동' },
        default_chart_type: { line: '선형', bar: '막대', pie: '원형', area: '영역' },
        currency_display: { KRW: '원 (₩)', USD: '달러 ($)', EUR: '유로 (€)', JPY: '엔 (¥)' },
        language: { ko: '한국어', en: 'English', ja: '日本語', zh: '中文' }
      },
      notifications: {
        alert_frequency: { daily: '매일', weekly: '매주', monthly: '매월', quarterly: '분기별' },
        alert_types: { email: '이메일', dashboard: '대시보드', both: '모두' }
      },
      data: {
        default_currency: { KRW: '원 (₩)', USD: '달러 ($)', EUR: '유로 (€)', JPY: '엔 (¥)' },
        data_validation: { strict: '엄격', moderate: '보통', lenient: '관대' }
      },
      export: {
        default_format: { xlsx: 'Excel', csv: 'CSV', pdf: 'PDF', json: 'JSON' },
        date_range_default: { current_year: '현재 연도', last_12_months: '최근 12개월', all_data: '모든 데이터' }
      }
    };

    return options[category]?.[key]?.[option] || option;
  };

  const getCategoryIcon = (category) => {
    const icons = {
      ui: <Palette className="h-5 w-5" />,
      notifications: <Bell className="h-5 w-5" />,
      data: <Database className="h-5 w-5" />,
      export: <FileText className="h-5 w-5" />
    };
    return icons[category] || <SettingsIcon className="h-5 w-5" />;
  };

  const getCategoryDisplayName = (category) => {
    const names = {
      ui: 'UI 설정',
      notifications: '알림 설정',
      data: '데이터 설정',
      export: '내보내기 설정'
    };
    return names[category] || category;
  };

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold">설정</h1>
        <div className="flex space-x-2">
          {hasChanges && (
            <Badge variant="secondary">변경사항 있음</Badge>
          )}
          <Button onClick={exportSettings} variant="outline">
            <Download className="mr-2 h-4 w-4" />
            내보내기
          </Button>
          <Button onClick={() => resetSettings()} variant="outline">
            <RotateCcw className="mr-2 h-4 w-4" />
            초기화
          </Button>
          <Button onClick={saveSettings} disabled={!hasChanges || loading}>
            <Save className="mr-2 h-4 w-4" />
            {loading ? '저장 중...' : '저장'}
          </Button>
        </div>
      </div>

      {message && (
        <Alert className={message.type === 'error' ? 'border-red-500' : 'border-green-500'}>
          {message.type === 'error' ? (
            <AlertCircle className="h-4 w-4" />
          ) : (
            <CheckCircle className="h-4 w-4" />
          )}
          <AlertDescription>{message.text}</AlertDescription>
        </Alert>
      )}

      <Tabs defaultValue="ui" className="w-full">
        <TabsList className="grid w-full grid-cols-5">
          <TabsTrigger value="ui">UI 설정</TabsTrigger>
          <TabsTrigger value="notifications">알림</TabsTrigger>
          <TabsTrigger value="data">데이터</TabsTrigger>
          <TabsTrigger value="export">내보내기</TabsTrigger>
          <TabsTrigger value="advanced">고급</TabsTrigger>
        </TabsList>

        {/* UI Settings */}
        <TabsContent value="ui">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                {getCategoryIcon('ui')}
                <span>사용자 인터페이스 설정</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              {settings.ui && settingsSchema.ui && Object.keys(settingsSchema.ui).map((key) => (
                <div key={key}>
                  {renderSettingInput('ui', key, settings.ui[key], settingsSchema)}
                </div>
              ))}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Notifications */}
        <TabsContent value="notifications">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                {getCategoryIcon('notifications')}
                <span>알림 설정</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              {settings.notifications && settingsSchema.notifications && Object.keys(settingsSchema.notifications).map((key) => (
                <div key={key}>
                  {renderSettingInput('notifications', key, settings.notifications[key], settingsSchema)}
                </div>
              ))}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Data Settings */}
        <TabsContent value="data">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                {getCategoryIcon('data')}
                <span>데이터 관리 설정</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              {settings.data && settingsSchema.data && Object.keys(settingsSchema.data).map((key) => (
                <div key={key}>
                  {renderSettingInput('data', key, settings.data[key], settingsSchema)}
                </div>
              ))}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Export Settings */}
        <TabsContent value="export">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                {getCategoryIcon('export')}
                <span>내보내기 설정</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              {settings.export && settingsSchema.export && Object.keys(settingsSchema.export).map((key) => (
                <div key={key}>
                  {renderSettingInput('export', key, settings.export[key], settingsSchema)}
                </div>
              ))}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Advanced Settings */}
        <TabsContent value="advanced">
          <div className="space-y-6">
            {/* Import/Export */}
            <Card>
              <CardHeader>
                <CardTitle>설정 가져오기/내보내기</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>설정 파일 가져오기</Label>
                  <div className="flex space-x-2">
                    <Input
                      type="file"
                      accept=".json"
                      onChange={handleFileImport}
                      className="flex-1"
                    />
                    <Button
                      onClick={() => importFile && importSettings(importFile, false)}
                      disabled={!importFile}
                      variant="outline"
                    >
                      가져오기
                    </Button>
                    <Button
                      onClick={() => importFile && importSettings(importFile, true)}
                      disabled={!importFile}
                      variant="outline"
                    >
                      덮어쓰기
                    </Button>
                  </div>
                  <p className="text-xs text-muted-foreground">
                    JSON 형식의 설정 파일을 가져올 수 있습니다.
                  </p>
                </div>

                <Separator />

                <div className="space-y-2">
                  <Label>설정 내보내기</Label>
                  <Button onClick={exportSettings} className="w-full">
                    <Download className="mr-2 h-4 w-4" />
                    현재 설정 내보내기
                  </Button>
                  <p className="text-xs text-muted-foreground">
                    현재 설정을 JSON 파일로 저장합니다.
                  </p>
                </div>
              </CardContent>
            </Card>

            {/* Category Reset */}
            <Card>
              <CardHeader>
                <CardTitle>카테고리별 초기화</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {Object.keys(settingsSchema).map((category) => (
                    <div key={category} className="flex items-center justify-between p-3 border rounded">
                      <div className="flex items-center space-x-2">
                        {getCategoryIcon(category)}
                        <span className="font-medium">{getCategoryDisplayName(category)}</span>
                      </div>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => resetSettings([category])}
                      >
                        초기화
                      </Button>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* System Information */}
            <Card>
              <CardHeader>
                <CardTitle>시스템 정보</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span>설정 버전:</span>
                    <span>1.0</span>
                  </div>
                  <div className="flex justify-between">
                    <span>마지막 저장:</span>
                    <span>{new Date().toLocaleString('ko-KR')}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>사용자 ID:</span>
                    <span>default</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default Settings;