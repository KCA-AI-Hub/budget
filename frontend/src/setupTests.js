// Jest setup file
import 'jest-environment-jsdom';

// Global test utilities
global.fetch = jest.fn();

// Mock Chart.js for tests
jest.mock('chart.js', () => ({
  Chart: jest.fn(),
  registerables: [],
}));

// Mock xlsx for tests
jest.mock('xlsx', () => ({
  read: jest.fn(),
  utils: {
    sheet_to_json: jest.fn(),
  },
}));

// Setup before each test
beforeEach(() => {
  // Clear all mocks
  jest.clearAllMocks();

  // Reset fetch mock
  fetch.mockClear();
});
