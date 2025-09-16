/**
 * DataEntry Component
 *
 * Manual data entry form and Excel file upload functionality.
 * Provides interface for adding financial records and processing Excel files.
 */
import React, { useState, useEffect, useRef } from 'react';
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
  Alert,
  AlertDescription,
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
  Progress,
  Badge,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from './ui/index.jsx';
import {
  Upload,
  FileText,
  Save,
  AlertCircle,
  CheckCircle,
  XCircle,
  Download,
  Trash2,
  Eye,
} from 'lucide-react';

const DataEntry = () => {
  // State for manual entry
  const [manualEntry, setManualEntry] = useState({
    business_area_id: '',
    period_id: '',
    record_type: '',
    amount: '',
  });

  // State for file upload
  const [selectedFile, setSelectedFile] = useState(null);
  const [fileValidation, setFileValidation] = useState(null);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadStatus, setUploadStatus] = useState('idle'); // idle, validating, uploading, success, error

  // State for data management
  const [businessAreas, setBusinessAreas] = useState([]);
  const [periods, setPeriods] = useState([]);
  const [financialRecords, setFinancialRecords] = useState([]);
  const [uploadHistory, setUploadHistory] = useState([]);

  // State for filters and UI
  const [filters, setFilters] = useState({
    business_area_id: '',
    period_id: '',
    record_type: '',
  });
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState(null);

  const fileInputRef = useRef(null);

  useEffect(() => {
    loadInitialData();
  }, []);

  useEffect(() => {
    loadFinancialRecords();
  }, [filters]);

  const loadInitialData = async () => {
    try {
      setLoading(true);
      await Promise.all([
        loadBusinessAreas(),
        loadPeriods(),
        loadUploadHistory(),
      ]);
    } catch (error) {
      setMessage({ type: 'error', text: '초기 데이터를 불러오는데 실패했습니다.' });
    } finally {
      setLoading(false);
    }
  };

  const loadBusinessAreas = async () => {
    // This would be replaced with actual API call to get business areas
    const mockAreas = [
      { id: 1, name: 'ai_technology', display_name: 'AI 기술' },
      { id: 2, name: 'cloud_services', display_name: '클라우드 서비스' },
      { id: 3, name: 'data_analytics', display_name: '데이터 분석' },
      { id: 4, name: 'security_solutions', display_name: '보안 솔루션' },
      { id: 5, name: 'other_business', display_name: '기타 사업' },
    ];
    setBusinessAreas(mockAreas);
  };

  const loadPeriods = async () => {
    // Generate periods for current and recent years
    const currentYear = new Date().getFullYear();
    const periods = [];

    for (let year = currentYear - 1; year <= currentYear + 1; year++) {
      for (let month = 1; month <= 12; month++) {
        periods.push({
          id: `${year}-${month}`,
          year,
          month,
          month_name: `${year}년 ${month}월`,
        });
      }
    }
    setPeriods(periods);
  };

  const loadFinancialRecords = async () => {
    try {
      const params = new URLSearchParams();
      if (filters.business_area_id) params.append('business_area_id', filters.business_area_id);
      if (filters.period_id) params.append('period_id', filters.period_id);
      if (filters.record_type) params.append('record_type', filters.record_type);

      const response = await fetch(`/api/data/records?${params}`);
      const data = await response.json();

      if (data.success) {
        setFinancialRecords(data.data.records);
      }
    } catch (error) {
      console.error('Failed to load financial records:', error);
    }
  };

  const loadUploadHistory = async () => {
    try {
      const response = await fetch('/api/data/upload-history?limit=10');
      const data = await response.json();

      if (data.success) {
        setUploadHistory(data.data.upload_history);
      }
    } catch (error) {
      console.error('Failed to load upload history:', error);
    }
  };

  const handleManualEntrySubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage(null);

    try {
      const response = await fetch('/api/data/manual-entry', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ...manualEntry,
          business_area_id: parseInt(manualEntry.business_area_id),
          period_id: manualEntry.period_id,
          amount: parseFloat(manualEntry.amount),
        }),
      });

      const data = await response.json();

      if (data.success) {
        setMessage({
          type: 'success',
          text: `데이터가 성공적으로 ${data.action === 'created' ? '추가' : '업데이트'}되었습니다.`,
        });
        setManualEntry({
          business_area_id: '',
          period_id: '',
          record_type: '',
          amount: '',
        });
        loadFinancialRecords();
      } else {
        setMessage({ type: 'error', text: data.error });
      }
    } catch (error) {
      setMessage({ type: 'error', text: '데이터 저장에 실패했습니다.' });
    } finally {
      setLoading(false);
    }
  };

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      validateFile(file);
    }
  };

  const validateFile = async (file) => {
    setUploadStatus('validating');
    setFileValidation(null);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch('/api/data/validate-excel', {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();
      setFileValidation(data);

      if (data.success) {
        setUploadStatus('idle');
      } else {
        setUploadStatus('error');
      }
    } catch (error) {
      setFileValidation({ success: false, error: '파일 검증에 실패했습니다.' });
      setUploadStatus('error');
    }
  };

  const handleFileUpload = async () => {
    if (!selectedFile || !fileValidation?.success) return;

    setUploadStatus('uploading');
    setUploadProgress(0);

    try {
      const formData = new FormData();
      formData.append('file', selectedFile);
      formData.append('upload_method', 'file_select');

      const response = await fetch('/api/data/excel-upload', {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();

      if (data.success) {
        setUploadStatus('success');
        setMessage({
          type: 'success',
          text: `${data.records_processed}개의 레코드가 성공적으로 처리되었습니다.`,
        });
        setSelectedFile(null);
        setFileValidation(null);
        loadFinancialRecords();
        loadUploadHistory();
      } else {
        setUploadStatus('error');
        setMessage({ type: 'error', text: data.error });
      }
    } catch (error) {
      setUploadStatus('error');
      setMessage({ type: 'error', text: '파일 업로드에 실패했습니다.' });
    }

    // Simulate upload progress
    let progress = 0;
    const interval = setInterval(() => {
      progress += 10;
      setUploadProgress(progress);
      if (progress >= 100) {
        clearInterval(interval);
      }
    }, 200);
  };

  const handleDeleteRecord = async (recordId) => {
    if (!confirm('이 레코드를 삭제하시겠습니까?')) return;

    try {
      const response = await fetch(`/api/data/records/${recordId}`, {
        method: 'DELETE',
      });

      const data = await response.json();

      if (data.success) {
        setMessage({ type: 'success', text: '레코드가 삭제되었습니다.' });
        loadFinancialRecords();
      } else {
        setMessage({ type: 'error', text: data.error });
      }
    } catch (error) {
      setMessage({ type: 'error', text: '레코드 삭제에 실패했습니다.' });
    }
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('ko-KR', {
      style: 'currency',
      currency: 'KRW',
      minimumFractionDigits: 0,
    }).format(amount);
  };

  const getBusinessAreaName = (id) => {
    const area = businessAreas.find(area => area.id === id);
    return area ? area.display_name : `Area ${id}`;
  };

  const getPeriodName = (id) => {
    const period = periods.find(p => p.id === id);
    return period ? period.month_name : id;
  };

  return (
    <div className="space-y-6 p-6">
      <h1 className="text-3xl font-bold">데이터 입력</h1>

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

      <Tabs defaultValue="manual" className="w-full">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="manual">수동 입력</TabsTrigger>
          <TabsTrigger value="upload">Excel 업로드</TabsTrigger>
          <TabsTrigger value="records">데이터 관리</TabsTrigger>
        </TabsList>

        {/* Manual Entry Tab */}
        <TabsContent value="manual">
          <Card>
            <CardHeader>
              <CardTitle>재무 데이터 수동 입력</CardTitle>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleManualEntrySubmit} className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="business_area">사업영역</Label>
                    <Select
                      value={manualEntry.business_area_id}
                      onValueChange={(value) =>
                        setManualEntry({ ...manualEntry, business_area_id: value })
                      }
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="사업영역을 선택하세요" />
                      </SelectTrigger>
                      <SelectContent>
                        {businessAreas.map((area) => (
                          <SelectItem key={area.id} value={area.id.toString()}>
                            {area.display_name}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="period">기간</Label>
                    <Select
                      value={manualEntry.period_id}
                      onValueChange={(value) =>
                        setManualEntry({ ...manualEntry, period_id: value })
                      }
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="기간을 선택하세요" />
                      </SelectTrigger>
                      <SelectContent>
                        {periods.map((period) => (
                          <SelectItem key={period.id} value={period.id}>
                            {period.month_name}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="record_type">유형</Label>
                    <Select
                      value={manualEntry.record_type}
                      onValueChange={(value) =>
                        setManualEntry({ ...manualEntry, record_type: value })
                      }
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="유형을 선택하세요" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="revenue">수익</SelectItem>
                        <SelectItem value="expense">비용</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="amount">금액</Label>
                    <Input
                      id="amount"
                      type="number"
                      placeholder="금액을 입력하세요"
                      value={manualEntry.amount}
                      onChange={(e) =>
                        setManualEntry({ ...manualEntry, amount: e.target.value })
                      }
                    />
                  </div>
                </div>

                <Button type="submit" disabled={loading} className="w-full">
                  <Save className="mr-2 h-4 w-4" />
                  {loading ? '저장 중...' : '저장'}
                </Button>
              </form>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Excel Upload Tab */}
        <TabsContent value="upload">
          <Card>
            <CardHeader>
              <CardTitle>Excel 파일 업로드</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center">
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".xlsx,.xls"
                  onChange={handleFileSelect}
                  className="hidden"
                />
                <Upload className="mx-auto h-12 w-12 text-gray-400" />
                <div className="mt-4">
                  <Button
                    onClick={() => fileInputRef.current?.click()}
                    variant="outline"
                  >
                    파일 선택
                  </Button>
                  <p className="mt-2 text-sm text-gray-500">
                    또는 파일을 여기로 드래그하세요
                  </p>
                  <p className="text-xs text-gray-400">
                    .xlsx, .xls 파일만 업로드 가능 (최대 10MB)
                  </p>
                </div>
              </div>

              {selectedFile && (
                <div className="space-y-4">
                  <div className="flex items-center space-x-2">
                    <FileText className="h-4 w-4" />
                    <span className="text-sm">{selectedFile.name}</span>
                    <Badge variant={uploadStatus === 'error' ? 'destructive' : 'secondary'}>
                      {uploadStatus === 'validating' && '검증 중'}
                      {uploadStatus === 'idle' && '검증 완료'}
                      {uploadStatus === 'uploading' && '업로드 중'}
                      {uploadStatus === 'success' && '업로드 완료'}
                      {uploadStatus === 'error' && '오류'}
                    </Badge>
                  </div>

                  {uploadStatus === 'uploading' && (
                    <Progress value={uploadProgress} className="w-full" />
                  )}

                  {fileValidation && (
                    <div className="space-y-2">
                      {fileValidation.success ? (
                        <div className="p-4 bg-green-50 border border-green-200 rounded">
                          <div className="flex items-center space-x-2">
                            <CheckCircle className="h-4 w-4 text-green-600" />
                            <span className="text-sm text-green-800">
                              파일 검증 성공 - {fileValidation.validation.row_count}개 행 발견
                            </span>
                          </div>
                          {fileValidation.validation.preview && (
                            <div className="mt-2">
                              <p className="text-xs text-green-700">미리보기:</p>
                              <pre className="text-xs bg-white p-2 rounded border mt-1 overflow-x-auto">
                                {JSON.stringify(fileValidation.validation.preview, null, 2)}
                              </pre>
                            </div>
                          )}
                        </div>
                      ) : (
                        <div className="p-4 bg-red-50 border border-red-200 rounded">
                          <div className="flex items-center space-x-2">
                            <XCircle className="h-4 w-4 text-red-600" />
                            <span className="text-sm text-red-800">
                              {fileValidation.validation?.error || fileValidation.error}
                            </span>
                          </div>
                        </div>
                      )}
                    </div>
                  )}

                  {fileValidation?.success && uploadStatus !== 'uploading' && uploadStatus !== 'success' && (
                    <Button onClick={handleFileUpload} className="w-full">
                      <Upload className="mr-2 h-4 w-4" />
                      업로드
                    </Button>
                  )}
                </div>
              )}

              {/* Upload History */}
              {uploadHistory.length > 0 && (
                <div className="mt-6">
                  <h3 className="text-lg font-semibold mb-4">최근 업로드 내역</h3>
                  <div className="space-y-2">
                    {uploadHistory.slice(0, 5).map((upload) => (
                      <div
                        key={upload.id}
                        className="flex items-center justify-between p-3 border rounded"
                      >
                        <div>
                          <p className="text-sm font-medium">{upload.filename}</p>
                          <p className="text-xs text-gray-500">
                            {new Date(upload.created_at).toLocaleString('ko-KR')}
                          </p>
                        </div>
                        <div className="flex items-center space-x-2">
                          <Badge
                            variant={
                              upload.processing_status === 'completed'
                                ? 'default'
                                : upload.processing_status === 'failed'
                                ? 'destructive'
                                : 'secondary'
                            }
                          >
                            {upload.processing_status === 'completed' && '완료'}
                            {upload.processing_status === 'failed' && '실패'}
                            {upload.processing_status === 'processing' && '처리 중'}
                            {upload.processing_status === 'uploaded' && '업로드됨'}
                          </Badge>
                          {upload.processing_status === 'completed' && (
                            <span className="text-xs text-gray-500">
                              {upload.records_imported}개 레코드
                            </span>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Records Management Tab */}
        <TabsContent value="records">
          <Card>
            <CardHeader>
              <CardTitle>재무 데이터 관리</CardTitle>
            </CardHeader>
            <CardContent>
              {/* Filters */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                <Select
                  value={filters.business_area_id}
                  onValueChange={(value) =>
                    setFilters({ ...filters, business_area_id: value })
                  }
                >
                  <SelectTrigger>
                    <SelectValue placeholder="모든 사업영역" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">모든 사업영역</SelectItem>
                    {businessAreas.map((area) => (
                      <SelectItem key={area.id} value={area.id.toString()}>
                        {area.display_name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>

                <Select
                  value={filters.record_type}
                  onValueChange={(value) => setFilters({ ...filters, record_type: value })}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="모든 유형" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">모든 유형</SelectItem>
                    <SelectItem value="revenue">수익</SelectItem>
                    <SelectItem value="expense">비용</SelectItem>
                  </SelectContent>
                </Select>

                <Button
                  onClick={() => setFilters({ business_area_id: '', period_id: '', record_type: '' })}
                  variant="outline"
                >
                  필터 초기화
                </Button>
              </div>

              {/* Records Table */}
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>사업영역</TableHead>
                    <TableHead>기간</TableHead>
                    <TableHead>유형</TableHead>
                    <TableHead className="text-right">금액</TableHead>
                    <TableHead>생성일</TableHead>
                    <TableHead className="w-[100px]">작업</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {financialRecords.map((record) => (
                    <TableRow key={record.id}>
                      <TableCell>{getBusinessAreaName(record.business_area_id)}</TableCell>
                      <TableCell>{getPeriodName(record.period_id)}</TableCell>
                      <TableCell>
                        <Badge variant={record.record_type === 'revenue' ? 'default' : 'secondary'}>
                          {record.record_type === 'revenue' ? '수익' : '비용'}
                        </Badge>
                      </TableCell>
                      <TableCell className="text-right">
                        {formatCurrency(record.amount)}
                      </TableCell>
                      <TableCell>
                        {new Date(record.created_at).toLocaleDateString('ko-KR')}
                      </TableCell>
                      <TableCell>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => handleDeleteRecord(record.id)}
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>

              {financialRecords.length === 0 && (
                <div className="text-center py-8">
                  <p className="text-gray-500">표시할 데이터가 없습니다.</p>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default DataEntry;