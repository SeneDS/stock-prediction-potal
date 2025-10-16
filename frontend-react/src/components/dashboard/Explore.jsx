import { useState } from "react";
import axiosInstance from "../../axiosInstance";
import Plot from "react-plotly.js";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faSpinner } from "@fortawesome/free-solid-svg-icons";
import { Link } from "react-router-dom";

const Explore = () => {
  const [ticker, setTicker] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [series, setSeries] = useState(null); // {dates, close, ma100, ma200}

  const baseLayout = (titleText) => ({
    title: { text: titleText, x: 0.02, xanchor: "left", font: { size: 18, color: "#ffffff" }},
    margin: { l: 50, r: 30, t: 60, b: 70 },
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)",
    font: { color: "#e9ecef" },
    hovermode: "x unified",
    legend: { orientation: "h", x: 0, y: -0.2, xanchor: "left", yanchor: "top", font: { size: 11 } },
    autosize: true,
    xaxis: { title: { text: "Date", font: { size: 14 } }, showgrid: true, zeroline: false },
    yaxis: { title: { text: "Price", font: { size: 14 } }, showgrid: true, zeroline: false },
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    setSeries(null);
    try {
      const res = await axiosInstance.post("/ml/explore/", { ticker });
      if (!res.data?.series) {
        setError("Invalid API response: missing series");
        return;
      }
      setSeries(res.data.series);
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
              <h3 className="card-title text-info mb-3">Exploratory Charts</h3>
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
                    {loading ? <span><FontAwesomeIcon icon={faSpinner} spin /> Please wait...</span> : "Explore"}
                  </button>
                </div>
                {error && <div className="alert alert-danger mt-3 mb-0">{error}</div>}
              </form>

              {/* Lien pratique vers la page prédictions */}
              <div className="mt-3">
                <Link className="btn btn-outline-info btn-sm" to="/predict">Go to Predictions</Link>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Chart */}
      {series && (
        <div className="row mt-4 g-4">
          <div className="col-12">
            <div className="card bg-dark border-info shadow-sm">
              <div className="card-body">

                <Plot
                  data={[
                    { x: series.dates, y: series.close, type: "scatter", mode: "lines", name: "Close" },
                  ]}
                  layout={baseLayout(`Price (${ticker})`, "Date", "Price")}
                  useResizeHandler
                  style={{ width: "100%", height: "420px" }}
                  config={{ displayModeBar: true, responsive: true }}
                />

                <Plot
                  data={[
                    { x: series.dates, y: series.close, type: "scatter", mode: "lines", name: "Close" },
                    { x: series.dates, y: series.ma100, type: "scatter", mode: "lines", name: "MA 100" },
                  ]}
                  layout={baseLayout(`Price & 100 Days Moving Averages (${ticker})`, "Date", "Price")}
                  useResizeHandler
                  style={{ width: "100%", height: "420px" }}
                  config={{ displayModeBar: true, responsive: true }}
                />

                <Plot
                  data={[
                    { x: series.dates, y: series.close, type: "scatter", mode: "lines", name: "Close" },
                    { x: series.dates, y: series.ma100, type: "scatter", mode: "lines", name: "MA 100" },
                    { x: series.dates, y: series.ma200, type: "scatter", mode: "lines", name: "MA 200" },
                  ]}
                  layout={baseLayout(`Price & 200 Days Moving Averages (${ticker})`, "Date", "Price")}
                  useResizeHandler
                  style={{ width: "100%", height: "420px" }}
                  config={{ displayModeBar: true, responsive: true }}
                />
                
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Explore;



