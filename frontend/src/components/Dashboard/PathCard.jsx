import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Clock, Target, Edit2, Trash2 } from 'lucide-react';
import EditPathModal from '../LearningPath/EditPathModal';
import DeleteConfirmModal from '../LearningPath/DeleteConfirmModal';

const PathCard = ({ path, onPathUpdated, onPathDeleted }) => {
  const navigate = useNavigate();
  const [isEditOpen, setIsEditOpen] = useState(false);
  const [isDeleteOpen, setIsDeleteOpen] = useState(false);

  const getStatusColor = (status) => {
    const colors = {
      active: 'bg-green-100 text-green-800',
      draft: 'bg-gray-100 text-gray-800',
      paused: 'bg-yellow-100 text-yellow-800',
      completed: 'bg-blue-100 text-blue-800',
    };
    return colors[status] || colors.draft;
  };

  const handleCardClick = (e) => {
    // Don't navigate if clicking on buttons
    if (e.target.closest('button')) {
      return;
    }
    navigate(`/path/${path._id}`);
  };

  const handleEditSuccess = () => {
    if (onPathUpdated) {
      onPathUpdated();
    }
  };

  const handleDeleteSuccess = () => {
    if (onPathDeleted) {
      onPathDeleted();
    }
  };

  return (
    <>
      <div
        onClick={handleCardClick}
        className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 hover:shadow-lg transition cursor-pointer"
      >
        {/* Header */}
        <div className="flex items-start justify-between mb-4">
          <div className="flex-1">
            <h3 className="text-xl font-bold text-gray-900 mb-2">{path.title}</h3>
            <p className="text-sm text-gray-600 line-clamp-2">{path.description}</p>
          </div>
          <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(path.status)}`}>
            {path.status}
          </span>
        </div>

        {/* Tags */}
        {path.tags && path.tags.length > 0 && (
          <div className="flex flex-wrap gap-2 mb-4">
            {path.tags.slice(0, 3).map((tag, index) => (
              <span
                key={index}
                className="px-2 py-1 bg-primary-50 text-primary-700 text-xs rounded-md"
              >
                {tag}
              </span>
            ))}
            {path.tags.length > 3 && (
              <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded-md">
                +{path.tags.length - 3} more
              </span>
            )}
          </div>
        )}

        {/* Stats */}
        <div className="grid grid-cols-2 gap-4 pt-4 border-t border-gray-100">
          <div className="flex items-center space-x-2">
            <Target className="w-4 h-4 text-gray-400" />
            <div>
              <p className="text-xs text-gray-500">Progress</p>
              <p className="text-sm font-semibold text-gray-900">
                {path.progress?.completionPercentage || 0}%
              </p>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <Clock className="w-4 h-4 text-gray-400" />
            <div>
              <p className="text-xs text-gray-500">Modules</p>
              <p className="text-sm font-semibold text-gray-900">
                {path.curriculum?.length || 0}
              </p>
            </div>
          </div>
        </div>

        {/* Progress Bar */}
        <div className="mt-4">
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-primary-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${path.progress?.completionPercentage || 0}%` }}
            ></div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex gap-2 mt-4 pt-4 border-t border-gray-100">
          <button
            onClick={(e) => {
              e.stopPropagation();
              setIsEditOpen(true);
            }}
            className="flex-1 flex items-center justify-center gap-2 px-3 py-2 bg-blue-50 text-blue-600 rounded-lg hover:bg-blue-100 transition text-sm font-medium"
          >
            <Edit2 size={16} />
            Edit
          </button>
          <button
            onClick={(e) => {
              e.stopPropagation();
              setIsDeleteOpen(true);
            }}
            className="flex-1 flex items-center justify-center gap-2 px-3 py-2 bg-red-50 text-red-600 rounded-lg hover:bg-red-100 transition text-sm font-medium"
          >
            <Trash2 size={16} />
            Delete
          </button>
        </div>
      </div>

      {/* Modals */}
      <EditPathModal
        path={path}
        isOpen={isEditOpen}
        onClose={() => setIsEditOpen(false)}
        onSuccess={handleEditSuccess}
      />
      <DeleteConfirmModal
        path={path}
        isOpen={isDeleteOpen}
        onClose={() => setIsDeleteOpen(false)}
        onSuccess={handleDeleteSuccess}
      />
    </>
  );
};

export default PathCard;