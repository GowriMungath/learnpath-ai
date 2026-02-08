import api from './api';

// Register new user
export const register = async (userData) => {
  const response = await api.post('/auth/register', userData);
  if (response.data.token) {
    localStorage.setItem('token', response.data.token);
    localStorage.setItem('user', JSON.stringify(response.data));
  }
  return response.data;
};

// Login user
export const login = async (credentials) => {
  const response = await api.post('/auth/login', credentials);
  if (response.data.token) {
    localStorage.setItem('token', response.data.token);
    localStorage.setItem('user', JSON.stringify(response.data));
  }
  return response.data;
};

// Logout user
export const logout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
};

// Get current user
export const getCurrentUser = () => {
  const userStr = localStorage.getItem('user');
  return userStr ? JSON.parse(userStr) : null;
};

// Get user profile
export const getProfile = async () => {
  const response = await api.get('/auth/profile');
  return response.data;
};

// Update user profile
export const updateProfile = async (userData) => {
  const response = await api.put('/auth/profile', userData);
  if (response.data.token) {
    localStorage.setItem('token', response.data.token);
    localStorage.setItem('user', JSON.stringify(response.data));
  }
  return response.data;
};

// Learning Path API calls
export const createLearningPath = async (pathData) => {
  const response = await api.post('/learning-paths', pathData);
  return response.data;
};

export const getLearningPaths = async () => {
  const response = await api.get('/learning-paths');
  return response.data;
};

export const getLearningPathById = async (id) => {
  const response = await api.get(`/learning-paths/${id}`);
  return response.data;
};

export const updateLearningPath = async (id, pathData) => {
  const response = await api.put(`/learning-paths/${id}`, pathData);
  return response.data;
};

export const deleteLearningPath = async (id) => {
  const response = await api.delete(`/learning-paths/${id}`);
  return response.data;
};