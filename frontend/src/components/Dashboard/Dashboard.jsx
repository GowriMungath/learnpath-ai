import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getLearningPaths } from '../../services/auth';
import { useAuth } from '../../context/AuthContext';
import PathCard from './PathCard';
import StatsCard from './StatsCard';
import { BookOpen, Target, Clock, TrendingUp, PlusCircle, Loader } from 'lucide-react';

const Dashboard = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [paths, setPaths] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchPaths();
  }, []);

  const fetchPaths = async () => {
    try {
      setLoading(true);
      const data = await getLearningPaths();
      setPaths(data);
    } catch (err) {
      setError('Failed to load learning paths');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Handle path updated
  const handlePathUpdated = () => {
    fetchPaths();
  };

  // Handle path deleted
  const handlePathDeleted = () => {
    fetchPaths();
  };

  // Calculate stats
  const stats = {
    totalPaths: paths.length,
    activePaths: paths.filter((p) => p.status === 'active').length,
    completedPaths: paths.filter((p) => p.status === 'completed').length,
    totalModules: paths.reduce((acc, p) => acc + (p.curriculum?.length || 0), 0),
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <Loader className="w-8 h-8 text-primary-600 animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-gradient-to-r from-primary-600 to-primary-700 text-white py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-4xl font-bold mb-2">Welcome back, {user?.name}! 👋</h1>
          <p className="text-primary-100 text-lg">Continue your learning journey</p>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <StatsCard
            icon={BookOpen}
            title="Total Paths"
            value={stats.totalPaths}
            color="bg-blue-500"
          />
          <StatsCard
            icon={TrendingUp}
            title="Active Paths"
            value={stats.activePaths}
            color="bg-green-500"
          />
          <StatsCard
            icon={Target}
            title="Completed"
            value={stats.completedPaths}
            color="bg-purple-500"
          />
          <StatsCard
            icon={Clock}
            title="Total Modules"
            value={stats.totalModules}
            color="bg-orange-500"
          />
        </div>

        {/* Learning Paths Section */}
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-gray-900">Your Learning Paths</h2>
          <button
            onClick={() => navigate('/create-path')}
            className="flex items-center space-x-2 px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition"
          >
            <PlusCircle className="w-5 h-5" />
            <span>Create New Path</span>
          </button>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
            <p className="text-red-700">{error}</p>
          </div>
        )}

        {/* Paths Grid */}
        {paths.length === 0 ? (
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-12 text-center">
            <BookOpen className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              No learning paths yet
            </h3>
            <p className="text-gray-600 mb-6">
              Create your first AI-powered learning path to get started!
            </p>
            <button
              onClick={() => navigate('/create-path')}
              className="inline-flex items-center space-x-2 px-6 py-3 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition"
            >
              <PlusCircle className="w-5 h-5" />
              <span>Create Your First Path</span>
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {paths.map((path) => (
              <PathCard 
                key={path._id} 
                path={path}
                onPathUpdated={handlePathUpdated}
                onPathDeleted={handlePathDeleted}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;