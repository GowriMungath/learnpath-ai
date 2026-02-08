const { spawn } = require('child_process');
const path = require('path');

const PYTHON_PATH = process.env.PYTHON_PATH || 'python3';
const PROJECT_ROOT = path.join(__dirname, '../../');

const executeAgent = (agentType, data, retries = 2) => {
  return new Promise((resolve, reject) => {
    console.log(`[Python Bridge] Executing ${agentType} agent...`);
    
    const python = spawn(PYTHON_PATH, [
      path.join(PROJECT_ROOT, 'agent_runner.py'),
      agentType,
      JSON.stringify(data),
    ]);

    let result = '';
    let errorOutput = '';

    python.stdout.on('data', (data) => {
      result += data.toString();
    });

    python.stderr.on('data', (data) => {
      errorOutput += data.toString();
      console.log(`[Python Bridge] Log: ${data.toString().trim()}`);
    });

    python.on('close', async (code) => {
      if (code === 0) {
        try {
          const parsedResult = JSON.parse(result);
          
          if (parsedResult.error && retries > 0) {
            if (errorOutput.includes('503') || errorOutput.includes('UNAVAILABLE') || errorOutput.includes('overloaded')) {
              console.log(`[Python Bridge] ⚠️  API overloaded, retrying ${agentType}... (${retries} retries left)`);
              await new Promise(resolve => setTimeout(resolve, 3000));
              
              try {
                const retryResult = await executeAgent(agentType, data, retries - 1);
                resolve(retryResult);
              } catch (retryError) {
                console.log(`[Python Bridge] Retry failed, using fallback result`);
                resolve(parsedResult);
              }
              return;
            }
          }
          
          console.log(`[Python Bridge] ${agentType} completed successfully`);
          resolve(parsedResult);
        } catch (error) {
          reject(new Error(`Failed to parse agent output: ${error.message}\nOutput: ${result}`));
        }
      } else {
        if (retries > 0 && (errorOutput.includes('503') || errorOutput.includes('UNAVAILABLE'))) {
          console.log(`[Python Bridge] ⚠️  API error, retrying ${agentType}... (${retries} retries left)`);
          setTimeout(async () => {
            try {
              const retryResult = await executeAgent(agentType, data, retries - 1);
              resolve(retryResult);
            } catch (retryError) {
              reject(retryError);
            }
          }, 3000);
        } else {
          reject(new Error(`Agent execution failed with code ${code}: ${errorOutput}`));
        }
      }
    });

    python.on('error', (error) => {
      reject(new Error(`Failed to start Python process: ${error.message}`));
    });
  });
};

const createCompleteLearningPath = async (userInput) => {
  try {
    console.log('[Python Bridge] Starting agent execution pipeline...');

    // Step 1: Goal Analyzer
    console.log('[Python Bridge] Running Goal Analyzer...');
    const goalAnalysis = await executeAgent('goal_analyzer', {
      goal: userInput.goal,
      currentLevel: userInput.currentLevel || 'beginner',
      timeAvailable: userInput.timeAvailable || 12,
    });

    // Step 2: Curriculum Designer
    console.log('[Python Bridge] Running Curriculum Designer...');
    const curriculum = await executeAgent('curriculum_designer', goalAnalysis, 2);

    // Extract curriculum data
    const curriculumData = Array.isArray(curriculum) ? curriculum[0] : curriculum;
    
    console.log('[Python Bridge] Curriculum extracted:', {
      skill: curriculumData?.skill,
      total_modules: curriculumData?.total_modules,
    });

    // Step 3: Resource Finder
    console.log('[Python Bridge] Running Resource Finder...');
    const resources = await executeAgent('resource_finder', {
      skill: curriculumData.skill,
      curriculum: curriculumData,
      learningStyle: userInput.learningStyle || 'mixed',
    });

    // Step 4: Schedule Builder
    console.log('[Python Bridge] Running Schedule Builder...');
    const schedule = await executeAgent('schedule_builder', {
      curriculum: curriculumData,
      availableHours: userInput.availableHours || 2,
      startDate: userInput.startDate || new Date().toISOString(),
    });

    console.log('[Python Bridge] All agents completed successfully!');

    return {
      goalAnalysis,
      curriculum,
      resources,
      schedule,
    };
  } catch (error) {
    console.error('[Python Bridge] Agent execution error:', error);
    throw error;
  }
};

module.exports = {
  executeAgent,
  createCompleteLearningPath,
};