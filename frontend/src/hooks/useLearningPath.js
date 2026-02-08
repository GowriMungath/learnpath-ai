import { useState } from 'react';
import api from '../services/api';

/**
 * Custom hook for learning path operations
 * Handles create, read, update, delete operations
 */
export const useLearningPath = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);

  // Update learning path
  const updatePath = async (pathId, updates) => {
    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      const response = await api.put(`/learning-paths/${pathId}`, updates);
      setSuccess('Learning path updated successfully');
      return response.data;
    } catch (err) {
      const errorMessage = err.response?.data?.message || 'Failed to update learning path';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  // Delete learning path
  const deletePath = async (pathId) => {
    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      const response = await api.delete(`/learning-paths/${pathId}`);
      setSuccess('Learning path deleted successfully');
      return response.data;
    } catch (err) {
      const errorMessage = err.response?.data?.message || 'Failed to delete learning path';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  // Clear messages
  const clearMessages = () => {
    setError(null);
    setSuccess(null);
  };

  return {
    loading,
    error,
    success,
    updatePath,
    deletePath,
    clearMessages,
  };
};
