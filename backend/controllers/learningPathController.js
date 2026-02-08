const LearningPath = require('../models/LearningPath');
const User = require('../models/User');
const { createCompleteLearningPath } = require('../services/pythonBridge');
const {
  validateCurriculum,
  validateResources,
  validateSchedule,
  validateGoalAnalysis,
} = require('../utils/validationSchemas');

// @desc    Create new learning path with AI agents
// @route   POST /api/learning-paths
// @access  Private
const createLearningPath = async (req, res) => {
  try {
    console.log('[API] Creating learning path with AI agents...');
    
    // Execute all agents to generate learning path
    const agentResults = await createCompleteLearningPath({
      goal: req.body.goal,
      currentLevel: req.body.currentLevel || 'beginner',
      timeAvailable: req.body.timeAvailable || 12,
      preferences: req.body.preferences || {},
      learningStyle: req.body.learningStyle || 'mixed',
      availableHours: req.body.availableHours || 2,
      startDate: req.body.startDate || new Date().toISOString(),
    });

    console.log('[API] Validating AI-generated data...');

    // Validate all AI outputs before saving
    try {
      const validatedGoal = validateGoalAnalysis(agentResults.goalAnalysis);
      const validatedCurriculum = validateCurriculum(agentResults.curriculum);
      
      // Validate schedule but don't fail on errors - just log them
      let validatedSchedule = agentResults.schedule;
      try {
        validatedSchedule = validateSchedule(agentResults.schedule);
      } catch (scheduleError) {
        console.warn('[API] Schedule validation warning:', scheduleError.message);
        // Use original schedule if validation fails
        validatedSchedule = agentResults.schedule;
      }
      
      // Resources are optional
      let validatedResources = agentResults.resources;
      if (validatedResources && Object.keys(validatedResources).length > 0) {
        try {
          validatedResources = validateResources(validatedResources);
        } catch (resourceError) {
          console.warn('[API] Resource validation warning:', resourceError.message);
          // Don't fail on resource validation, just log warning
          validatedResources = agentResults.resources;
        }
      }

      console.log('[API] Validation passed, saving to database...');

      // Create learning path with validated agent results
      const learningPath = await LearningPath.create({
        user: req.user._id,
        title: req.body.title || `Learn ${req.body.goal}`,
        description: req.body.description || `Personalized learning path for ${req.body.goal}`,
        goalAnalysis: validatedGoal,
        curriculum: validatedCurriculum.modules || validatedCurriculum,
        resources: validatedResources.resources || validatedResources,
        schedule: validatedSchedule,
        tags: req.body.tags || [req.body.goal],
        status: 'active',
      });

      // Update user statistics
      await User.findByIdAndUpdate(req.user._id, {
        $inc: { 'statistics.totalPathsCreated': 1 }
      });

      console.log('[API] Learning path created successfully!');
      res.status(201).json(learningPath);
    } catch (validationError) {
      console.error('[API] Validation error:', validationError.message);
      res.status(400).json({
        message: 'AI output validation failed',
        error: validationError.message,
      });
    }
    
  } catch (error) {
    console.error('[API] Error creating learning path:', error);
    res.status(500).json({ 
      message: 'Failed to create learning path',
      error: error.message 
    });
  }
};


// @desc    Get all learning paths for logged-in user
// @route   GET /api/learning-paths
// @access  Private
const getLearningPaths = async (req, res) => {
  try {
    const learningPaths = await LearningPath.find({ user: req.user._id })
      .sort({ createdAt: -1 }); // Newest first

    res.json(learningPaths);
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

// @desc    Get single learning path by ID
// @route   GET /api/learning-paths/:id
// @access  Private
const getLearningPathById = async (req, res) => {
  try {
    const learningPath = await LearningPath.findById(req.params.id);

    if (!learningPath) {
      return res.status(404).json({ message: 'Learning path not found' });
    }

    // Check if user owns this learning path
    if (learningPath.user.toString() !== req.user._id.toString()) {
      return res.status(403).json({ message: 'Not authorized to access this learning path' });
    }

    res.json(learningPath);
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

// @desc    Update learning path
// @route   PUT /api/learning-paths/:id
// @access  Private
const updateLearningPath = async (req, res) => {
  try {
    const learningPath = await LearningPath.findById(req.params.id);

    if (!learningPath) {
      return res.status(404).json({ message: 'Learning path not found' });
    }

    // Check if user owns this learning path
    if (learningPath.user.toString() !== req.user._id.toString()) {
      return res.status(403).json({ message: 'Not authorized to update this learning path' });
    }

    // Validate input - only allow specific fields to be updated
    const allowedFields = ['title', 'description', 'tags', 'status', 'progress'];
    const updates = {};
    
    Object.keys(req.body).forEach(key => {
      if (allowedFields.includes(key)) {
        updates[key] = req.body[key];
      }
    });

    // Validate title if provided
    if (updates.title && typeof updates.title !== 'string') {
      return res.status(400).json({ message: 'Title must be a string' });
    }

    // Validate status if provided
    if (updates.status && !['draft', 'active', 'paused', 'completed', 'archived'].includes(updates.status)) {
      return res.status(400).json({ message: 'Invalid status value' });
    }

    // Update the learning path
    const updatedPath = await LearningPath.findByIdAndUpdate(
      req.params.id,
      updates,
      { new: true, runValidators: true }
    );

    console.log('[API] Learning path updated successfully!');
    res.json({
      message: 'Learning path updated successfully',
      data: updatedPath
    });
  } catch (error) {
    console.error('[API] Error updating learning path:', error);
    res.status(500).json({ 
      message: 'Failed to update learning path',
      error: error.message 
    });
  }
};

// @desc    Delete learning path
// @route   DELETE /api/learning-paths/:id
// @access  Private
const deleteLearningPath = async (req, res) => {
  try {
    const learningPath = await LearningPath.findById(req.params.id);

    if (!learningPath) {
      return res.status(404).json({ message: 'Learning path not found' });
    }

    // Check if user owns this learning path
    if (learningPath.user.toString() !== req.user._id.toString()) {
      return res.status(403).json({ message: 'Not authorized to delete this learning path' });
    }

    // Delete the learning path
    await LearningPath.findByIdAndDelete(req.params.id);

    // Update user statistics
    await User.findByIdAndUpdate(req.user._id, {
      $inc: { 'statistics.totalPathsCreated': -1 }
    });

    console.log('[API] Learning path deleted successfully!');
    res.json({ 
      message: 'Learning path deleted successfully',
      id: req.params.id
    });
  } catch (error) {
    console.error('[API] Error deleting learning path:', error);
    res.status(500).json({ 
      message: 'Failed to delete learning path',
      error: error.message 
    });
  }
};

module.exports = {
  createLearningPath,
  getLearningPaths,
  getLearningPathById,
  updateLearningPath,
  deleteLearningPath,
};