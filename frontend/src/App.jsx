import { useEffect, useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:8000";


function App() {

  const [url, setUrl] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [history, setHistory] = useState([]);

  const [stats, setStats] = useState({
    total_scans: 0,
    phishing_detected: 0,
    legitimate_urls: 0,
    average_risk: 0
  });


  const loadDashboard = async () => {

    try {

      const [historyResponse, statsResponse] =
        await Promise.all([
          fetch(`${API}/history`),
          fetch(`${API}/stats`)
        ]);


      setHistory(
        await historyResponse.json()
      );

      setStats(
        await statsResponse.json()
      );

    } catch {

      console.log("Dashboard unavailable.");

    }

  };


  useEffect(() => {
    loadDashboard();
  }, []);


  const scanURL = async () => {

    setError("");
    setResult(null);


    if (
      !url.startsWith("http://") &&
      !url.startsWith("https://")
    ) {

      setError(
        "Please paste the complete URL including http:// or https://"
      );

      return;
    }


    try {

      setLoading(true);


      const response = await fetch(
        `${API}/scan`,
        {
          method: "POST",

          headers: {
            "Content-Type": "application/json"
          },

          body: JSON.stringify({ url })
        }
      );


      const data = await response.json();


      if (!response.ok) {

        throw new Error(
          data.detail || "Unable to scan URL"
        );

      }


      setResult(data);

      await loadDashboard();


    } catch (err) {

      setError(
        err.message === "Failed to fetch"
          ? "Cannot connect to PhishGuard API."
          : err.message
      );

    } finally {

      setLoading(false);

    }

  };


  const clearHistory = async () => {

    const confirmed = window.confirm(
      "Clear all scan history?"
    );


    if (!confirmed) {
      return;
    }


    await fetch(
      `${API}/history`,
      {
        method: "DELETE"
      }
    );


    setResult(null);

    await loadDashboard();

  };


  const scrollTo = (id) => {

    document
      .getElementById(id)
      ?.scrollIntoView({
        behavior: "smooth"
      });

  };


  const isSafe =
    result?.result === "LEGITIMATE";


  return (

    <main className="page">


      <nav>

        <div
          className="brand"
          onClick={() => scrollTo("scanner")}
        >

          <span className="shield">
            ⬡
          </span>

          PhishGuard

        </div>


        <div className="nav-links">

          <button
            className="nav-button"
            onClick={() =>
              scrollTo("scanner")
            }
          >
            Scanner
          </button>

          <button
            className="nav-button"
            onClick={() =>
              scrollTo("dashboard")
            }
          >
            Dashboard
          </button>

          <button
            className="nav-button"
            onClick={() =>
              scrollTo("about")
            }
          >
            About
          </button>

        </div>

      </nav>



      <section
        className="hero"
        id="scanner"
      >

        <div className="eyebrow">
          AI-POWERED URL SECURITY
        </div>


        <h1>
          Check before
          <br />
          you <span>click.</span>
        </h1>


        <p className="subtitle">

          Analyze suspicious URLs using
          machine learning and identify
          potential phishing threats
          in seconds.

        </p>


        <div className="scanner">

          <div className="input-row">

            <input
              type="text"
              placeholder="https://example.com"
              value={url}

              onChange={(e) =>
                setUrl(e.target.value)
              }

              onKeyDown={(e) => {

                if (e.key === "Enter") {
                  scanURL();
                }

              }}
            />


            <button
              className="scan-button"
              onClick={scanURL}
              disabled={loading}
            >

              {
                loading
                  ? "Scanning..."
                  : "Scan URL"
              }

            </button>

          </div>


          <p className="hint">

            Paste the complete URL including
            http:// or https://

          </p>


          {
            error && (

              <div className="error">
                {error}
              </div>

            )
          }


          {
            result && (

              <div
                className={
                  `result-wrapper ${
                    isSafe
                      ? "safe"
                      : "danger"
                  }`
                }
              >

                <div className="result">

                  <div>

                    <p className="result-label">
                      SCAN RESULT
                    </p>

                    <h2>

                      {
                        isSafe
                          ? "✓ Legitimate"
                          : "⚠ Phishing detected"
                      }

                    </h2>

                    <p className="scanned-url">
                      {result.url}
                    </p>

                  </div>


                  <div className="risk">

                    <span>
                      PHISHING RISK
                    </span>

                    <strong>
                      {
                        result
                          .phishing_probability
                          .toFixed(2)
                      }%
                    </strong>

                    <div
                      className={
                        `risk-badge ${
                          result
                            .risk_level
                            .toLowerCase()
                        }`
                      }
                    >

                      {result.risk_level} RISK

                    </div>

                  </div>

                </div>


                {
                  result.reasons.length > 0 && (

                    <div className="explanation">

                      <h3>
                        Suspicious URL signals
                      </h3>

                      {
                        result.reasons.map(
                          (reason, index) => (

                            <div
                              className="reason"
                              key={index}
                            >

                              <span>⚠</span>
                              {reason}

                            </div>

                          )
                        )
                      }

                    </div>

                  )
                }


                <div className="recommendation">

                  <strong>

                    {
                      isSafe
                        ? "Security note"
                        : "Recommended action"
                    }

                  </strong>

                  <p>
                    {result.recommendation}
                  </p>

                </div>

              </div>

            )
          }

        </div>

      </section>



      <section
        className="dashboard"
        id="dashboard"
      >

        <span className="section-label">
          LIVE DASHBOARD
        </span>

        <h2 className="section-title">
          Scan activity
        </h2>


        <div className="dashboard-cards">

          <div className="dashboard-card">
            <span>Total scans</span>
            <strong>
              {stats.total_scans}
            </strong>
          </div>


          <div className="dashboard-card">
            <span>Threats detected</span>

            <strong className="danger-text">
              {stats.phishing_detected}
            </strong>
          </div>


          <div className="dashboard-card">
            <span>Legitimate URLs</span>

            <strong className="safe-text">
              {stats.legitimate_urls}
            </strong>
          </div>


          <div className="dashboard-card">
            <span>Average risk</span>

            <strong>
              {
                Number(
                  stats.average_risk
                ).toFixed(1)
              }%
            </strong>
          </div>

        </div>


        <div className="history">

          <div className="history-header">

            <h3>
              Recent scans
            </h3>


            <button
              className="clear-button"
              onClick={clearHistory}
              disabled={
                history.length === 0
              }
            >
              Clear history
            </button>

          </div>


          {
            history.length === 0
              ? (

                <div className="empty-history">
                  No scans yet.
                </div>

              )

              : history.map((scan) => (

                <div
                  className="history-row"
                  key={scan.id}
                >

                  <div className="history-url">
                    {scan.url}
                  </div>


                  <div
                    className={
                      `history-result ${
                        scan.result === "PHISHING"
                          ? "history-danger"
                          : "history-safe"
                      }`
                    }
                  >

                    {
                      scan.result === "PHISHING"
                        ? "Threat"
                        : "Safe"
                    }

                  </div>


                  <div className="history-risk">

                    {
                      Number(
                        scan.phishing_probability
                      ).toFixed(2)
                    }%

                  </div>

                </div>

              ))
          }

        </div>

      </section>



      <section
        className="about"
        id="about"
      >

        <span className="section-label">
          ABOUT THE MODEL
        </span>

        <h2 className="section-title">
          How PhishGuard works
        </h2>


        <p className="about-intro">

          PhishGuard analyzes structural
          characteristics of a URL and uses
          a trained Random Forest classifier
          to estimate phishing risk.

        </p>


        <div className="pipeline">

          <div>
            <span>01</span>
            <strong>URL Input</strong>
            <p>
              The user submits a complete URL.
            </p>
          </div>


          <div>
            <span>02</span>
            <strong>Feature Extraction</strong>
            <p>
              Twelve reproducible URL features
              are calculated.
            </p>
          </div>


          <div>
            <span>03</span>
            <strong>ML Detection</strong>
            <p>
              Random Forest estimates the
              phishing probability.
            </p>
          </div>


          <div>
            <span>04</span>
            <strong>Risk Analysis</strong>
            <p>
              PhishGuard returns a risk level
              and security guidance.
            </p>
          </div>

        </div>


        <div className="model-metrics">

          <div>
            <strong>235,795</strong>
            <span>Dataset URLs</span>
          </div>

          <div>
            <strong>94.91%</strong>
            <span>Held-out accuracy</span>
          </div>

          <div>
            <strong>91.75%</strong>
            <span>Phishing recall</span>
          </div>

          <div>
            <strong>97.66%</strong>
            <span>ROC-AUC</span>
          </div>

        </div>


        <div className="limitation">

          <strong>
            Model limitation
          </strong>

          <p>

            PhishGuard is a machine-learning
            risk assessment tool and can produce
            false positives or false negatives.
            A prediction should not replace
            independent security verification.

          </p>

        </div>

      </section>



      <footer>

        <div className="brand">
          <span className="shield">⬡</span>
          PhishGuard
        </div>

        <span>
          Machine Learning Phishing Detection
        </span>

      </footer>


    </main>

  );

}


export default App;