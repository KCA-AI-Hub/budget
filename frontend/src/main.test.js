import { checkBackendHealth } from './main.js';

// Mock fetch for testing
global.fetch = jest.fn();

describe('main.js', () => {
  beforeEach(() => {
    fetch.mockClear();
  });

  test('checkBackendHealth should call fetch with correct URL', async () => {
    const mockResponse = {
      json: jest.fn().mockResolvedValue({
        success: true,
        data: { status: 'healthy' },
      }),
    };
    fetch.mockResolvedValue(mockResponse);

    await checkBackendHealth();

    expect(fetch).toHaveBeenCalledWith('/api/health');
    expect(mockResponse.json).toHaveBeenCalled();
  });

  test('checkBackendHealth should handle fetch errors', async () => {
    const consoleSpy = jest.spyOn(console, 'log').mockImplementation();
    fetch.mockRejectedValue(new Error('Network error'));

    await checkBackendHealth();

    expect(consoleSpy).toHaveBeenCalledWith(
      'Backend not available yet:',
      'Network error'
    );

    consoleSpy.mockRestore();
  });
});
