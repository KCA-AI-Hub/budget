/**
 * File Upload Component (T069)
 *
 * Excel upload interface with drag & drop, progress tracking, and validation.
 * Handles .xlsx, .xls, and .csv file uploads for financial data import.
 */
import React, { useState, useRef, useCallback } from 'react';
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  Button,
  Alert,
  AlertDescription,
  Progress,
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from './ui/index.jsx';
import {
  Upload,
  FileSpreadsheet,
  AlertCircle,
  CheckCircle,
  Download,
  X,
  RefreshCw,
} from 'lucide-react';

const FileUpload = ({ onUploadComplete, className = '' }) => {
  const [uploadState, setUploadState] = useState('idle'); // idle, uploading, validating, completed, error
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadedFile, setUploadedFile] = useState(null);
  const [validationResults, setValidationResults] = useState(null);
  const [previewData, setPreviewData] = useState(null);
  const [showPreview, setShowPreview] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef(null);

  const allowedTypes = [
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', // .xlsx
    'application/vnd.ms-excel', // .xls
    'text/csv', // .csv
  ];

  const maxFileSize = 10 * 1024 * 1024; // 10MB

  const validateFile = (file) => {
    if (!file) {
      throw new Error('파일을 선택해주세요.');
    }

    if (!allowedTypes.includes(file.type) && !file.name.match(/\.(xlsx|xls|csv)$/i)) {
      throw new Error('Excel 파일(.xlsx, .xls) 또는 CSV 파일(.csv)만 업로드 가능합니다.');
    }

    if (file.size > maxFileSize) {
      throw new Error('파일 크기는 10MB를 초과할 수 없습니다.');
    }

    return true;
  };

  const uploadFile = async (file) => {
    try {
      validateFile(file);

      setUploadState('uploading');
      setUploadProgress(0);
      setErrorMessage('');

      const formData = new FormData();
      formData.append('file', file);

      // Simulate upload progress
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval);
            return 90;
          }
          return prev + 10;
        });
      }, 100);

      const response = await fetch('/api/data/upload', {
        method: 'POST',
        body: formData,
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
        },
      });

      clearInterval(progressInterval);
      setUploadProgress(100);

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.message || 'Upload failed');
      }

      setUploadedFile(file);
      setValidationResults(result.validation_results);
      setPreviewData(result.preview_data);
      setUploadState('validating');

      // Auto-show preview if data is valid
      if (result.validation_results?.is_valid) {
        setShowPreview(true);
      }

    } catch (error) {
      setUploadState('error');
      setErrorMessage(error.message);
      setUploadProgress(0);
    }
  };

  const confirmUpload = async () => {
    if (!validationResults?.upload_id) {
      setErrorMessage('업로드 ID가 없습니다. 다시 업로드해주세요.');
      return;
    }

    try {
      setUploadState('uploading');

      const response = await fetch('/api/data/upload/confirm', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          upload_id: validationResults.upload_id,
          confirmed: true,
        }),
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.message || 'Confirmation failed');
      }

      setUploadState('completed');
      setShowPreview(false);

      if (onUploadComplete) {
        onUploadComplete(result);
      }

    } catch (error) {
      setUploadState('error');
      setErrorMessage(error.message);
    }
  };

  const resetUpload = () => {
    setUploadState('idle');
    setUploadProgress(0);
    setUploadedFile(null);
    setValidationResults(null);
    setPreviewData(null);
    setShowPreview(false);
    setErrorMessage('');
    setDragActive(false);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const downloadTemplate = async () => {
    try {
      const response = await fetch('/api/data/template');
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'budget_import_template.xlsx';
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      } else {
        throw new Error('Template download failed');
      }
    } catch (error) {
      setErrorMessage('템플릿 다운로드에 실패했습니다.');
    }
  };

  // Drag and drop handlers
  const handleDrag = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      uploadFile(e.dataTransfer.files[0]);
    }
  }, []);

  const handleFileSelect = (e) => {
    if (e.target.files && e.target.files[0]) {
      uploadFile(e.target.files[0]);
    }
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const renderUploadArea = () => (
    <div
      className={`
        border-2 border-dashed rounded-lg p-8 text-center transition-colors
        ${dragActive ? 'border-blue-400 bg-blue-50' : 'border-gray-300'}
        ${uploadState === 'idle' ? 'hover:border-gray-400 cursor-pointer' : ''}
      `}
      onDragEnter={handleDrag}
      onDragLeave={handleDrag}
      onDragOver={handleDrag}
      onDrop={handleDrop}
      onClick={() => uploadState === 'idle' && fileInputRef.current?.click()}
    >
      <input
        ref={fileInputRef}
        type="file"
        accept=".xlsx,.xls,.csv"
        onChange={handleFileSelect}
        className="hidden"
        disabled={uploadState !== 'idle'}
      />

      {uploadState === 'idle' && (
        <>
          <Upload className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Excel 파일 업로드
          </h3>
          <p className="text-sm text-gray-600 mb-4">
            파일을 드래그하여 놓거나 클릭하여 선택하세요
          </p>
          <p className="text-xs text-gray-500">
            .xlsx, .xls, .csv 파일 지원 (최대 10MB)
          </p>
        </>
      )}

      {(uploadState === 'uploading' || uploadState === 'validating') && (
        <>
          <RefreshCw className="h-12 w-12 text-blue-500 mx-auto mb-4 animate-spin" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            {uploadState === 'uploading' ? '업로드 중...' : '데이터 검증 중...'}
          </h3>
          <Progress value={uploadProgress} className="w-full max-w-xs mx-auto mb-2" />
          <p className="text-sm text-gray-600">{uploadProgress}%</p>
        </>
      )}

      {uploadState === 'completed' && (
        <>
          <CheckCircle className="h-12 w-12 text-green-500 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-green-900 mb-2">
            업로드 완료!
          </h3>
          <p className="text-sm text-green-600">
            데이터가 성공적으로 가져왔습니다.
          </p>
        </>
      )}

      {uploadState === 'error' && (
        <>
          <AlertCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-red-900 mb-2">
            업로드 실패
          </h3>
          <p className="text-sm text-red-600 mb-4">
            {errorMessage}
          </p>
          <Button onClick={resetUpload} variant="outline" size="sm">
            다시 시도
          </Button>
        </>
      )}
    </div>
  );

  const renderValidationResults = () => {
    if (!validationResults) return null;

    return (
      <Card className="mt-4">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <FileSpreadsheet className="h-5 w-5" />
            검증 결과
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {/* File Info */}
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <span className="font-medium">파일명:</span> {uploadedFile?.name}
              </div>
              <div>
                <span className="font-medium">크기:</span> {formatFileSize(uploadedFile?.size || 0)}
              </div>
              <div>
                <span className="font-medium">총 행 수:</span> {validationResults.total_rows}
              </div>
              <div>
                <span className="font-medium">유효한 행:</span> {validationResults.valid_rows}
              </div>
            </div>

            {/* Validation Status */}
            {validationResults.is_valid ? (
              <Alert>
                <CheckCircle className="h-4 w-4" />
                <AlertDescription>
                  모든 데이터가 유효합니다. 가져오기를 진행할 수 있습니다.
                </AlertDescription>
              </Alert>
            ) : (
              <Alert variant="destructive">
                <AlertCircle className="h-4 w-4" />
                <AlertDescription>
                  {validationResults.errors?.length || 0}개의 오류가 발견되었습니다.
                </AlertDescription>
              </Alert>
            )}

            {/* Errors */}
            {validationResults.errors && validationResults.errors.length > 0 && (
              <div>
                <h4 className="font-medium text-red-900 mb-2">오류 목록:</h4>
                <ul className="text-sm text-red-700 space-y-1">
                  {validationResults.errors.slice(0, 10).map((error, index) => (
                    <li key={index}>• {error}</li>
                  ))}
                  {validationResults.errors.length > 10 && (
                    <li>... 그리고 {validationResults.errors.length - 10}개 추가 오류</li>
                  )}
                </ul>
              </div>
            )}

            {/* Action Buttons */}
            <div className="flex gap-2">
              <Button
                onClick={() => setShowPreview(true)}
                variant="outline"
                disabled={!previewData}
              >
                데이터 미리보기
              </Button>
              <Button
                onClick={confirmUpload}
                disabled={!validationResults.is_valid}
              >
                가져오기 확인
              </Button>
              <Button onClick={resetUpload} variant="outline">
                취소
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>
    );
  };

  return (
    <div className={className}>
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center justify-between">
            <span>파일 업로드</span>
            <Button onClick={downloadTemplate} variant="outline" size="sm">
              <Download className="h-4 w-4 mr-2" />
              템플릿 다운로드
            </Button>
          </CardTitle>
        </CardHeader>
        <CardContent>
          {renderUploadArea()}
          {renderValidationResults()}
        </CardContent>
      </Card>

      {/* Data Preview Dialog */}
      <Dialog open={showPreview} onOpenChange={setShowPreview}>
        <DialogContent className="max-w-4xl max-h-[80vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>데이터 미리보기</DialogTitle>
          </DialogHeader>

          {previewData && (
            <div className="space-y-4">
              <p className="text-sm text-gray-600">
                처음 {previewData.length}개 행을 표시합니다.
              </p>

              <div className="border rounded-lg overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>사업영역</TableHead>
                      <TableHead>년도</TableHead>
                      <TableHead>월</TableHead>
                      <TableHead>구분</TableHead>
                      <TableHead>금액</TableHead>
                      <TableHead>설명</TableHead>
                      <TableHead>태그</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {previewData.slice(0, 20).map((row, index) => (
                      <TableRow key={index}>
                        <TableCell>{row.business_area}</TableCell>
                        <TableCell>{row.year}</TableCell>
                        <TableCell>{row.month}</TableCell>
                        <TableCell>{row.record_type}</TableCell>
                        <TableCell className="text-right">
                          {new Intl.NumberFormat('ko-KR').format(row.amount)}
                        </TableCell>
                        <TableCell>{row.description}</TableCell>
                        <TableCell>{row.tags}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            </div>
          )}

          <DialogFooter>
            <Button onClick={() => setShowPreview(false)} variant="outline">
              닫기
            </Button>
            <Button onClick={confirmUpload} disabled={!validationResults?.is_valid}>
              가져오기 확인
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
};

export default FileUpload;