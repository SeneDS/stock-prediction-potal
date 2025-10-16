import { useState } from "react";
import axiosInstance from "../../axiosInstance";
import Plot from "react-plotly.js";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faSpinner } from "@fortawesome/free-solid-svg-icons";
import { Link } from "react-router-dom";

const Predictions = () => {
  const [ticker, setTicker] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const [series, setSeries] = useState(null);
  const [predData, setPredData] = useState(null);
  const [mse, setMSE] = useState("");
  const [rmse, setRMSE] = useState("");
  const [r2, setR2] = useState("");

  const baseLayout = (titleText, xTitle = "Days", yTitle = "Price") => ({
    title: { text: titleText, x: 0.02, xanchor: "left", font: { size: 18, color: "#ffffff" }},
    margin: { l: 50, r: 30, t: 60, b: 70 },
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)",
    font: { color: "#e9ecef" },
    hovermode: "x unified",
    legend: { orientation: "h", x: 0, y: -0.2, xanchor: "left", yanchor: "top", font: { size: 11 } },
    autosize: true,
    xaxis: { title: { text: xTitle, font: { size: 14 } }, showgrid: true, zeroline: false },
    yaxis: { title: { text: yTitle, font: { size: 14 } }, showgrid: true, zeroline: false },
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    setSeries(null);
    setPredData(null);
    setMSE(""); setRMSE(""); setR2("");

    try {
      const res = await axiosInstance.post("/ml/predict/", { ticker });
      if (!res.data?.series || !res.data?.prediction) {
        setError("Invalid API response: missing series/prediction");
        return;
      }
      setSeries(res.data.series);
      setPredData(res.data.prediction);
      setMSE(res.data.mse ?? "");
      setRMSE(res.data.rmse ?? "");
      setR2(res.data.r2 ?? "");
    } catch (err) {
      const msg = err.response?.data?.error || err.response?.data?.detail || "API error";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      {/* Form */}
      <div className="row">
        <div className="col-lg-8 col-xl-7 mx-auto">
          <div className="card bg-dark border-0 shadow-lg mt-4">
            <div className="card-body p-4">
              <h3 className="card-title text-info mb-3">Predictions & Metrics</h3>
              <form onSubmit={handleSubmit}>
                <div className="input-group">
                  <input
                    type="text"
                    className="form-control"
                    placeholder="Enter Stock Ticker (e.g., AAPL)"
                    value={ticker}
                    onChange={(e) => { setTicker(e.target.value.trim().toUpperCase()); if (error) setError(""); }}
                    required
                  />
                  <button className="btn btn-info" type="submit" disabled={loading}>
                    {loading ? <span><FontAwesomeIcon icon={faSpinner} spin /> Please wait...</span> : "Predict"}
                  </button>
                </div>
                {error && <div className="alert alert-danger mt-3 mb-0">{error}</div>}
              </form>

              <div className="mt-3">
                <Link className="btn btn-outline-info btn-sm" to="/dashboard">Back to Explore</Link>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Charts */}
      {series && predData && (
        <div className="row mt-4 g-4">


          {/* Comparaison y_test vs y_pred */}
          <div className="col-12">
            <div className="card bg-dark border-info shadow-sm">
              <div className="card-body">
                <Plot
                  data={[
                    { x: predData.days, y: predData.y_test, type: "scatter", mode: "lines", name: "Original" },
                    { x: predData.days, y: predData.y_pred, type: "scatter", mode: "lines", name: "Predicted" },
                  ]}
                  layout={baseLayout(`Final Prediction (${ticker})`, "Days", "Price")}
                  useResizeHandler
                  style={{ width: "100%", height: "420px" }}
                  config={{ displayModeBar: true, responsive: true }}
                />
              </div>
            </div>
          </div>

          {/* Métriques */}
          <div className="col-12">
            <div className="card bg-dark border-0 shadow-sm">
              <div className="card-body">
                <h4 className="text-info mb-3">Model Evaluation</h4>
                <div className="d-flex flex-wrap gap-2">
                  {mse !== "" && (
                    <span className="badge rounded-pill bg-secondary">
                      MSE: <span className="fw-semibold ms-1">{mse}</span>
                    </span>
                  )}
                  {rmse !== "" && (
                    <span className="badge rounded-pill bg-secondary">
                      RMSE: <span className="fw-semibold ms-1">{rmse}</span>
                    </span>
                  )}
                  {r2 !== "" && (
                    <span className="badge rounded-pill bg-secondary">
                      R²: <span className="fw-semibold ms-1">{r2}</span>
                    </span>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Predictions;
