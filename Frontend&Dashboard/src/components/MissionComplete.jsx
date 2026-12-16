import React from 'react';

export default function MissionComplete({ travelTime, onDismiss }) {
  return (
    <aside className="ops-card rounded-lg p-4" role="status" aria-label="Simulation complete">
      <h2 className="font-bold">Simulation complete</h2>
      {Number.isFinite(travelTime) && <p>Elapsed time: {travelTime} seconds</p>}
      <button type="button" onClick={onDismiss}>Dismiss</button>
    </aside>
  );
}
