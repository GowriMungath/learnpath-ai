/**
 * Validation Examples
 * Shows how to use the validation schemas
 */

const {
  validateCurriculum,
  validateResources,
  validateSchedule,
  validateGoalAnalysis,
  validateLearningPath,
} = require('./validationSchemas');

// ============================================
// EXAMPLE 1: Valid Curriculum
// ============================================
const validCurriculum = {
  skill: 'Python Programming',
  total_modules: 4,
  estimated_total_hours: 100,
  modules: [
    {
      module_number: 1,
      title: 'Python Fundamentals',
      description: 'Learn Python basics including syntax, data types, and control flow',
      estimated_hours: 20,
      topics: [
        {
          topic: 'Variables and Data Types',
          learning_objectives: ['Understand variables', 'Learn data types'],
          estimated_hours: 5,
        },
        {
          topic: 'Control Flow',
          learning_objectives: ['Learn if/else', 'Learn loops'],
          estimated_hours: 8,
        },
      ],
      milestone_project: 'Build a simple calculator',
      prerequisites: [],
    },
  ],
};

// ============================================
// EXAMPLE 2: Invalid Curriculum (will fail)
// ============================================
const invalidCurriculum = {
  skill: 'Python', // Too short? No, min is 2
  total_modules: 0, // INVALID: must be positive
  estimated_total_hours: -50, // INVALID: must be positive
  modules: [], // INVALID: must have at least 1 module
};

// ============================================
// EXAMPLE 3: Valid Resources
// ============================================
const validResources = {
  resources: [
    {
      title: 'Python for Everybody',
      source: 'Coursera',
      type: 'course',
      description: 'Comprehensive Python course for beginners',
      quality_score: 9,
      is_free: true,
      has_exercises: true,
      difficulty: 'beginner',
    },
    {
      title: 'Real Python Tutorials',
      source: 'Real Python',
      type: 'tutorial',
      description: 'In-depth Python tutorials and guides',
      quality_score: 8.5,
      is_free: false,
      has_exercises: true,
      difficulty: 'intermediate',
    },
  ],
  total_found: 2,
  high_quality_count: 2,
};

// ============================================
// EXAMPLE 4: Invalid Resources (will fail)
// ============================================
const invalidResources = {
  resources: [
    {
      title: 'Course', // Too short
      source: 'X', // Too short
      type: 'invalid_type', // INVALID: not in enum
      description: 'Short', // Too short
      quality_score: 15, // INVALID: must be 0-10
      is_free: true,
      has_exercises: true,
      difficulty: 'expert', // INVALID: not in enum
    },
  ],
  total_found: 1,
  high_quality_count: 0,
};

// ============================================
// EXAMPLE 5: Valid Schedule
// ============================================
const validSchedule = {
  weekly_hours: 10,
  sessions_per_week: 5,
  schedule: [
    {
      day: 'Monday',
      sessions: [
        {
          time: 'evening',
          duration_hours: 2,
          activity: 'Learn Python fundamentals',
          module: 'Module 1',
          type: 'learning',
        },
      ],
    },
    {
      day: 'Wednesday',
      sessions: [
        {
          time: 'evening',
          duration_hours: 2,
          activity: 'Practice Python exercises',
          module: 'Module 1',
          type: 'practice',
        },
      ],
    },
  ],
  weekly_breakdown: {
    learning_hours: 4,
    practice_hours: 4,
    review_hours: 2,
    project_hours: 0,
  },
};

// ============================================
// EXAMPLE 6: Invalid Schedule (will fail)
// ============================================
const invalidSchedule = {
  weekly_hours: -5, // INVALID: must be positive
  sessions_per_week: 0, // INVALID: must be positive
  schedule: [
    {
      day: 'InvalidDay', // INVALID: not in enum
      sessions: [
        {
          time: 'evening',
          duration_hours: -2, // INVALID: must be positive
          activity: 'X', // Too short
          module: 'Module 1',
          type: 'invalid_type', // INVALID: not in enum
        },
      ],
    },
  ],
  weekly_breakdown: {
    learning_hours: -1, // INVALID: must be >= 0
    practice_hours: 4,
    review_hours: 2,
    project_hours: 0,
  },
};

// ============================================
// EXAMPLE 7: Valid Goal Analysis
// ============================================
const validGoalAnalysis = {
  skill: 'Data Science',
  level: 'beginner',
  motivation: 'Career change to data science',
  specific_interests: ['machine learning', 'data visualization'],
  needs_clarification: false,
};

// ============================================
// EXAMPLE 8: Invalid Goal Analysis (will fail)
// ============================================
const invalidGoalAnalysis = {
  skill: 'X', // Too short
  level: 'expert', // INVALID: not in enum
  motivation: 'Career', // Too short
  specific_interests: ['a'], // Too short
  needs_clarification: 'yes', // INVALID: must be boolean
};

// ============================================
// USAGE EXAMPLES
// ============================================

/**
 * Example 1: Validate curriculum
 */
function exampleValidateCurriculum() {
  try {
    const validated = validateCurriculum(validCurriculum);
    console.log('✅ Curriculum is valid:', validated.skill);
  } catch (error) {
    console.error('❌ Curriculum validation failed:', error.message);
  }
}

/**
 * Example 2: Validate resources
 */
function exampleValidateResources() {
  try {
    const validated = validateResources(validResources);
    console.log('✅ Resources are valid, found:', validated.total_found);
  } catch (error) {
    console.error('❌ Resources validation failed:', error.message);
  }
}

/**
 * Example 3: Validate schedule
 */
function exampleValidateSchedule() {
  try {
    const validated = validateSchedule(validSchedule);
    console.log('✅ Schedule is valid, sessions per week:', validated.sessions_per_week);
  } catch (error) {
    console.error('❌ Schedule validation failed:', error.message);
  }
}

/**
 * Example 4: Validate goal analysis
 */
function exampleValidateGoalAnalysis() {
  try {
    const validated = validateGoalAnalysis(validGoalAnalysis);
    console.log('✅ Goal analysis is valid, skill:', validated.skill);
  } catch (error) {
    console.error('❌ Goal analysis validation failed:', error.message);
  }
}

/**
 * Example 5: Catch validation errors
 */
function exampleCatchErrors() {
  console.log('\n--- Testing Invalid Data ---\n');

  // Test invalid curriculum
  try {
    validateCurriculum(invalidCurriculum);
  } catch (error) {
    console.error('❌ Curriculum error:', error.message);
  }

  // Test invalid resources
  try {
    validateResources(invalidResources);
  } catch (error) {
    console.error('❌ Resources error:', error.message);
  }

  // Test invalid schedule
  try {
    validateSchedule(invalidSchedule);
  } catch (error) {
    console.error('❌ Schedule error:', error.message);
  }

  // Test invalid goal analysis
  try {
    validateGoalAnalysis(invalidGoalAnalysis);
  } catch (error) {
    console.error('❌ Goal analysis error:', error.message);
  }
}

// ============================================
// RUN EXAMPLES
// ============================================

if (require.main === module) {
  console.log('='.repeat(60));
  console.log('VALIDATION EXAMPLES');
  console.log('='.repeat(60));

  console.log('\n--- Testing Valid Data ---\n');
  exampleValidateCurriculum();
  exampleValidateResources();
  exampleValidateSchedule();
  exampleValidateGoalAnalysis();

  exampleCatchErrors();

  console.log('\n' + '='.repeat(60));
  console.log('Examples completed!');
  console.log('='.repeat(60));
}

module.exports = {
  validCurriculum,
  invalidCurriculum,
  validResources,
  invalidResources,
  validSchedule,
  invalidSchedule,
  validGoalAnalysis,
  invalidGoalAnalysis,
};
