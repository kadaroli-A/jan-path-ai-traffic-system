import React, { useEffect } from 'react';

const MissionComplete = ({ travelTime, onDismiss }) => {
  useEffect(() => {
    const timer = setTimeout(() => {
      onDismiss();
    }, 5000);

    return () => clearTimeout(timer);
  }, [onDismiss]);

  return (
    <div className="mission-complete-overlay">
      <div className="mission-complete-card">
        <div className="mission-icon">✅</div>
        <h2 className="mission-title">MISSION COMPLETED</h2>
        <div className="mission-divider"></div>
        <div className="mission-stats">
          <div className="mission-stat">
            <span className="stat-label">Travel Time</span>
            <span className="stat-value">{travelTime}s</span>
          </div>
          <div className="mission-stat">
            <span className="stat-label">Traffic Signals</span>
            <span className="stat-value success">✅ RESTORED</span>
          </div>
          <div className="mission-stat">
            <span className="stat-label">Emergency Status</span>
            <span className="stat-value success">✅ RESOLVED</span>
          </div>
        </div>
        <div className="mission-auto-dismiss">
          Auto-dismissing in 5 seconds...
        </div>
      </div>
    </div>
  );
};

export default MissionComplete;
