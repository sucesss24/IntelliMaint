
import { useEffect, useState } from "react";
import {
  Users,
  CheckCircle2,
  XCircle,
  RefreshCw,
  Clock,
  Mail,
  ShieldCheck,
} from "lucide-react";

import API from "../services/api";
import "./UserApprovals.css";

function UserApprovals() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [processingId, setProcessingId] = useState(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const loadPendingUsers = async () => {
    try {
      setLoading(true);
      setError("");
      setMessage("");

      const response = await API.get(
        "/api/auth/admin/pending-users"
      );

      const data = response.data;

      setUsers(
        Array.isArray(data)
          ? data
          : data.users || data.pending_users || []
      );
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load pending registrations."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPendingUsers();
  }, []);

  const handleApproval = async (userId, action) => {
    const actionLabel =
      action === "approve" ? "approve" : "reject";

    if (
      action === "reject" &&
      !window.confirm("Are you sure you want to reject this registration?")
    ) {
      return;
    }

    try {
      setProcessingId(userId);
      setError("");
      setMessage("");

      await API.patch(
        `/api/auth/admin/users/${userId}/${action}`
      );

      setMessage(
        action === "approve"
          ? "Technician approved successfully."
          : "Technician registration rejected."
      );

      await loadPendingUsers();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        `Unable to ${actionLabel} this registration.`
      );
    } finally {
      setProcessingId(null);
    }
  };

  return (
    <div className="approvals-page">
      <div className="approvals-heading">
        <div>
          <h2>Technician Registrations</h2>
          <p>
            Review and manage new technician account requests.
          </p>
        </div>

        <button
          className="approval-refresh"
          onClick={loadPendingUsers}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      <div className="approval-summary">
        <div className="approval-summary-icon">
          <Users size={23} />
        </div>

        <div>
          <span>Pending Registrations</span>
          <h2>{loading ? "..." : users.length}</h2>
        </div>
      </div>

      {message && (
        <div className="approval-message success">
          <CheckCircle2 size={18} />
          {message}
        </div>
      )}

      {error && (
        <div className="approval-message error">
          <XCircle size={18} />
          {error}
        </div>
      )}

      <div className="approval-table-card">
        <div className="approval-table-heading">
          <div>
            <h3>Pending Accounts</h3>
            <p>Only approved accounts can access the system.</p>
          </div>
          <Clock size={20} />
        </div>

        {loading ? (
          <div className="approval-empty">
            Loading registrations...
          </div>
        ) : users.length === 0 ? (
          <div className="approval-empty">
            <ShieldCheck size={38} />
            <h3>No Pending Registrations</h3>
            <p>All technician registration requests have been reviewed.</p>
          </div>
        ) : (
          <div className="approval-table-wrapper">
            <table className="approval-table">
              <thead>
                <tr>
                  <th>Technician</th>
                  <th>Email</th>
                  <th>Role</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>

              <tbody>
                {users.map((user) => (
                  <tr key={user.id}>
                    <td>
                      <div className="approval-user">
                        <div className="approval-avatar">
                          {(user.username || "T")
                            .charAt(0)
                            .toUpperCase()}
                        </div>
                        <strong>{user.username}</strong>
                      </div>
                    </td>

                    <td>
                      <span className="approval-email">
                        <Mail size={14} />
                        {user.email}
                      </span>
                    </td>

                    <td>{user.role}</td>

                    <td>
                      <span className="pending-status">
                        Pending
                      </span>
                    </td>

                    <td>
                      <div className="approval-actions">
                        <button
                          className="approve-button"
                          disabled={processingId !== null}
                          onClick={() =>
                            handleApproval(user.id, "approve")
                          }
                        >
                          <CheckCircle2 size={15} />
                          {processingId === user.id
                            ? "Processing..."
                            : "Approve"}
                        </button>

                        <button
                          className="reject-button"
                          disabled={processingId !== null}
                          onClick={() =>
                            handleApproval(user.id, "reject")
                          }
                        >
                          <XCircle size={15} />
                          Reject
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

export default UserApprovals;
