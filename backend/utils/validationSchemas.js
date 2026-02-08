const Joi = require('joi');

/**
 * Validation schemas for AI-generated learning path data
 * Ensures all data from agents meets quality standards before saving to DB
 */

// Schema for individual topic
const topicSchema = Joi.object({
  topic: Joi.string().required().min(3).max(200),
  learning_objectives: Joi.array()
    .items(Joi.string().min(5).max(300))
    .min(1)
    .required(),
  estimated_hours: Joi.number().positive().required(),
});

// Schema for individual module
const moduleSchema = Joi.object({
  module_number: Joi.number().positive().required(),
  title: Joi.string().required().min(3).max(200),
  description: Joi.string().required().min(10).max(1000),
  estimated_hours: Joi.number().positive().required(),
  topics: Joi.array()
    .items(topicSchema)
    .min(1)
    .required(),
  milestone_project: Joi.string().min(10).max(500),
  prerequisites: Joi.array().items(Joi.string()),
});

// Schema for curriculum
const curriculumSchema = Joi.object({
  skill: Joi.string().required().min(2).max(200),
  total_modules: Joi.number().positive().required(),
  estimated_total_hours: Joi.number().positive().required(),
  modules: Joi.array()
    .items(moduleSchema)
    .min(1)
    .max(20)
    .required(),
  goal_data: Joi.object().optional(),
  difficulty_assessment: Joi.object().optional(),
  time_estimate: Joi.object().optional(),
});

// Schema for individual resource
const resourceSchema = Joi.object({
  title: Joi.string().required().min(3).max(300),
  source: Joi.string().required().min(2).max(100),
  type: Joi.string().optional().max(100),
  description: Joi.string().required().min(10).max(500),
  url_hint: Joi.string().optional().max(200),
  year: Joi.number().min(2000).max(2100).optional(),
  has_exercises: Joi.boolean().optional(),
  is_free: Joi.boolean().optional(),
  difficulty: Joi.string().optional().max(50),
  quality_score: Joi.number().min(0).max(10).optional(),
  quality_tier: Joi.string().optional(),
  recommendation: Joi.string().optional(),
  module: Joi.string().allow(null).optional(),
});

// Schema for resources collection
const resourcesSchema = Joi.object({
  module: Joi.string().optional(),
  resources: Joi.array()
    .items(resourceSchema)
    .min(1)
    .required(),
  total_found: Joi.number().positive().required(),
  high_quality_count: Joi.number().min(0).required(),
  error: Joi.string().optional(),
});

// Schema for schedule session
const sessionSchema = Joi.object({
  time: Joi.string().required().max(50),
  duration_hours: Joi.number().positive().allow(0).optional(),
  activity: Joi.string().required().min(5).max(300),
  module: Joi.string().optional().max(100),
  type: Joi.string()
    .valid('learning', 'practice', 'review', 'project', 'break')
    .optional(),
});

// Schema for schedule day
const dayScheduleSchema = Joi.object({
  day: Joi.string()
    .valid('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday')
    .required(),
  sessions: Joi.array()
    .items(sessionSchema)
    .optional(),
});

// Schema for weekly breakdown
const weeklyBreakdownSchema = Joi.object({
  learning_hours: Joi.number().min(0).required(),
  practice_hours: Joi.number().min(0).required(),
  review_hours: Joi.number().min(0).required(),
  project_hours: Joi.number().min(0).required(),
});

// Schema for schedule
const scheduleSchema = Joi.object({
  weekly_hours: Joi.number().positive().required(),
  sessions_per_week: Joi.number().positive().required(),
  schedule: Joi.array()
    .items(dayScheduleSchema)
    .min(1)
    .required(),
  weekly_breakdown: weeklyBreakdownSchema.optional(),
  curriculum: Joi.string().optional(),
  created_date: Joi.string().optional(),
  session_length: Joi.number().positive().optional(),
  error: Joi.string().optional(),
});

// Schema for goal analysis
const goalAnalysisSchema = Joi.object({
  skill: Joi.string().required().min(2).max(200),
  level: Joi.string()
    .valid('beginner', 'intermediate', 'advanced')
    .required(),
  motivation: Joi.string().allow(null).optional().max(500),
  specific_interests: Joi.array()
    .items(Joi.string().max(100))
    .optional(),
  needs_clarification: Joi.boolean().optional(),
  target_outcome: Joi.string().allow(null).optional().max(500),
  learning_style: Joi.string().allow(null).optional().max(100),
});

// Schema for complete learning path
const learningPathSchema = Joi.object({
  title: Joi.string().required().min(3).max(300),
  description: Joi.string().required().min(10).max(2000),
  goalAnalysis: goalAnalysisSchema.required(),
  curriculum: Joi.array()
    .items(moduleSchema)
    .min(1)
    .required(),
  resources: Joi.array()
    .items(resourceSchema)
    .optional(),
  schedule: scheduleSchema.required(),
  tags: Joi.array()
    .items(Joi.string().max(50))
    .optional(),
  status: Joi.string()
    .valid('draft', 'generating', 'active', 'paused', 'completed', 'archived')
    .default('active'),
});

/**
 * Validation functions
 */

const validateCurriculum = (data) => {
  const { error, value } = curriculumSchema.validate(data, {
    abortEarly: false,
    stripUnknown: true,
  });

  if (error) {
    const details = error.details.map(d => ({
      field: d.path.join('.'),
      message: d.message,
    }));
    throw new Error(`Curriculum validation failed: ${JSON.stringify(details)}`);
  }

  return value;
};

const validateResources = (data) => {
  const { error, value } = resourcesSchema.validate(data, {
    abortEarly: false,
    stripUnknown: true,
  });

  if (error) {
    const details = error.details.map(d => ({
      field: d.path.join('.'),
      message: d.message,
    }));
    throw new Error(`Resources validation failed: ${JSON.stringify(details)}`);
  }

  return value;
};

const validateSchedule = (data) => {
  const { error, value } = scheduleSchema.validate(data, {
    abortEarly: false,
    stripUnknown: true,
  });

  if (error) {
    const details = error.details.map(d => ({
      field: d.path.join('.'),
      message: d.message,
    }));
    throw new Error(`Schedule validation failed: ${JSON.stringify(details)}`);
  }

  return value;
};

const validateGoalAnalysis = (data) => {
  const { error, value } = goalAnalysisSchema.validate(data, {
    abortEarly: false,
    stripUnknown: true,
  });

  if (error) {
    const details = error.details.map(d => ({
      field: d.path.join('.'),
      message: d.message,
    }));
    throw new Error(`Goal analysis validation failed: ${JSON.stringify(details)}`);
  }

  return value;
};

const validateLearningPath = (data) => {
  const { error, value } = learningPathSchema.validate(data, {
    abortEarly: false,
    stripUnknown: true,
  });

  if (error) {
    const details = error.details.map(d => ({
      field: d.path.join('.'),
      message: d.message,
    }));
    throw new Error(`Learning path validation failed: ${JSON.stringify(details)}`);
  }

  return value;
};

module.exports = {
  validateCurriculum,
  validateResources,
  validateSchedule,
  validateGoalAnalysis,
  validateLearningPath,
  // Export schemas for custom validation
  curriculumSchema,
  resourcesSchema,
  scheduleSchema,
  goalAnalysisSchema,
  learningPathSchema,
};
