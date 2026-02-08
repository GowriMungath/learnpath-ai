import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getLearningPathById } from '../../services/auth';
import { 
  BookOpen, Clock, Target, Calendar, TrendingUp, 
  ChevronRight, Loader, ArrowLeft, PlayCircle, Edit2, Trash2
} from 'lucide-react';
import EditPathModal from './EditPathModal';
import DeleteConfirmModal from './DeleteConfirmModal';

const PathDetails = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [path, setPath] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [isEditOpen, setIsEditOpen] = useState(false);
  const [isDeleteOpen, setIsDeleteOpen] = useState(false);

  useEffect(() => {
    fetchPath();
  }, [id]);

  const fetchPath = async () => {
    try {
      setLoading(true);
      const data = await getLearningPathById(id);
      setPath(data);
    } catch (err) {
      setError('Failed to load learning path');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleEditSuccess = () => {
    fetchPath();
  };

  const handleDeleteSuccess = () => {
    navigate('/dashboard');
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <Loader className="w-8 h-8 text-primary-600 animate-spin" />
      </div>
    );
  }

  if (error || !path) {
    return (
      <div className="min-h-screen bg-gray-50 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="bg-white rounded-xl shadow-sm border border-red-200 p-8 text-center">
            <p className="text-red-600 mb-4">{error}</p>
            <button
              onClick={() => navigate('/dashboard')}
              className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
            >
              Back to Dashboard
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-gradient-to-r from-primary-600 to-primary-700 text-white py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <button
            onClick={() => navigate('/dashboard')}
            className="flex items-center text-primary-100 hover:text-white mb-4 transition"
          >
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back to Dashboard
          </button>
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <h1 className="text-4xl font-bold mb-2">{path.title}</h1>
              <p className="text-primary-100 text-lg">{path.description}</p>
              
              {/* Tags */}
              {path.tags && path.tags.length > 0 && (
                <div className="flex flex-wrap gap-2 mt-4">
                  {path.tags.map((tag, index) => (
                    <span
                      key={index}
                      className="px-3 py-1 bg-white/20 backdrop-blur-sm text-white text-sm rounded-full"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              )}
            </div>
            
            {/* Action Buttons */}
            <div className="flex gap-2 ml-4">
              <button
                onClick={() => setIsEditOpen(true)}
                className="flex items-center gap-2 px-4 py-2 bg-white/20 hover:bg-white/30 text-white rounded-lg transition"
              >
                <Edit2 size={18} />
                Edit
              </button>
              <button
                onClick={() => setIsDeleteOpen(true)}
                className="flex items-center gap-2 px-4 py-2 bg-red-500/20 hover:bg-red-500/30 text-white rounded-lg transition"
              >
                <Trash2 size={18} />
                Delete
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Progress</p>
                <p className="text-2xl font-bold text-gray-900">
                  {path.progress?.completionPercentage || 0}%
                </p>
              </div>
              <Target className="w-8 h-8 text-blue-500" />
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Modules</p>
                <p className="text-2xl font-bold text-gray-900">
                  {path.curriculum?.length || 0}
                </p>
              </div>
              <BookOpen className="w-8 h-8 text-green-500" />
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Resources</p>
                <p className="text-2xl font-bold text-gray-900">
                  {path.resources?.length || 0}
                </p>
              </div>
              <PlayCircle className="w-8 h-8 text-purple-500" />
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Status</p>
                <p className="text-2xl font-bold text-gray-900 capitalize">
                  {path.status}
                </p>
              </div>
              <TrendingUp className="w-8 h-8 text-orange-500" />
            </div>
          </div>
        </div>

        {/* Curriculum Section */}
        {path.curriculum && path.curriculum.length > 0 && (
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-8 mb-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Curriculum</h2>
            <div className="space-y-4">
              {path.curriculum.map((module, index) => (
                <div
                  key={index}
                  className="border border-gray-200 rounded-lg p-6 hover:shadow-md transition"
                >
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex-1">
                      <div className="flex items-center mb-2">
                        <span className="inline-flex items-center justify-center w-8 h-8 bg-primary-100 text-primary-700 rounded-full text-sm font-semibold mr-3">
                          {module.module_number}
                        </span>
                        <h3 className="text-lg font-semibold text-gray-900">
                          {module.title}
                        </h3>
                      </div>
                      <p className="text-gray-600 text-sm ml-11">{module.description}</p>
                    </div>
                    <div className="flex items-center text-sm text-gray-500 ml-4">
                      <Clock className="w-4 h-4 mr-1" />
                      {module.estimated_hours}h
                    </div>
                  </div>

                  {/* Topics */}
                  {module.topics && module.topics.length > 0 && (
                    <div className="ml-11 mt-4">
                      <p className="text-sm font-medium text-gray-700 mb-2">Topics:</p>
                      <div className="flex flex-wrap gap-2">
                        {module.topics.map((topic, topicIndex) => (
                          <span
                            key={topicIndex}
                            className="px-3 py-1 bg-gray-100 text-gray-700 text-xs rounded-md"
                          >
                            {typeof topic === 'string' ? topic : topic.topic}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Milestone Project */}
                  {module.milestone_project && (
                    <div className="ml-11 mt-4 p-4 bg-blue-50 rounded-lg">
                      <p className="text-sm font-medium text-blue-900 mb-1">
                        🎯 Milestone Project
                      </p>
                      <p className="text-sm text-blue-700">{module.milestone_project}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Resources Section */}
        {path.resources && path.resources.length > 0 && (
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-8 mb-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Resources</h2>
            <div className="space-y-4">
              {path.resources.map((resource, index) => (
                <div
                  key={index}
                  className="border border-gray-200 rounded-lg p-6 hover:shadow-md transition"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h3 className="text-lg font-semibold text-gray-900 mb-2">
                        {resource.title}
                      </h3>
                      <p className="text-sm text-gray-600 mb-3">{resource.description}</p>
                      <div className="flex flex-wrap gap-2">
                        <span className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded">
                          {resource.type}
                        </span>
                        {resource.difficulty && (
                          <span className="px-2 py-1 bg-green-100 text-green-700 text-xs rounded">
                            {resource.difficulty}
                          </span>
                        )}
                        {resource.is_free && (
                          <span className="px-2 py-1 bg-purple-100 text-purple-700 text-xs rounded">
                            Free
                          </span>
                        )}
                        {resource.quality_score && (
                          <span className="px-2 py-1 bg-yellow-100 text-yellow-700 text-xs rounded">
                            ⭐ {resource.quality_score}/10
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Schedule Section */}
        {path.schedule?.schedule && (
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">
              <Calendar className="inline w-6 h-6 mr-2" />
              Study Schedule
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {path.schedule.schedule.map((day, index) => (
                <div key={index} className="border border-gray-200 rounded-lg p-4">
                  <h3 className="font-semibold text-gray-900 mb-2">{day.day}</h3>
                  {day.sessions && day.sessions.length > 0 ? (
                    <div className="space-y-2">
                      {day.sessions.map((session, sessionIndex) => (
                        <div key={sessionIndex} className="text-sm">
                          <p className="text-gray-600">
                            <Clock className="inline w-3 h-3 mr-1" />
                            {session.time} - {session.duration_hours}h
                          </p>
                          <p className="text-gray-700 mt-1">{session.activity}</p>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-sm text-gray-400">Rest day</p>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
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
    </div>
  );
};

export default PathDetails;