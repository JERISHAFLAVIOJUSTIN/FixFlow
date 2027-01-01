import { useState } from "react";
import "./App.css";

const API_URL = import.meta.env.PROD
  ? "https://fixflow-wri9.onrender.com"
  : "http://127.0.0.1:8000";

function renderList(items) {
  if (!items || items.length === 0) {
    return <p className="empty-text">No details available yet.</p>;
  }

  return (
    <ul>
      {items.map((item, index) => (
        <li key={index}>
          {typeof item === "string" ? item : JSON.stringify(item)}
        </li>
      ))}
    </ul>
  );
}

function AnalysisResults({ analysis }) {
  if (!analysis) return null;

  return (
    <>
      <div className="score-card">
        <div className="score-header">
          <div>
            <h3>Requirement Completeness</h3>
            <p>Based on five requirement categories.</p>
          </div>
          <div className="score-number">
            {analysis.completeness_score ?? 0}
            <span>/100</span>
          </div>
        </div>

        <div className="score-progress">
          <div
            className="score-progress-fill"
            style={{
              width: `${analysis.completeness_percentage ?? 0}%`,
            }}
          />
        </div>

        <div className="score-breakdown">
          {Object.entries(analysis.category_scores || {}).map(
            ([category, score]) => (
              <div className="score-item" key={category}>
                <span>{category}</span>
                <strong>{score}/20</strong>
              </div>
            )
          )}
        </div>

        <p className="score-note">
          This score measures category coverage, not overall project quality.
        </p>
      </div>

      <div className="result-grid">
        <div className="result-card confirmed">
          <h3>✓ Confirmed Requirements</h3>
          {analysis.confirmed_requirements?.length ? (
            analysis.confirmed_requirements.map((item, index) => (
              <div className="requirement-item" key={index}>
                <strong>{item.category}</strong>
                {renderList(item.details)}
              </div>
            ))
          ) : (
            <p className="empty-text">No confirmed requirements yet.</p>
          )}
        </div>

        <div className="result-card missing">
          <h3>! Missing Details</h3>
          {renderList(analysis.missing_details)}
        </div>

        <div className="result-card unclear">
          <h3>? Needs Clarification</h3>
          {renderList(analysis.unclear_points)}
        </div>
      </div>
    </>
  );
}

function ConflictResults({ conflicts, checking, error }) {
  if (checking) {
    return (
      <div className="result-card">
        <h3>Checking Requirement Conflicts...</h3>
        <p>Please wait while FixFlow checks for contradictions.</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="result-card">
        <h3>Conflict Check Unavailable</h3>
        <p>{error}</p>
      </div>
    );
  }

  return (
    <div className="result-card">
      <h3>⚠ Requirement Conflict Detection</h3>

      {conflicts.length === 0 ? (
        <p className="empty-text">
          No conflicts detected by the current detection rules.
        </p>
      ) : (
        <>
          <p>
            FixFlow detected {conflicts.length} potential requirement
            conflict(s). Please review them with the client.
          </p>

          {conflicts.map((conflict, index) => (
            <div className="clarification-item" key={index}>
              <strong>
                {index + 1}. {conflict.type}
              </strong>

              <p>
                <strong>Requirement 1:</strong>{" "}
                {conflict.requirement_1}
              </p>

              <p>
                <strong>Requirement 2:</strong>{" "}
                {conflict.requirement_2}
              </p>

              <p>{conflict.explanation}</p>

              <p>
                <strong>Clarification question:</strong>{" "}
                {conflict.clarification_question}
              </p>
            </div>
          ))}
        </>
      )}
    </div>
  );
}

function App() {
  const [projectRequest, setProjectRequest] = useState("");
  const [result, setResult] = useState(null);
  const [answers, setAnswers] = useState({});
  const [brief, setBrief] = useState(null);

  const [conflicts, setConflicts] = useState([]);
  const [checkingConflicts, setCheckingConflicts] = useState(false);
  const [conflictError, setConflictError] = useState("");

  const [loading, setLoading] = useState(false);
  const [refining, setRefining] = useState(false);
  const [generatingBrief, setGeneratingBrief] = useState(false);

  const [error, setError] = useState("");

  async function checkConflicts(text) {
    setCheckingConflicts(true);
    setConflictError("");
    setConflicts([]);

    try {
      const response = await fetch(`${API_URL}/detect-conflicts`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          project_request: text,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Conflict detection failed."
        );
      }

      setConflicts(data.conflicts || []);
    } catch (err) {
      setConflictError(
        err.message || "Unable to check requirement conflicts."
      );
    } finally {
      setCheckingConflicts(false);
    }
  }

  async function analyzeProject() {
    if (!projectRequest.trim()) {
      setError("Please describe your project first.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);
    setBrief(null);
    setAnswers({});
    setConflicts([]);
    setConflictError("");

    try {
      const response = await fetch(`${API_URL}/analyze`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          project_request: projectRequest,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Analysis failed."
        );
      }

      setResult(data);

      await checkConflicts(projectRequest);
    } catch (err) {
      setError(err.message || "Unable to connect to FixFlow.");
    } finally {
      setLoading(false);
    }
  }

  async function refineProject() {
    setRefining(true);
    setError("");
    setBrief(null);

    try {
      const response = await fetch(`${API_URL}/refine`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          project_request: projectRequest,
          answers: answers,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Refinement failed."
        );
      }

      const refinedRequest = data.project_request || projectRequest;

      setProjectRequest(refinedRequest);

      setResult({
        success: true,
        project_request: refinedRequest,
        analysis: data.refined_analysis,
        original_analysis: data.original_analysis,
        client_answers: data.client_answers,
        resolved_unclear_points: data.resolved_unclear_points,
      });

      await checkConflicts(refinedRequest);
    } catch (err) {
      setError(err.message || "Unable to refine requirements.");
    } finally {
      setRefining(false);
    }
  }

  async function generateBrief() {
    setGeneratingBrief(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}/generate-brief`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          project_request: projectRequest,
          answers: answers,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Brief generation failed."
        );
      }

      setBrief(data.project_brief);
    } catch (err) {
      setError(err.message || "Unable to generate project brief.");
    } finally {
      setGeneratingBrief(false);
    }
  }

  const analysis = result?.analysis;

  return (
    <div className="app">
      <nav className="navbar">
        <div className="brand">
          <div className="brand-icon">F</div>
          <span>FixFlow</span>
        </div>

        <span className="nav-tag">
          AI REQUIREMENT CLARIFICATION
        </span>
      </nav>

      <main className="main-container">
        <section className="hero">
          <p className="eyebrow">
            TURN IDEAS INTO CLEAR REQUIREMENTS
          </p>

          <h1>
            Every great project starts with a clear idea.
          </h1>

          <p className="hero-description">
            Describe your project in your own words. FixFlow identifies
            confirmed requirements, missing details and questions that
            need clarification.
          </p>
        </section>

        <section className="input-card">
          <label htmlFor="projectRequest">
            Describe your project
          </label>

          <p className="input-hint">
            Don't worry if your idea is incomplete. Start with what you know.
          </p>

          <textarea
            id="projectRequest"
            value={projectRequest}
            onChange={(e) => setProjectRequest(e.target.value)}
            placeholder="Describe your project here..."
            maxLength={5000}
          />

          <div className="input-footer">
            <span>
              {projectRequest.length}/5000 characters
            </span>

            <button
              className="primary-button"
              onClick={analyzeProject}
              disabled={loading}
            >
              {loading ? "Analyzing..." : "Analyze Request →"}
            </button>
          </div>
        </section>

        {error && (
          <div className="error">
            {error}
          </div>
        )}

        {analysis && (
          <section className="results-section">
            <div className="section-heading">
              <p className="eyebrow">
                ANALYSIS RESULTS
              </p>

              <h2>Your requirement overview</h2>
            </div>

            <AnalysisResults analysis={analysis} />

            <ConflictResults
              conflicts={conflicts}
              checking={checkingConflicts}
              error={conflictError}
            />

            {result.resolved_unclear_points?.length > 0 && (
              <div className="result-card">
                <h3>✓ Resolved Clarifications</h3>
                {renderList(result.resolved_unclear_points)}
              </div>
            )}

            {result.client_answers &&
              Object.keys(result.client_answers).length > 0 && (
                <div className="result-card">
                  <h3>Client Clarifications</h3>

                  {Object.entries(result.client_answers).map(
                    ([question, answer], index) => (
                      <div className="clarification-item" key={index}>
                        <strong>{question}</strong>
                        <p>{answer}</p>
                      </div>
                    )
                  )}
                </div>
              )}

            <div className="result-card questions">
              <h3>Answer Client Questions</h3>

              <p>
                Provide answers to refine your requirements.
              </p>

              {analysis.client_questions?.length > 0 ? (
                <>
                  {analysis.client_questions.map((question, index) => (
                    <div className="question-item" key={index}>
                      <label>
                        {index + 1}. {question}
                      </label>

                      <textarea
                        rows={2}
                        value={answers[question] || ""}
                        onChange={(e) =>
                          setAnswers((previous) => ({
                            ...previous,
                            [question]: e.target.value,
                          }))
                        }
                        placeholder="Enter your clarification..."
                      />
                    </div>
                  ))}

                  <button
                    className="primary-button"
                    onClick={refineProject}
                    disabled={refining}
                  >
                    {refining
                      ? "Refining..."
                      : "Refine Requirements →"}
                  </button>
                </>
              ) : (
                <p className="empty-text">
                  No unanswered questions available.
                </p>
              )}
            </div>

            <div className="brief-action">
              <button
                className="primary-button"
                onClick={generateBrief}
                disabled={generatingBrief}
              >
                {generatingBrief
                  ? "Generating..."
                  : "Generate Project Brief →"}
              </button>
            </div>
          </section>
        )}

        {brief && (
          <section className="brief-section">
            <div className="section-heading">
              <p className="eyebrow">
                PROJECT DOCUMENTATION
              </p>

              <h2>Generated Project Brief</h2>
            </div>

            <div className="brief-card">
              <h3>{brief.project_title}</h3>

              <h4>Project Overview</h4>
              <p>{brief.project_overview}</p>

              <h4>Project Objective</h4>
              {renderList(brief.project_objective)}

              <h4>Target Users</h4>
              {renderList(brief.target_users)}

              <h4>Confirmed Features</h4>
              {renderList(brief.confirmed_features)}

              <h4>Platform</h4>
              {renderList(brief.platform)}

              <h4>Constraints</h4>
              {renderList(brief.constraints)}

              <h4>Client Clarifications</h4>

              {brief.client_clarifications?.length ? (
                brief.client_clarifications.map((item, index) => (
                  <div className="clarification-item" key={index}>
                    <strong>Question: {item.question}</strong>
                    <p>Answer: {item.answer}</p>
                  </div>
                ))
              ) : (
                <p className="empty-text">
                  No client clarifications provided.
                </p>
              )}

              <h4>Resolved Clarifications</h4>
              {renderList(brief.resolved_unclear_points)}

              <h4>Missing Details</h4>
              {renderList(brief.missing_details)}

              <h4>Unclear Points</h4>
              {renderList(brief.unclear_points)}

              <h4>Assumptions</h4>
              {renderList(brief.assumptions)}

              <h4>Acceptance Criteria</h4>
              {renderList(brief.acceptance_criteria)}
            </div>
          </section>
        )}
      </main>

      <footer className="footer">
        FixFlow © 2026 | Built by Team Error404
      </footer>
    </div>
  );
}

export default App;