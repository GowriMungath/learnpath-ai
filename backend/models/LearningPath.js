const mongoose = require('mongoose');

const learningPathSchema = new mongoose.Schema(
  {
    user: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User',
      required: true,
    },
    title: {
      type: String,
      required: [true, 'Please add a title'],
      trim: true,
    },
    description: {
      type: String,
      required: [true, 'Please add a description'],
    },
    goalAnalysis: {
      type: Object,
      default: {},
    },
    curriculum: {
      type: Array,
      default: [],
    },
    resources: {
      type: Array,
      default: [],
    },
    schedule: {
      type: Object,
      default: {},
    },
    progress: {
      completedModules: [Number],
      currentModule: {
        type: Number,
        default: 1,
      },
      completionPercentage: {
        type: Number,
        default: 0,
      },
    },
    status: {
      type: String,
      enum: ['draft', 'generating', 'active', 'paused', 'completed', 'archived'],
      default: 'draft',
    },
    tags: [String],
  },
  {
    timestamps: true,
  }
);

module.exports = mongoose.model('LearningPath', learningPathSchema);