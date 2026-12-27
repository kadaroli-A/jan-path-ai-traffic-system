import React from 'react';

const AIVisionPanel = ({ laneOccupancy = {}, isActive, occupancyMode }) => {
  const counts = Object.values(laneOccupancy);
  const known = counts.filter(Number.isFinite);
  const source = occupancyMode === 'simulated' ? 'SIMULATED COUNTS'
    : occupancyMode === 'video' ? 'VIDEO SAMPLE' : 'NO SOURCE';
  return (
    <div className="ai-vision-panel">
      <div className="ai-vision-header">
        <span className="ai-vision-title">OCCUPANCY INPUTS</span>
        <span className="ai-vision-live">{isActive ? source : 'STANDBY'}</span>
      </div>
      <div className="ai-vision-grid">
        <div className="ai-vision-item"><span>Known lane counts</span><div className="ai-vision-vehicle-count">{known.length}</div></div>
        <div className="ai-vision-item"><span>Unavailable counts</span><div className="ai-vision-vehicle-count">{counts.length - known.length}</div></div>
      </div>
      <div className="ai-vision-footer">
        <span>Vehicles in known lanes: {known.length ? known.reduce((sum, n) => sum + n, 0) : '—'}</span>
        <span>Detector confidence: not measured</span>
      </div>
    </div>
  );
};
export default AIVisionPanel;
