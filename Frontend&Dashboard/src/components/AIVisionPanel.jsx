import React from 'react';

export default function AIVisionPanel({ laneOccupancy, isActive, occupancyMode }) {
  const counts = Object.entries(laneOccupancy || {});
  const source = occupancyMode === 'simulated' ? 'Simulated counts' :
    occupancyMode === 'video' ? 'Video sample' : 'Source unavailable';

  return (
    <section className="ops-card rounded-lg p-3" aria-label="Camera detection">
      <h2 className="font-bold">Camera detection</h2>
      <p>{!isActive ? 'Standby' : source}</p>
      {isActive && counts.length > 0 && (
        <ul>
          {counts.map(([lane, count]) => (
            <li key={lane}>{lane}: {Number.isFinite(count) ? `${count} vehicles` : 'Count unavailable'}</li>
          ))}
        </ul>
      )}
    </section>
  );
}
