import { useState } from 'react';
import { Play, Code, CheckCircle, AlertTriangle, Terminal, XCircle, FileText, Send, SquareTerminal } from 'lucide-react';
import './App.css';

const API_BASE_URL = 'http://localhost:8000/api/v1/evaluation';

function App() {
  const [problemStatement, setProblemStatement] = useState('Write a function `add(a, b)` that takes two integers as arguments and returns their sum.\nYour program should read the integers from standard input and print the result.');
  const [code, setCode] = useState('def add(a, b):\n    # write your logic here\n    pass\n\nif __name__ == "__main__":\n    a = int(input())\n    b = int(input())\n    print(add(a, b))');
  const [customInput, setCustomInput] = useState('5\n7');
  const [activeTab, setActiveTab] = useState('input'); // 'input', 'output', 'results'
  
  // States for Execution (Run)
  const [isRunning, setIsRunning] = useState(false);
  const [runOutput, setRunOutput] = useState('');
  
  // States for Evaluation
  const [isEvaluating, setIsEvaluating] = useState(false);
  const [evalResult, setEvalResult] = useState(null);
  const [evalError, setEvalError] = useState(null);

  // RUN CODE (Synchronous execution)
  const handleRun = async () => {
    if (!code.trim()) return;
    setIsRunning(true);
    setRunOutput('');
    setActiveTab('output');

    try {
      const response = await fetch(`${API_BASE_URL}/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          code_snippet: code,
          input_data: customInput
        })
      });

      if (!response.ok) throw new Error('Failed to execute code');
      const data = await response.json();
      setRunOutput(data.output || "Program finished with no output.");
    } catch (err) {
      setRunOutput(`Execution Error: ${err.message}`);
    } finally {
      setIsRunning(false);
    }
  };

  // EVALUATE CODE (Asynchronous grading)
  const handleEvaluate = async () => {
    if (!code.trim()) return;
    setIsEvaluating(true);
    setEvalResult(null);
    setEvalError(null);
    setActiveTab('results');

    try {
      const response = await fetch(`${API_BASE_URL}/submit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          student_id: 'guest_001',
          exam_id: 'python_demo_101',
          problem_statement: problemStatement,
          code_snippet: code
        })
      });

      if (!response.ok) throw new Error('Failed to submit code for evaluation');
      const data = await response.json();
      pollResults(data.submission_id);
    } catch (err) {
      setEvalError(err.message);
      setIsEvaluating(false);
    }
  };

  const pollResults = async (submissionId) => {
    try {
      await new Promise(r => setTimeout(r, 1000));
      const response = await fetch(`${API_BASE_URL}/results?submission_id=${submissionId}`);
      if (!response.ok) throw new Error('Failed to fetch results');
      
      const data = await response.json();
      if (data.status === 'completed' || data.status === 'failed') {
        setEvalResult(data);
        setIsEvaluating(false);
      } else {
        setTimeout(() => pollResults(submissionId), 2000);
      }
    } catch (err) {
      setEvalError(err.message);
      setIsEvaluating(false);
    }
  };

  return (
    <div className="app-layout animate-fade-in">
      <nav className="navbar glass-panel">
        <div className="logo-container">
          <SquareTerminal size={28} className="text-gradient" />
          <h2>Automated<span className="text-gradient">Evaluator</span></h2>
        </div>
        <div className="nav-actions">
          <button className="btn-secondary" onClick={handleRun} disabled={isRunning || isEvaluating}>
            <Play size={16} /> {isRunning ? "Running..." : "Run Code"}
          </button>
          <button className="btn-primary" onClick={handleEvaluate} disabled={isRunning || isEvaluating}>
            <Send size={16} /> {isEvaluating ? "Evaluating..." : "Evaluate"}
          </button>
        </div>
      </nav>

      <main className="split-pane">
        {/* LEFT PANEL: Problem Statement */}
        <section className="problem-panel glass-panel">
          <div className="panel-header">
            <FileText size={18} color="var(--accent-color)" />
            <h3>Problem Description</h3>
          </div>
          <div className="panel-content" style={{ display: 'flex', flexDirection: 'column', flex: 1, padding: 0 }}>
            <textarea 
              className="problem-textarea"
              style={{ flex: 1, width: '100%', border: 'none', background: 'rgba(0,0,0,0.4)', padding: '1.5rem', color: '#e2e8f0', resize: 'none', outline: 'none', fontFamily: 'inherit', fontSize: '1rem', lineHeight: '1.6' }}
              value={problemStatement}
              onChange={(e) => setProblemStatement(e.target.value)}
              placeholder="Paste or type the problem statement/rubric here..."
            />
          </div>
        </section>

        {/* RIGHT PANEL: Editor & Console */}
        <section className="workspace-panel">
          
          {/* EDITOR */}
          <div className="editor-container glass-panel">
            <div className="panel-header">
              <Code size={18} color="var(--accent-color)" />
              <h3>solution.py</h3>
            </div>
            <textarea 
              className="code-editor full-height"
              value={code}
              onChange={(e) => setCode(e.target.value)}
              spellCheck="false"
            />
          </div>

          {/* CONSOLE */}
          <div className="console-container glass-panel">
            <div className="console-tabs">
              <button 
                className={`tab ${activeTab === 'input' ? 'active' : ''}`}
                onClick={() => setActiveTab('input')}
              >Custom Input</button>
              <button 
                className={`tab ${activeTab === 'output' ? 'active' : ''}`}
                onClick={() => setActiveTab('output')}
              >Output</button>
              <button 
                className={`tab ${activeTab === 'results' ? 'active' : ''}`}
                onClick={() => setActiveTab('results')}
              >Evaluation Results</button>
            </div>

            <div className="console-content">
              {/* TAB 1: INPUT */}
              {activeTab === 'input' && (
                <textarea 
                  className="input-textarea"
                  value={customInput}
                  onChange={(e) => setCustomInput(e.target.value)}
                  placeholder="Enter inputs here separated by newlines..."
                />
              )}

              {/* TAB 2: OUTPUT */}
              {activeTab === 'output' && (
                <div className="output-display">
                  {isRunning ? (
                    <div className="animate-pulse">Executing code...</div>
                  ) : runOutput ? (
                    <pre>{runOutput}</pre>
                  ) : (
                    <span style={{color: 'var(--text-muted)'}}>Run the code to see output here.</span>
                  )}
                </div>
              )}

              {/* TAB 3: EVALUATION RESULTS */}
              {activeTab === 'results' && (
                <div className="evaluation-display">
                  {isEvaluating && <div className="animate-pulse">Running full test suite and LLM evaluation...</div>}
                  
                  {evalError && <div style={{color: 'var(--error-color)'}}>Error: {evalError}</div>}
                  
                  {!isEvaluating && !evalResult && !evalError && (
                    <span style={{color: 'var(--text-muted)'}}>Click "Evaluate" to submit your code for grading.</span>
                  )}

                  {!isEvaluating && evalResult && evalResult.score && (
                    <div className="score-summary animate-fade-in">
                      <div className="score-row">
                        <div className="score-badge">
                          <span>Correctness</span>
                          <strong>{evalResult.score.correctness}/10</strong>
                        </div>
                        <div className="score-badge">
                          <span>Quality</span>
                          <strong>{evalResult.score.code_quality}/10</strong>
                        </div>
                        <div className="score-badge">
                          <span>Complexity</span>
                          <strong>{evalResult.score.complexity}/10</strong>
                        </div>
                      </div>
                      <div className="feedback-block">
                        <strong>AI Feedback: </strong>
                        {evalResult.score.feedback}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>

        </section>
      </main>
    </div>
  );
}

export default App;
