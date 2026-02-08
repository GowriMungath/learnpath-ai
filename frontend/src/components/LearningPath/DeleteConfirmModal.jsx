import React from 'react';
import { AlertTriangle } from 'lucide-react';
import { useLearningPath } from '../../hooks/useLearningPath';

/**
 * Modal component for confirming deletion of learning path
 */
const DeleteConfirmModal = ({ path, isOpen, onClose, onSuccess }) => {
  const { loading, error, deletePath } = useLearningPath();

  // Handle delete confirmation
  const handleConfirmDelete = async () => {
    try {
      await deletePath(path._id);
      // Call success callback after a short delay
      setTimeout(() => {
        onSuccess();
        onClose();
      }, 500);
    } catch (err) {
      // Error is handled by the hook
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg shadow-xl max-w-sm w-full">
        {/* Header with warning icon */}
        <div className="flex items-center gap-3 p-6 border-b bg-red-50">
          <AlertTriangle size={24} className="text-red-600" />
          <h2 className="text-lg font-bold text-gray-900">Delete Learning Path?</h2>
        </div>

        {/* Content */}
        <div className="p-6 space-y-4">
          <p className="text-gray-700">
            Are you sure you want to delete <strong>{path?.title}</strong>?
          </p>
          <p className="text-sm text-gray-600">
            This action cannot be undone. All progress and data associated with this learning path will be permanently deleted.
          </p>

          {/* Error Message */}
          {error && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
              {error}
            </div>
          )}
        </div>

        {/* Buttons */}
        <div className="flex gap-3 p-6 border-t bg-gray-50">
          <button
            onClick={onClose}
            className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-100 font-medium"
            disabled={loading}
          >
            Cancel
          </button>
          <button
            onClick={handleConfirmDelete}
            className="flex-1 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 font-medium disabled:bg-gray-400"
            disabled={loading}
          >
            {loading ? 'Deleting...' : 'Delete'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default DeleteConfirmModal;
