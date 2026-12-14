import { useState, useEffect } from "react";
import UserApprovals from "./components/UserApprovals";import { connectDashboardSocket } from "./services/websocket";


import {
  LayoutDashboard,
  Boxes,
  Activity,
  Bell,
  ClipboardList,
  Users,
  Settings,
  Search,
  ChevronDown,
  Gauge,
  AlertTriangle,
  CheckCircle2,
  Clock3,
  Plus,
  Trash2,
  RefreshCw,
  TrendingUp,
  ShieldCheck,
  User,
  LogOut,
  X,
  Sparkles,
} from "lucide-react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";

import "./App.css";
import Login from "./components/Login";
import API from "./services/api";

import {
  getAssets,
  getAssetPredictions,
} from "./services/assetService";

import { getAlerts } from "./services/alertService";
import { getWorkOrders } from "./services/workOrderService";

function App() {
  const [activePage, setActivePage] = useState("Dashboard");

  const [token, setToken] = useState(
    localStorage.getItem("token")
  );

  const [currentUser, setCurrentUser] = useState(null);
  const [userLoading, setUserLoading] = useState(true);

  const [assets, setAssets] = useState([]);
  const [assetsLoading, setAssetsLoading] = useState(true);
  const [assetError, setAssetError] = useState("");

  const [alerts, setAlerts] = useState([]);
  const [alertsLoading, setAlertsLoading] = useState(true);
  const [alertsError, setAlertsError] = useState("");

  const activeAlerts = alerts.filter((alert) =>
    ["Open", "Acknowledged"].includes(alert.status)
  );

  const [workOrders, setWorkOrders] = useState([]);
  const [workOrdersLoading, setWorkOrdersLoading] = useState(true);
  const [workOrdersError, setWorkOrdersError] = useState("");

  const [stats, setStats] = useState({
    totalAssets: 0,
    averageHealth: 0,
    activeAlerts: 0,
    workOrders: 0,
  });

  const [dataLoading, setDataLoading] = useState(true);
  const [dashboardError, setDashboardError] = useState("");

  const [healthDistribution, setHealthDistribution] = useState({
    good: 0,
    watch: 0,
    critical: 0,
    no_prediction: 0,
  });

  const [healthTrend, setHealthTrend] = useState([]);
  const [upcomingFailures, setUpcomingFailures] = useState([]);
  const [openDashboardOrders, setOpenDashboardOrders] = useState([]);

  const [showNotificationPanel, setShowNotificationPanel] =
    useState(false);

  const [showAssetForm, setShowAssetForm] = useState(false);

  const [newAsset, setNewAsset] = useState({
    name: "",
    asset_type: "",
    location: "",
    make: "",
    model_number: "",
    installation_date: "",
  });

  const [assetSubmitError, setAssetSubmitError] = useState("");
  const [assetSubmitting, setAssetSubmitting] = useState(false);

  const [selectedAssetId, setSelectedAssetId] = useState("");

  const [sensorReadings, setSensorReadings] = useState({
    temperature: "",
    vibration: "",
    pressure: "",
    power: "",
    runtime_hours: "",
  });

  const [predictionResult, setPredictionResult] = useState(null);
  const [predictionError, setPredictionError] = useState("");
  const [predictionLoading, setPredictionLoading] = useState(false);

  const [showWorkOrderForm, setShowWorkOrderForm] = useState(false);

  const [newWorkOrder, setNewWorkOrder] = useState({
    asset_id: "",
    title: "",
    description: "",
    priority: "Medium",
  });

  const [workOrderSubmitError, setWorkOrderSubmitError] = useState("");
  const [workOrderSubmitting, setWorkOrderSubmitting] = useState(false);

  const healthChartData = [...healthTrend]
    .sort((a, b) => a.prediction_id - b.prediction_id)
    .map((item) => ({
      ...item,
      recorded_time: new Date(item.recorded_at).toLocaleString(),
      health_score: Number(item.health_score),
    }));
const isAdmin = ["admin", "administrator"].includes(
  currentUser?.role?.toLowerCase()
);

const navigation = [
  { name: "Dashboard", icon: LayoutDashboard },
  { name: "Assets", icon: Boxes },
  { name: "AI Predictions", icon: Activity },
  { name: "Maintenance Alerts", icon: Bell },
  { name: "Work Orders", icon: ClipboardList },
  ...(isAdmin
    ? [{ name: "User Approvals", icon: Users }]
    : []),
];
  // --------------------------------------------------
  // LOAD ASSETS
  // --------------------------------------------------

  const loadAssets = async () => {
    try {
      setAssetsLoading(true);
      setAssetError("");

      const assetList = await getAssets();

      const assetDetails = await Promise.all(
        assetList.map(async (asset) => {
          try {
            const predictionData = await getAssetPredictions(asset.id);

            return {
              ...asset,
              latestPrediction:
                predictionData.predictions?.[0] || null,
            };
          } catch {
            return {
              ...asset,
              latestPrediction: null,
            };
          }
        })
      );

      setAssets(assetDetails);
      return assetDetails;
    } catch (error) {
      setAssetError(
        error.response?.data?.detail || "Unable to load assets."
      );
      return [];
    } finally {
      setAssetsLoading(false);
    }
  };

  // --------------------------------------------------
  // LOAD DASHBOARD
  // --------------------------------------------------

  const loadDashboard = async () => {
    try {
      setDataLoading(true);
      setDashboardError("");

      const [
        summaryRes,
        alertsRes,
        ordersRes,
        distributionRes,
        trendRes,
        failuresRes,
        openOrdersRes,
      ] = await Promise.all([
        API.get("/api/dashboard/summary"),
        API.get("/api/alerts/"),
        API.get("/api/work-orders/"),
        API.get("/api/dashboard/health-distribution"),
        API.get("/api/dashboard/health-trend?limit=30"),
        API.get("/api/dashboard/upcoming-failures"),
        API.get("/api/dashboard/open-work-orders"),
      ]);

      const currentActiveAlerts = (
        alertsRes.data.alerts || []
      ).filter((alert) =>
        ["Open", "Acknowledged"].includes(alert.status)
      );

      setStats({
        totalAssets: summaryRes.data.total_assets,
        averageHealth: summaryRes.data.average_health_score,
        activeAlerts: currentActiveAlerts.length,
        workOrders: ordersRes.data.length,
      });

      setHealthDistribution(distributionRes.data);
      setHealthTrend(trendRes.data.health_trend || []);
      setUpcomingFailures(failuresRes.data.upcoming_failures || []);
      setOpenDashboardOrders(
        openOrdersRes.data.open_work_orders || []
      );
    } catch (error) {
      setDashboardError(
        error.response?.data?.detail ||
          "Unable to load dashboard data."
      );
    } finally {
      setDataLoading(false);
    }
  };

  // --------------------------------------------------
  // LOAD ALERTS
  // --------------------------------------------------

  const loadAlerts = async () => {
    try {
      setAlertsLoading(true);
      setAlertsError("");

      const data = await getAlerts();
      setAlerts(data.alerts || []);
    } catch (error) {
      setAlertsError(
        error.response?.data?.detail ||
          "Unable to load maintenance alerts."
      );
    } finally {
      setAlertsLoading(false);
    }
  };
  // --------------------------------------------------
// REAL-TIME DASHBOARD WEBSOCKET
// --------------------------------------------------

useEffect(() => {
  if (!token) return;

  const socket = connectDashboardSocket(
    async (message) => {
      console.log("Real-time dashboard event:", message);

      await Promise.all([
        loadAssets(),
        loadDashboard(),
        loadAlerts(),
        loadWorkOrders(),
      ]);
    },
    (status) => {
      console.log("WebSocket status:", status);
    }
  );

  return () => {
    if (socket) {
      socket.close();
    }
  };
}, [token]);

  // --------------------------------------------------
  // LOAD WORK ORDERS
  // --------------------------------------------------

  const loadWorkOrders = async () => {
    try {
      setWorkOrdersLoading(true);
      setWorkOrdersError("");

      const data = await getWorkOrders();
      setWorkOrders(data);
    } catch (error) {
      setWorkOrdersError(
        error.response?.data?.detail ||
          "Unable to load work orders."
      );
    } finally {
      setWorkOrdersLoading(false);
    }
  };

  // --------------------------------------------------
  // LOAD INITIAL DATA
  // --------------------------------------------------

  useEffect(() => {
    if (!token) return;

    loadAssets();
    loadDashboard();
    loadAlerts();
    loadWorkOrders();
  }, [token]);

  // --------------------------------------------------
  // LOAD CURRENT USER
  // --------------------------------------------------

  useEffect(() => {
    const loadCurrentUser = async () => {
      if (!token) {
        setCurrentUser(null);
        setUserLoading(false);
        return;
      }

      try {
        setUserLoading(true);

        const response = await API.get("/api/auth/me");
        const userData = response.data.user || response.data;

        setCurrentUser(userData);
      } catch (error) {
        console.error("Unable to load user profile:", error);
        setCurrentUser(null);
      } finally {
        setUserLoading(false);
      }
    };

    loadCurrentUser();
  }, [token]);

  // --------------------------------------------------
  // ADD ASSET
  // --------------------------------------------------

  const handleAddAsset = async (event) => {
    event.preventDefault();

    try {
      setAssetSubmitting(true);
      setAssetSubmitError("");

      const assetPayload = {
        ...newAsset,
        make: newAsset.make.trim() || null,
        model_number: newAsset.model_number.trim() || null,
        installation_date: newAsset.installation_date || null,
      };

      await API.post("/api/assets/", assetPayload);

      setShowAssetForm(false);

      setNewAsset({
        name: "",
        asset_type: "",
        location: "",
        make: "",
        model_number: "",
        installation_date: "",
      });

      await loadAssets();
      await loadDashboard();
    } catch (error) {
      setAssetSubmitError(
        error.response?.data?.detail || "Unable to add asset."
      );
    } finally {
      setAssetSubmitting(false);
    }
  };

  // --------------------------------------------------
  // DELETE ASSET
  // --------------------------------------------------

  const handleDeleteAsset = async (assetId, assetName) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete ${assetName}?`
    );

    if (!confirmed) return;

    try {
      await API.delete(`/api/assets/${assetId}`);

      await loadAssets();
      await loadDashboard();

      window.alert("Asset deleted successfully.");
    } catch (error) {
      window.alert(
        error.response?.data?.detail || "Unable to delete asset."
      );
    }
  };

  // --------------------------------------------------
  // GENERATE AI PREDICTION
  // --------------------------------------------------

  const handleGeneratePrediction = async (event) => {
    event.preventDefault();

    if (!selectedAssetId) {
      setPredictionError("Please select an asset.");
      return;
    }

    try {
      setPredictionLoading(true);
      setPredictionError("");
      setPredictionResult(null);

      const response = await API.post(
        `/api/assets/${selectedAssetId}/predict`,
        {
          temperature: Number(sensorReadings.temperature),
          vibration: Number(sensorReadings.vibration),
          pressure: Number(sensorReadings.pressure),
          power: Number(sensorReadings.power),
          runtime_hours: Number(sensorReadings.runtime_hours),
        }
      );

      setPredictionResult(response.data.prediction);

      await loadAssets();
      await loadAlerts();
      await loadDashboard();
    } catch (error) {
      setPredictionError(
        error.response?.data?.detail ||
          "Unable to generate prediction."
      );
    } finally {
      setPredictionLoading(false);
    }
  };

  // --------------------------------------------------
  // CREATE WORK ORDER
  // --------------------------------------------------

  const handleCreateWorkOrder = async (event) => {
    event.preventDefault();

    try {
      setWorkOrderSubmitting(true);
      setWorkOrderSubmitError("");

      await API.post("/api/work-orders/", {
        ...newWorkOrder,
        asset_id: Number(newWorkOrder.asset_id),
      });

      setShowWorkOrderForm(false);

      setNewWorkOrder({
        asset_id: "",
        title: "",
        description: "",
        priority: "Medium",
      });

      await loadWorkOrders();
      await loadDashboard();
    } catch (error) {
      setWorkOrderSubmitError(
        error.response?.data?.detail ||
          "Unable to create work order."
      );
    } finally {
      setWorkOrderSubmitting(false);
    }
  };

  // --------------------------------------------------
  // UPDATE WORK ORDER STATUS
  // --------------------------------------------------

const handleUpdateWorkOrderStatus = async (
  workOrderId,
  newStatus
) => {
  try {
    let workPerformed = "";

    if (newStatus === "Completed") {
      workPerformed = window.prompt(
        "Enter the maintenance work performed:"
      );

      if (workPerformed === null) {
        await loadWorkOrders();
        return;
      }

      if (!workPerformed.trim()) {
        window.alert("Maintenance description is required.");
        await loadWorkOrders();
        return;
      }
    }

    await API.patch(
      `/api/work-orders/${workOrderId}/status`,
      {
        status: newStatus,
        ...(newStatus === "Completed" && {
          work_performed: workPerformed.trim(),
        }),
      }
    );

    await loadWorkOrders();
    await loadDashboard();

    window.alert("Work order status updated successfully.");
  } catch (error) {
    window.alert(
      error.response?.data?.detail ||
        "Could not update work order status."
    );

    await loadWorkOrders();
  }
};

  // --------------------------------------------------
  // USER DETAILS
  // --------------------------------------------------

  const displayName =
    currentUser?.username || currentUser?.email || "User";

  const roleName = {
    admin: "Administrator",
    administrator: "Administrator",
    "maintenance manager": "Maintenance Manager",
    technician: "Technician",
  };

  const displayRole =
    roleName[currentUser?.role?.toLowerCase()] ||
    currentUser?.role ||
    (userLoading ? "Loading..." : "User");

  const userInitial = displayName.charAt(0).toUpperCase();

  // --------------------------------------------------
  // LOGOUT
  // --------------------------------------------------

  const handleLogout = () => {
    const confirmed = window.confirm(
      "Are you sure you want to log out?"
    );

    if (!confirmed) return;

    localStorage.removeItem("token");

    setToken(null);
    setCurrentUser(null);
    setActivePage("Dashboard");
    setShowNotificationPanel(false);
  };

  // --------------------------------------------------
  // NAVIGATION
  // --------------------------------------------------

  const handleNavigation = (page) => {
    setActivePage(page);
    setShowAssetForm(false);
    setShowWorkOrderForm(false);
    setShowNotificationPanel(false);
  };

  // --------------------------------------------------
  // LOGIN SCREEN
  // --------------------------------------------------

  if (!token) {
    return (
      <Login
        onLogin={() => {
          setToken(localStorage.getItem("token"));
        }}
      />
    );
  }

  // --------------------------------------------------
  // ASSET TABLE
  // --------------------------------------------------

  const renderAssetsTable = () => (
    <div className="table-card">
      <div className="table-header">
        <div>
          <h3>Registered Assets</h3>
          <span>Equipment health and monitoring information</span>
        </div>

        <button
          className="secondary-button"
          onClick={loadAssets}
        >
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {assetsLoading ? (
        <div className="empty-state">
          <Activity size={35} />
          <h3>Loading assets...</h3>
          <p>Retrieving equipment information.</p>
        </div>
      ) : assetError ? (
        <div className="empty-state">
          <AlertTriangle size={35} />
          <h3>Unable to load assets</h3>
          <p>{assetError}</p>
        </div>
      ) : assets.length === 0 ? (
        <div className="empty-state">
          <Boxes size={35} />
          <h3>No assets registered</h3>
          <p>Add equipment to start monitoring its health.</p>
        </div>
      ) : (
        <div style={{ overflowX: "auto" }}>
          <table>
            <thead>
              <tr>
                <th>Asset Name</th>
                <th>Type</th>
                <th>Location</th>
                <th>Manufacturer</th>
                <th>Model Number</th>
                <th>Installation Date</th>
                <th>Health Score</th>
                <th>Risk Level</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              {assets.map((asset) => (
                <tr key={asset.id}>
                  <td><strong>{asset.name}</strong></td>
                  <td>{asset.asset_type}</td>
                  <td>{asset.location}</td>
                  <td>{asset.make || "Not specified"}</td>
                  <td>{asset.model_number || "Not specified"}</td>
                  <td>{asset.installation_date || "Not specified"}</td>

                  <td>
                    {asset.latestPrediction
                      ? `${asset.latestPrediction.health_score}%`
                      : "Not predicted"}
                  </td>

                  <td>
                    {asset.latestPrediction
                      ? asset.latestPrediction.risk_level?.toUpperCase()
                      : "N/A"}
                  </td>

                  <td>{asset.status}</td>

                  <td>
                    <button
                      className="secondary-button"
                      onClick={() =>
                        handleDeleteAsset(asset.id, asset.name)
                      }
                    >
                      <Trash2 size={15} /> Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );

  // --------------------------------------------------
  // ALERT TABLE
  // --------------------------------------------------

  const renderAlertsTable = () => (
    <div className="table-card">
      <div className="table-header">
        <div>
          <h3>Maintenance Alerts</h3>
          <span>Assets requiring maintenance attention</span>
        </div>

        <button
          className="secondary-button"
          onClick={loadAlerts}
        >
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {alertsLoading ? (
        <div className="empty-state">
          <Clock3 size={30} />
          <h3>Loading alerts...</h3>
        </div>
      ) : alertsError ? (
        <div className="empty-state">
          <AlertTriangle size={30} />
          <p>{alertsError}</p>
        </div>
      ) : activeAlerts.length === 0 ? (
        <div className="empty-state">
          <CheckCircle2 size={35} />
          <h3>No active maintenance alerts</h3>
          <p>All monitored assets are clear of current alerts.</p>
        </div>
      ) : (
        <div style={{ overflowX: "auto" }}>
          <table>
            <thead>
              <tr>
                <th>Asset</th>
                <th>Risk Level</th>
                <th>Failure Probability</th>
                <th>Health Score</th>
                <th>Recommended Action</th>
              </tr>
            </thead>

            <tbody>
              {activeAlerts.map((alert) => {
                const failure = upcomingFailures.find(
                  (item) => item.asset_id === alert.asset_id
                );

                return (
                  <tr key={alert.id}>
                    <td>
                      <strong>{alert.asset_name}</strong>
                    </td>

                    <td>
                      {alert.risk_level?.toUpperCase() || "N/A"}
                    </td>

                    <td>
                      {failure?.failure_probability != null
                        ? `${(failure.failure_probability * 100).toFixed(1)}%`
                        : "N/A"}
                    </td>

                    <td>
                      {failure?.health_score != null
                        ? `${failure.health_score}%`
                        : "N/A"}
                    </td>

                    <td>
                      {alert.message ||
                        "Maintenance inspection required"}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );

  // --------------------------------------------------
  // WORK ORDER TABLE
  // --------------------------------------------------

const renderWorkOrdersTable = () => (
  <div className="table-card">
    <div className="table-header">
      <div>
        <h3>Maintenance Work Orders</h3>
        <span>Track and update maintenance activities</span>
      </div>

      <button
        className="secondary-button"
        onClick={loadWorkOrders}
      >
        <RefreshCw size={16} /> Refresh
      </button>
    </div>

    {workOrdersLoading ? (
      <div className="empty-state">
        <Clock3 size={30} />
        <h3>Loading work orders...</h3>
      </div>
    ) : workOrdersError ? (
      <div className="empty-state">
        <AlertTriangle size={30} />
        <p>{workOrdersError}</p>
      </div>
    ) : workOrders.length === 0 ? (
      <div className="empty-state">
        <ClipboardList size={35} />
        <h3>No work orders available</h3>
        <p>Create a work order to manage maintenance tasks.</p>
      </div>
    ) : (
      <div style={{ overflowX: "auto" }}>
        <table>
          <thead>
            <tr>
              <th>Work Order</th>
              <th>Asset ID</th>
              <th>Priority</th>
              <th>Status</th>
            </tr>
          </thead>

          <tbody>
            {workOrders.map((order) => (
              <tr key={order.id}>
                <td>
                  <strong>{order.title}</strong>
                </td>

                <td>{order.asset_id}</td>

                <td>{order.priority}</td>

<td>
  {(() => {
    const currentStatus = (order.status || "Pending").trim();

    return (
      <select
        className="work-order-status-select"
        value={currentStatus}
        disabled={currentStatus === "Completed"}
        onChange={(e) =>
          handleUpdateWorkOrderStatus(
            order.id,
            e.target.value
          )
        }
      >
        <option value="Pending">Pending</option>
        <option value="In Progress">In Progress</option>
        <option value="Completed">Completed</option>
      </select>
    );
  })()}
</td>

                
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    )}
  </div>
);

  // --------------------------------------------------
  // ASSET FORM
  // --------------------------------------------------

  const renderAssetForm = () => (
    <div className="table-card form-card">
      <h3>Register New Asset</h3>
      <p>Enter the equipment details below.</p>

      <form onSubmit={handleAddAsset}>
        <label>Asset Name</label>
        <input
          required
          minLength={2}
          value={newAsset.name}
          onChange={(e) =>
            setNewAsset({ ...newAsset, name: e.target.value })
          }
          placeholder="e.g. Industrial Pump 02"
        />

        <label>Asset Type</label>
        <input
          required
          minLength={2}
          value={newAsset.asset_type}
          onChange={(e) =>
            setNewAsset({
              ...newAsset,
              asset_type: e.target.value,
            })
          }
          placeholder="e.g. Water Pump"
        />

        <label>Location</label>
        <input
          required
          minLength={2}
          value={newAsset.location}
          onChange={(e) =>
            setNewAsset({
              ...newAsset,
              location: e.target.value,
            })
          }
          placeholder="e.g. Factory Unit B"
        />

        <label>Manufacturer</label>
        <input
          value={newAsset.make}
          maxLength={100}
          onChange={(e) =>
            setNewAsset({
              ...newAsset,
              make: e.target.value,
            })
          }
          placeholder="e.g. Siemens"
        />

        <label>Model Number</label>
        <input
          value={newAsset.model_number}
          maxLength={100}
          onChange={(e) =>
            setNewAsset({
              ...newAsset,
              model_number: e.target.value,
            })
          }
          placeholder="e.g. SIM-PUMP-200"
        />

        <label>Installation Date</label>
        <input
          type="date"
          value={newAsset.installation_date}
          onChange={(e) =>
            setNewAsset({
              ...newAsset,
              installation_date: e.target.value,
            })
          }
        />

        {assetSubmitError && (
          <p className="login-error">{assetSubmitError}</p>
        )}

        <button
          type="submit"
          className="primary-button"
          disabled={assetSubmitting}
        >
          {assetSubmitting ? "Saving..." : "Save Asset"}
        </button>

        <button
          type="button"
          className="secondary-button"
          onClick={() => setShowAssetForm(false)}
        >
          Cancel
        </button>
      </form>
    </div>
  );

  // --------------------------------------------------
  // WORK ORDER FORM
  // --------------------------------------------------

  const renderWorkOrderForm = () => (
    <div className="table-card form-card">
      <h3>Create Maintenance Work Order</h3>
      <p>Assign a maintenance task to an asset.</p>

      <form onSubmit={handleCreateWorkOrder}>
        <label>Select Asset</label>

        <select
          required
          value={newWorkOrder.asset_id}
          onChange={(e) =>
            setNewWorkOrder({
              ...newWorkOrder,
              asset_id: e.target.value,
            })
          }
        >
          <option value="">Choose an asset</option>

          {assets.map((asset) => (
            <option key={asset.id} value={asset.id}>
              {asset.name}
            </option>
          ))}
        </select>

        <label>Work Order Title</label>

        <input
          required
          minLength={3}
          value={newWorkOrder.title}
          onChange={(e) =>
            setNewWorkOrder({
              ...newWorkOrder,
              title: e.target.value,
            })
          }
          placeholder="e.g. Inspect Cooling Motor"
        />

        <label>Description</label>

        <textarea
          value={newWorkOrder.description}
          onChange={(e) =>
            setNewWorkOrder({
              ...newWorkOrder,
              description: e.target.value,
            })
          }
          placeholder="Describe the maintenance task"
        />

        <label>Priority</label>

        <select
          value={newWorkOrder.priority}
          onChange={(e) =>
            setNewWorkOrder({
              ...newWorkOrder,
              priority: e.target.value,
            })
          }
        >
          <option value="Low">Low</option>
          <option value="Medium">Medium</option>
          <option value="High">High</option>
          <option value="Critical">Critical</option>
        </select>

        {workOrderSubmitError && (
          <p className="login-error">{workOrderSubmitError}</p>
        )}

        <button
          type="submit"
          className="primary-button"
          disabled={workOrderSubmitting}
        >
          {workOrderSubmitting
            ? "Creating..."
            : "Save Work Order"}
        </button>

        <button
          type="button"
          className="secondary-button"
          onClick={() => setShowWorkOrderForm(false)}
        >
          Cancel
        </button>
      </form>
    </div>
  );

  // --------------------------------------------------
  // SETTINGS PAGE
  // --------------------------------------------------

  const renderSettings = () => (
    <div className="settings-page">
      <div className="table-card settings-card">
        <div className="settings-section-heading">
          <div className="settings-icon">
            <User size={22} />
          </div>

          <div>
            <h3>Account Information</h3>
            <p>Your IntelliMaint account details</p>
          </div>
        </div>

        <div className="settings-profile">
          <div className="settings-avatar">{userInitial}</div>

          <div>
            <h2>{displayName}</h2>
            <span>{displayRole}</span>
          </div>
        </div>

        <div className="settings-details">
          <div>
            <label>Username</label>
            <strong>
              {currentUser?.username || "Not available"}
            </strong>
          </div>

          <div>
            <label>Email Address</label>
            <strong>
              {currentUser?.email || "Not available"}
            </strong>
          </div>

          <div>
            <label>Account Role</label>
            <strong>{displayRole}</strong>
          </div>

          <div>
            <label>Account Status</label>
            <strong className="settings-active">
              <span className="status-dot" />
              Active
            </strong>
          </div>
        </div>
      </div>

      <div className="table-card settings-card">
        <div className="settings-section-heading">
          <div className="settings-icon">
            <Gauge size={22} />
          </div>

          <div>
            <h3>Application Information</h3>
            <p>Platform details and system status</p>
          </div>
        </div>

        <div className="settings-details">
          <div>
            <label>Application</label>
            <strong>IntelliMaint</strong>
          </div>

          <div>
            <label>Platform</label>
            <strong>AI Asset Management</strong>
          </div>

          <div>
            <label>Version</label>
            <strong>1.0.0</strong>
          </div>

          <div>
            <label>System Status</label>
            <strong className="settings-active">
              <span className="status-dot" />
              Operational
            </strong>
          </div>
        </div>
      </div>

      <div className="table-card settings-card">
        <div className="settings-section-heading">
          <div className="settings-icon">
            <ShieldCheck size={22} />
          </div>

          <div>
            <h3>Security</h3>
            <p>Your account authentication information</p>
          </div>
        </div>

        <div className="settings-details">
          <div>
            <label>Authentication</label>
            <strong>JWT Authentication</strong>
          </div>

          <div>
            <label>Session Status</label>
            <strong className="settings-active">
              Authenticated
            </strong>
          </div>
        </div>
      </div>

      <div className="table-card settings-card settings-logout-card">
        <div>
          <h3>Sign Out</h3>
          <p>
            Sign out of your IntelliMaint account on this device.
          </p>
        </div>

        <button
          className="settings-logout-button"
          onClick={handleLogout}
        >
          <LogOut size={16} />
          Logout
        </button>
      </div>
    </div>
  );

  // --------------------------------------------------
  // MAIN UI
  // --------------------------------------------------

  return (
    <div className="app-container">
      {/* SIDEBAR */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Gauge size={25} />
          </div>

          <div>
            <h2>IntelliMaint</h2>
            <span>ASSET INTELLIGENCE</span>
          </div>
        </div>

        <p className="menu-label">WORKSPACE</p>

        <nav>
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.name}
                className={`nav-item ${
                  activePage === item.name ? "active" : ""
                }`}
                onClick={() => handleNavigation(item.name)}
              >
                <Icon size={19} />
                <span>{item.name}</span>
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <button
            className={`nav-item ${
              activePage === "Settings" ? "active" : ""
            }`}
            onClick={() => handleNavigation("Settings")}
          >
            <Settings size={19} />
            <span>Settings</span>
          </button>

          <div className="user-profile">
            <div className="avatar">{userInitial}</div>

            <div>
              <strong>{displayRole}</strong>
              <span>{displayName}</span>
            </div>

            <ChevronDown size={16} />
          </div>
        </div>
      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">
        {/* TOPBAR */}
        <header className="topbar">
          <div className="breadcrumb">
            <span>Workspace</span>
            <span>/</span>
            <strong>{activePage}</strong>
          </div>

          <div className="topbar-right">
            <div className="system-status">
              <span className="status-dot"></span>
              System Operational
            </div>

            <div className="notification-wrapper">
              <button
                className="notification-button"
                onClick={() =>
                  setShowNotificationPanel((previous) => !previous)
                }
                aria-label="View notifications"
              >
                <Bell size={19} />

                {activeAlerts.length > 0 && (
                  <span className="notification-count">
                    {activeAlerts.length > 9
                      ? "9+"
                      : activeAlerts.length}
                  </span>
                )}
              </button>

              {showNotificationPanel && (
                <div className="notification-panel">
                  <div className="notification-panel-header">
                    <strong>Notifications</strong>

                    <button
                      type="button"
                      aria-label="Close notifications"
                      onClick={() =>
                        setShowNotificationPanel(false)
                      }
                    >
                      <X size={17} />
                    </button>
                  </div>

                  {alertsLoading ? (
                    <p className="notification-empty">
                      Loading notifications...
                    </p>
                  ) : alertsError ? (
                    <p className="notification-empty">
                      {alertsError}
                    </p>
                  ) : activeAlerts.length === 0 ? (
                    <p className="notification-empty">
                      <CheckCircle2 size={20} />
                      No active maintenance alerts.
                    </p>
                  ) : (
                    <div className="notification-list">
                      {activeAlerts.map((item) => (
                        <button
                          type="button"
                          className="notification-item"
                          key={item.id}
                          onClick={() =>
                            handleNavigation("Maintenance Alerts")
                          }
                        >
                          <AlertTriangle size={18} />

                          <span>
                            <strong>
                              {item.asset_name || `Asset ${item.asset_id}`}
                            </strong>

                            <small>
                              {item.risk_level || "Unknown"} risk ·{" "}
                              {item.message ||
                                "Maintenance inspection required"}
                            </small>
                          </span>
                        </button>
                      ))}
                    </div>
                  )}

                  <button
                    className="notification-view-all"
                    onClick={() =>
                      handleNavigation("Maintenance Alerts")
                    }
                  >
                    View all alerts
                  </button>
                </div>
              )}
            </div>

            <div className="avatar">{userInitial}</div>
          </div>
        </header>

        {/* PAGE CONTENT */}
        <section className="page-content">
          {/* PAGE HEADING */}
          <div className="page-heading">
            <div>
              <p className="eyebrow">
                ASSET MANAGEMENT PLATFORM
              </p>

              <h1>{activePage}</h1>

              <p className="subtitle">
                {activePage === "Dashboard" &&
                  "Monitor equipment health and manage maintenance operations."}

                {activePage === "Assets" &&
                  "Register, monitor and manage your industrial equipment."}

                {activePage === "AI Predictions" &&
                  "Analyze sensor readings and predict potential equipment failures."}

                {activePage === "Maintenance Alerts" &&
                  "Monitor equipment risks and recommended maintenance actions."}

                {activePage === "Work Orders" &&
                  "Create, assign and track maintenance activities."}

                {activePage === "Settings" &&
                  "Manage your account information and application settings."}
              </p>
            </div>

            {activePage === "Assets" && (
              <button
                className="primary-button"
                onClick={() => {
                  setShowAssetForm(!showAssetForm);
                  setAssetSubmitError("");
                }}
              >
                <Plus size={18} />
                Add New Asset
              </button>
            )}

            {activePage === "Work Orders" && (
              <button
                className="primary-button"
                onClick={() => {
                  setShowWorkOrderForm(!showWorkOrderForm);
                  setWorkOrderSubmitError("");
                }}
              >
                <Plus size={18} />
                Create Work Order
              </button>
            )}
          </div>

          {/* DASHBOARD */}
          {activePage === "Dashboard" && (
            <>
              {dashboardError && (
                <p className="login-error">{dashboardError}</p>
              )}

              {/* DASHBOARD STATS */}
              <div className="stats-grid">
                <div className="stat-card">
                  <div className="stat-top">
                    <span>Total Assets</span>
                    <Boxes size={20} />
                  </div>

                  <h2>
                    {dataLoading ? "..." : stats.totalAssets}
                  </h2>

                  <p>Registered equipment</p>
                </div>

                <div className="stat-card">
                  <div className="stat-top">
                    <span>Average Health</span>
                    <Gauge size={20} />
                  </div>

                  <h2>
                    {dataLoading
                      ? "..."
                      : `${stats.averageHealth}%`}
                  </h2>

                  <p>Based on latest predictions</p>
                </div>

                <div className="stat-card">
                  <div className="stat-top">
                    <span>Active Alerts</span>
                    <AlertTriangle size={20} />
                  </div>

                  <h2>
                    {dataLoading ? "..." : stats.activeAlerts}
                  </h2>

                  <p>Require maintenance attention</p>
                </div>

                <div className="stat-card">
                  <div className="stat-top">
                    <span>Work Orders</span>
                    <ClipboardList size={20} />
                  </div>

                  <h2>
                    {dataLoading ? "..." : stats.workOrders}
                  </h2>

                  <p>Maintenance tasks recorded</p>
                </div>
              </div>

              {/* ASSET HEALTH OVERVIEW */}
              <div className="section-heading">
                <div>
                  <h2>Asset Health Overview</h2>
                  <p>Latest equipment monitoring information</p>
                </div>

                <button
                  className="secondary-button"
                  onClick={() => handleNavigation("Assets")}
                >
                  <Search size={16} />
                  View Assets
                </button>
              </div>

              {/* ASSET HEALTH DISTRIBUTION */}
              <div className="table-card">
                <div className="table-header">
                  <div>
                    <h3>Asset Health Distribution</h3>
                    <span>
                      Equipment grouped by predicted health score
                    </span>
                  </div>

                  <Gauge size={24} />
                </div>

                {dataLoading ? (
                  <p>Loading health distribution...</p>
                ) : (
                  <div className="health-distribution">
                    {[
                      {
                        label: "Good",
                        value: healthDistribution.good,
                        color: "#16a34a",
                      },
                      {
                        label: "Watch",
                        value: healthDistribution.watch,
                        color: "#eab308",
                      },
                      {
                        label: "Critical",
                        value: healthDistribution.critical,
                        color: "#dc2626",
                      },
                      {
                        label: "No Prediction",
                        value: healthDistribution.no_prediction,
                        color: "#64748b",
                      },
                    ].map((item) => {
                      const total =
                        healthDistribution.good +
                        healthDistribution.watch +
                        healthDistribution.critical +
                        healthDistribution.no_prediction;

                      const percentage =
                        total > 0
                          ? (item.value / total) * 100
                          : 0;

                      return (
                        <div
                          key={item.label}
                          className="health-distribution-item"
                        >
                          <div className="health-distribution-label">
                            <strong>{item.label}</strong>
                            <span>{item.value} assets</span>
                          </div>

                          <div className="health-distribution-track">
                            <div
                              className="health-distribution-fill"
                              style={{
                                width: `${percentage}%`,
                                backgroundColor: item.color,
                              }}
                            />
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>

              {renderAssetsTable()}

              {/* MAINTENANCE OVERVIEW */}
              <div className="section-heading">
                <div>
                  <h2>Maintenance Overview</h2>
                  <p>Alerts and maintenance activity</p>
                </div>
              </div>

              {renderAlertsTable()}
              {renderWorkOrdersTable()}

              {/* ASSET HEALTH TREND CHART */}
              <div className="table-card">
                <div className="table-header">
                  <div>
                    <h3>Asset Health Trend Chart</h3>
                    <span>
                      Equipment health score changes over prediction history
                    </span>
                  </div>

                  <TrendingUp size={24} />
                </div>

                {dataLoading ? (
                  <p>Loading health chart...</p>
                ) : healthChartData.length === 0 ? (
                  <p>No health trend data available.</p>
                ) : (
                  <div style={{ width: "100%", height: 320 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart
                        data={healthChartData}
                        margin={{
                          top: 10,
                          right: 25,
                          left: 5,
                          bottom: 10,
                        }}
                      >
                        <CartesianGrid strokeDasharray="3 3" />

                        <XAxis
                          dataKey="prediction_id"
                          label={{
                            value: "Prediction ID",
                            position: "insideBottom",
                            offset: -5,
                          }}
                        />

                        <YAxis
                          domain={[0, 100]}
                          label={{
                            value: "Health Score (%)",
                            angle: -90,
                            position: "insideLeft",
                          }}
                        />

                        <Tooltip
                          labelFormatter={(value) =>
                            `Prediction ID: ${value}`
                          }
                          formatter={(value) => [
                            `${Number(value).toFixed(1)}%`,
                            "Health Score",
                          ]}
                        />

                        <Legend />

                        <Line
                          type="monotone"
                          dataKey="health_score"
                          name="Asset Health"
                          stroke="#2563eb"
                          strokeWidth={2}
                          dot={{ r: 3 }}
                          activeDot={{ r: 6 }}
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </div>

              {/* HEALTH TREND */}
              <div className="table-card">
                <div className="table-header">
                  <div>
                    <h3>Asset Health Trend</h3>
                    <span>
                      Recent prediction records and health scores
                    </span>
                  </div>

                  <TrendingUp size={24} />
                </div>

                {dataLoading ? (
                  <p>Loading health trend...</p>
                ) : healthTrend.length === 0 ? (
                  <p>No health trend data available.</p>
                ) : (
                  <div style={{ overflowX: "auto" }}>
                    <table>
                      <thead>
                        <tr>
                          <th>Prediction ID</th>
                          <th>Asset</th>
                          <th>Health Score</th>
                          <th>Prediction Date</th>
                        </tr>
                      </thead>

                      <tbody>
                        {healthTrend.map((item) => (
                          <tr key={item.prediction_id}>
                            <td>{item.prediction_id}</td>

                            <td>
                              {item.asset_name ||
                                `Asset ${item.asset_id}`}
                            </td>

                            <td>
                              {item.health_score != null
                                ? `${Number(item.health_score).toFixed(1)}%`
                                : "N/A"}
                            </td>

                            <td>
                              {item.recorded_at
                                ? new Date(
                                    item.recorded_at
                                  ).toLocaleString()
                                : "N/A"}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>

              {/* UPCOMING PREDICTED FAILURES */}
              <div className="table-card">
                <div className="table-header">
                  <div>
                    <h3>Upcoming Predicted Failures</h3>
                    <span>
                      Assets with elevated failure probability
                    </span>
                  </div>

                  <AlertTriangle size={24} />
                </div>

                {dataLoading ? (
                  <p>Loading predicted failures...</p>
                ) : upcomingFailures.length === 0 ? (
                  <p>No upcoming failures detected.</p>
                ) : (
                  <div style={{ overflowX: "auto" }}>
                    <table>
                      <thead>
                        <tr>
                          <th>Asset</th>
                          <th>Failure Probability</th>
                          <th>Health Score</th>
                          <th>Remaining Useful Life</th>
                          <th>Risk Level</th>
                        </tr>
                      </thead>

                      <tbody>
                        {upcomingFailures.map((item) => (
                          <tr key={item.asset_id}>
                            <td>
                              {item.asset_name ||
                                `Asset ${item.asset_id}`}
                            </td>

                            <td>
                              {item.failure_probability != null
                                ? `${(
                                    Number(item.failure_probability) * 100
                                  ).toFixed(1)}%`
                                : "N/A"}
                            </td>

                            <td>
                              {item.health_score != null
                                ? `${Number(item.health_score).toFixed(1)}%`
                                : "N/A"}
                            </td>

                            <td>
                              {item.remaining_useful_life_hours != null
                                ? `${Number(
                                    item.remaining_useful_life_hours
                                  ).toLocaleString()} hours / ${
                                    item.remaining_useful_life_days != null
                                      ? `${Number(
                                          item.remaining_useful_life_days
                                        ).toFixed(1)} days`
                                      : "Days unavailable"
                                  }`
                                : "Not calculated"}
                            </td>

                            <td>
                              {item.risk_level || "N/A"}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>

              {/* OPEN WORK ORDERS SUMMARY */}
              <div className="table-card">
                <div className="table-header">
                  <div>
                    <h3>Open Work Orders Summary</h3>
                    <span>
                      Pending and in-progress maintenance tasks
                    </span>
                  </div>

                  <ClipboardList size={24} />
                </div>

                {dataLoading ? (
                  <p>Loading open work orders...</p>
                ) : openDashboardOrders.length === 0 ? (
                  <p>No open work orders available.</p>
                ) : (
                  <div style={{ overflowX: "auto" }}>
                    <table>
                      <thead>
                        <tr>
                          <th>Work Order ID</th>
                          <th>Title</th>
                          <th>Asset</th>
                          <th>Priority</th>
                          <th>Status</th>
                          <th>Created At</th>
                        </tr>
                      </thead>

                      <tbody>
                        {openDashboardOrders.map((order) => (
                          <tr key={order.id}>
                            <td>{order.id}</td>
                            <td>{order.title}</td>
                            <td>
                              {order.asset_name ||
                                `Asset ${order.asset_id}`}
                            </td>
                            <td>{order.priority}</td>
                            <td>{order.status}</td>
                            <td>
                              {order.created_at
                                ? new Date(
                                    order.created_at
                                  ).toLocaleString()
                                : "N/A"}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            </>
          )}

          {/* ASSETS */}
          {activePage === "Assets" && (
            <>
              {showAssetForm && renderAssetForm()}
              {renderAssetsTable()}
            </>
          )}

          {/* AI PREDICTIONS */}
          {activePage === "AI Predictions" && (
            <>
              <div className="table-card form-card">
                <div className="table-header">
                  <div>
                    <h3>AI Asset Health Prediction</h3>
                    <span>
                      Enter sensor readings to analyze equipment health.
                    </span>
                  </div>

                  <Activity size={25} />
                </div>

                <form onSubmit={handleGeneratePrediction}>
                  <label>Select Asset</label>

                  <select
                    required
                    value={selectedAssetId}
                    onChange={(e) => {
                      setSelectedAssetId(e.target.value);
                      setPredictionResult(null);
                      setPredictionError("");
                    }}
                  >
                    <option value="">Choose an asset</option>

                    {assets.map((asset) => (
                      <option key={asset.id} value={asset.id}>
                        {asset.name}
                      </option>
                    ))}
                  </select>

                  {Object.keys(sensorReadings).map((field) => (
                    <div key={field}>
                      <label>
                        {field.replace("_", " ").toUpperCase()}
                      </label>

                      <input
                        type="number"
                        step="any"
                        required
                        min="0"
                        value={sensorReadings[field]}
                        onChange={(e) =>
                          setSensorReadings({
                            ...sensorReadings,
                            [field]: e.target.value,
                          })
                        }
                        placeholder={`Enter ${field.replace(
                          "_",
                          " "
                        )}`}
                      />
                    </div>
                  ))}

                  {predictionError && (
                    <p className="login-error">
                      {predictionError}
                    </p>
                  )}

                  <button
                    type="submit"
                    className="primary-button"
                    disabled={predictionLoading}
                  >
                    <Activity size={17} />

                    {predictionLoading
                      ? "Analyzing..."
                      : "Generate AI Prediction"}
                  </button>
                </form>
              </div>

              {predictionResult && (
                <div className="table-card">
                  <h3>Prediction Results</h3>

                  <div className="stats-grid">
                    <div className="stat-card">
                      <div className="stat-top">
                        <span>Health Score</span>
                        <ShieldCheck size={20} />
                      </div>

                      <h2>{predictionResult.health_score}%</h2>
                      <p>Predicted equipment health</p>
                    </div>

                    <div className="stat-card">
                      <div className="stat-top">
                        <span>Failure Probability</span>
                        <TrendingUp size={20} />
                      </div>

                      <h2>
                        {(
                          predictionResult.failure_probability * 100
                        ).toFixed(1)}%
                      </h2>

                      <p>Estimated failure probability</p>
                    </div>

                    <div className="stat-card">
                      <div className="stat-top">
                        <span>Risk Level</span>
                        <AlertTriangle size={20} />
                      </div>

                      <h2>
                        {predictionResult.risk_level?.toUpperCase()}
                      </h2>

                      <p>Model risk classification</p>
                    </div>
                  </div>

                 <p className="subtitle">
  Results are generated using the current predictive model.
</p>

<div className="table-card" style={{ marginTop: "20px" }}>
  <h3>
    <Sparkles size={20} style={{ marginRight: "8px" }} />
    AI Maintenance Recommendation
  </h3>

  <p style={{ lineHeight: "1.8", whiteSpace: "pre-line" }}>
    {predictionResult.maintenance_recommendation ||
      "No maintenance recommendation is available."}
  </p>
</div>
                </div>
              )}

              <div className="section-heading">
                <div>
                  <h2>Latest Asset Predictions</h2>
                  <p>
                    Most recent prediction for each registered asset
                  </p>
                </div>
              </div>

              {renderAssetsTable()}
            </>
          )}

          {/* MAINTENANCE ALERTS */}
          {activePage === "Maintenance Alerts" && (
            <>
              <div className="stats-grid">
                <div className="stat-card">
                  <div className="stat-top">
                    <span>Active Alerts</span>
                    <Bell size={20} />
                  </div>

                  <h2>
                    {alertsLoading ? "..." : activeAlerts.length}
                  </h2>

                  <p>Current maintenance alerts</p>
                </div>

                <div className="stat-card">
                  <div className="stat-top">
                    <span>High Risk</span>
                    <AlertTriangle size={20} />
                  </div>

                  <h2>
                    {alertsLoading
                      ? "..."
                      : activeAlerts.filter(
                          (alert) =>
                            alert.risk_level?.toLowerCase() === "high"
                        ).length}
                  </h2>

                  <p>Assets with high predicted risk</p>
                </div>
              </div>

              {renderAlertsTable()}
            </>
          )}

          {/* WORK ORDERS */}
          {activePage === "Work Orders" && (
            <>
              {showWorkOrderForm && renderWorkOrderForm()}

              <div className="stats-grid">
                <div className="stat-card">
                  <div className="stat-top">
                    <span>Total Work Orders</span>
                    <ClipboardList size={20} />
                  </div>

                  <h2>
                    {workOrdersLoading
                      ? "..."
                      : workOrders.length}
                  </h2>

                  <p>Recorded maintenance tasks</p>
                </div>

                <div className="stat-card">
                  <div className="stat-top">
                    <span>Pending</span>
                    <Clock3 size={20} />
                  </div>

                  <h2>
                    {workOrdersLoading
                      ? "..."
                      : workOrders.filter(
                          (order) => order.status === "Pending"
                        ).length}
                  </h2>

                  <p>Tasks awaiting action</p>
                </div>

                <div className="stat-card">
                  <div className="stat-top">
                    <span>Completed</span>
                    <CheckCircle2 size={20} />
                  </div>

                  <h2>
                    {workOrdersLoading
                      ? "..."
                      : workOrders.filter(
                          (order) => order.status === "Completed"
                        ).length}
                  </h2>

                  <p>Completed maintenance tasks</p>
                </div>
              </div>

              {renderWorkOrdersTable()}
            </>
          )}
          {/* ADMIN USER APPROVALS */}
          {activePage === "User Approvals" && isAdmin && (
            <UserApprovals />
          )}

          {/* SETTINGS */}
          {activePage === "Settings" && renderSettings()}
        </section>
      </main>
    </div>
  );
}

export default App;


