const express = require('express');
const router = express.Router();
const {
  createLearningPath,
  getLearningPaths,
  getLearningPathById,
  updateLearningPath,
  deleteLearningPath,
} = require('../controllers/learningPathController');
const { protect } = require('../middleware/auth');

// All routes are protected (require authentication)
router.post('/', protect, createLearningPath);
router.get('/', protect, getLearningPaths);
router.get('/:id', protect, getLearningPathById);
router.put('/:id', protect, updateLearningPath);
router.delete('/:id', protect, deleteLearningPath);

module.exports = router;