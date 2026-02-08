import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { createLearningPath } from '../../services/auth';
import { BookOpen, Loader, CheckCircle2, AlertCircle } from 'lucide-react';

const CreatePath = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [formData, setFormData] = useState({
    goal: '',
    title: '',
    currentLevel: 'beginner',
    timeAvailable: 12,
    learningStyle: 'mixed',
    availableHours: 2,
    tags: '',
  });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
    setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      // Convert tags string to array
      const tagsArray = formData.tags
        .split(',')
        .map((tag) => tag.trim())
        .filter((tag) => tag !== '');

      const pathData = {
        goal: formData.goal,
        title: formData.title || `Learn ${formData.goal}`,
        currentLevel: formData.currentLevel,
        timeAvailable: parseInt(formData.timeAvailable),
        learningStyle: formData.learningStyle,
        availableHours: parseInt(formData.availableHours),
        tags: tagsArray,
      };

      const result = await createLearningPath(pathData);
      navigate(`/path/${result._id}`);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to create learning path. Please try again.');
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-primary-600 rounded-full mb-4">
            <BookOpen className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Create Your Learning Path
          </h1>
          <p className="text-gray-600">
            Tell us what you want to learn and we'll create a personalized curriculum with AI
          </p>
        </div>

        {/* Form Card */}
        <div className="bg-white rounded-2xl shadow-lg p-8">
          {error && (
            <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4 flex items-start">
              <AlertCircle className="w-5 h-5 text-red-600 mr-3 flex-shrink-0 mt-0.5" />
              <p className="text-sm text-red-700">{error}</p>
            </div>
          )}

          {loading && (
            <div className="mb-6 bg-blue-50 border border-blue-200 rounded-lg p-4">
              <div className="flex items-center">
                <Loader className="w-5 h-5 text-blue-600 mr-3 animate-spin" />
                <div>
                  <p className="text-sm font-medium text-blue-900">
                    Generating your personalized learning path...
                  </p>
                  <p className="text-xs text-blue-700 mt-1">
                    Our AI agents are analyzing your goals and creating a custom curriculum. This may take 30-60 seconds.
                  </p>
                </div>
              </div>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-6">
            {/* What do you want to learn? */}
            <div>
              <label htmlFor="goal" className="block text-sm font-medium text-gray-700 mb-2">
                What do you want to learn? <span className="text-red-500">*</span>
              </label>
              <input
                type="text"
                id="goal"
                name="goal"
                value={formData.goal}
                onChange={handleChange}
                required
                disabled={loading}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent transition disabled:bg-gray-100 disabled:cursor-not-allowed"
                placeholder="e.g., React, Python, Machine Learning, Digital Marketing"
              />
            </div>

            {/* Custom Title (Optional) */}
            <div>
              <label htmlFor="title" className="block text-sm font-medium text-gray-700 mb-2">
                Custom Path Title (Optional)
              </label>
              <input
                type="text"
                id="title"
                name="title"
                value={formData.title}
                onChange={handleChange}
                disabled={loading}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent transition disabled:bg-gray-100 disabled:cursor-not-allowed"
                placeholder="e.g., Master React Development"
              />
              <p className="text-xs text-gray-500 mt-1">
                Leave blank to auto-generate: "Learn [Your Goal]"
              </p>
            </div>

            {/* Current Level */}
            <div>
              <label htmlFor="currentLevel" className="block text-sm font-medium text-gray-700 mb-2">
                Current Skill Level <span className="text-red-500">*</span>
              </label>
              <select
                id="currentLevel"
                name="currentLevel"
                value={formData.currentLevel}
                onChange={handleChange}
                disabled={loading}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent transition disabled:bg-gray-100 disabled:cursor-not-allowed"
              >
                <option value="beginner">Beginner - I'm just starting</option>
                <option value="intermediate">Intermediate - I have some experience</option>
                <option value="advanced">Advanced - I want to master it</option>
              </select>
            </div>

            {/* Time Available */}
            <div>
              <label htmlFor="timeAvailable" className="block text-sm font-medium text-gray-700 mb-2">
                How many weeks can you dedicate? <span className="text-red-500">*</span>
              </label>
              <input
                type="number"
                id="timeAvailable"
                name="timeAvailable"
                value={formData.timeAvailable}
                onChange={handleChange}
                min="1"
                max="52"
                required
                disabled={loading}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent transition disabled:bg-gray-100 disabled:cursor-not-allowed"
              />
              <p className="text-xs text-gray-500 mt-1">Recommended: 8-16 weeks for most skills</p>
            </div>

            {/* Hours per Week */}
            <div>
              <label htmlFor="availableHours" className="block text-sm font-medium text-gray-700 mb-2">
                Hours per week you can study <span className="text-red-500">*</span>
              </label>
              <input
                type="number"
                id="availableHours"
                name="availableHours"
                value={formData.availableHours}
                onChange={handleChange}
                min="1"
                max="40"
                required
                disabled={loading}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent transition disabled:bg-gray-100 disabled:cursor-not-allowed"
              />
              <p className="text-xs text-gray-500 mt-1">Be realistic! 2-5 hours/week is ideal for most people</p>
            </div>

            {/* Learning Style */}
            <div>
              <label htmlFor="learningStyle" className="block text-sm font-medium text-gray-700 mb-2">
                Preferred Learning Style <span className="text-red-500">*</span>
              </label>
              <select
                id="learningStyle"
                name="learningStyle"
                value={formData.learningStyle}
                onChange={handleChange}
                disabled={loading}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent transition disabled:bg-gray-100 disabled:cursor-not-allowed"
              >
                <option value="visual">Visual - Videos, diagrams, infographics</option>
                <option value="auditory">Auditory - Podcasts, lectures, discussions</option>
                <option value="reading">Reading - Articles, books, documentation</option>
                <option value="kinesthetic">Kinesthetic - Hands-on practice, coding</option>
                <option value="mixed">Mixed - Combination of all styles</option>
              </select>
            </div>

            {/* Tags */}
            <div>
              <label htmlFor="tags" className="block text-sm font-medium text-gray-700 mb-2">
                Tags (Optional)
              </label>
              <input
                type="text"
                id="tags"
                name="tags"
                value={formData.tags}
                onChange={handleChange}
                disabled={loading}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent transition disabled:bg-gray-100 disabled:cursor-not-allowed"
                placeholder="e.g., programming, web-dev, frontend"
              />
              <p className="text-xs text-gray-500 mt-1">Separate tags with commas</p>
            </div>

            {/* Submit Button */}
            <div className="flex gap-4 pt-4">
              <button
                type="button"
                onClick={() => navigate('/dashboard')}
                disabled={loading}
                className="flex-1 px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={loading}
                className="flex-1 bg-primary-600 hover:bg-primary-700 text-white font-medium py-3 rounded-lg transition disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
              >
                {loading ? (
                  <>
                    <Loader className="w-5 h-5 mr-2 animate-spin" />
                    Generating...
                  </>
                ) : (
                  <>
                    <CheckCircle2 className="w-5 h-5 mr-2" />
                    Create Learning Path
                  </>
                )}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default CreatePath;