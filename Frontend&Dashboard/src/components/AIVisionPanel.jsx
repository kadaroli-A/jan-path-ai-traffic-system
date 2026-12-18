import React from 'react';

const AIVisionPanel = ({ laneOccupancy, isActive, occupancyMode }) => {
  // Calculate total vehicles detected across all lanes
  const totalVehicles = laneOccupancy
    ? Object.values(laneOccupancy).filter(Number.isFinite).reduce((sum, count) => sum + count, 0)
    : 0;

  // Classify vehicles by count (simulated classification based on typical traffic patterns)
  // In production, this would come from YOLO classification results
  const classifyVehicles = () => {
    if (!laneOccupancy || totalVehicles === 0) {
      return { cars: 0, bus: 0, truck: 0, bike: 0 };
    }

    // Estimate distribution based on typical traffic patterns
    // Real YOLO data would provide actual classification
    const cars = Math.floor(totalVehicles * 0.65);  // ~65% cars
    const bus = Math.floor(totalVehicles * 0.10);   // ~10% buses
    const truck = Math.floor(totalVehicles * 0.15); // ~15% trucks
    const bike = totalVehicles - cars - bus - truck; // remaining are bikes

    return { cars, bus, truck, bike };
  };

  const vehicles = classifyVehicles();

  // Calculate average confidence (YOLO typically provides this)
  // In production, this would be the actual average confidence from YOLO detections

  return (
    <div className="ai-vision-panel">
      {/* Header */}
      <div className="ai-vision-header">
        <div className="ai-vision-title-container">
          <span className="ai-vision-icon">👁️</span>
          <span className="ai-vision-title">AI VISION</span>
        </div>
        <div className="ai-vision-status-container">
          {isActive && totalVehicles > 0 ? (
            <>
              <span className="ai-vision-model">YOLOv8</span>
              <span className="ai-vision-live">{occupancyMode === "simulated" ? "SIMULATED" : occupancyMode === "video" ? "VIDEO SAMPLE" : "SOURCE UNAVAILABLE"}</span>
            </>
          ) : (
            <span className="ai-vision-standby">STANDBY</span>
          )}
        </div>
      </div>

      {/* Detection Grid */}
      <div className="ai-vision-grid">
        {/* Cars */}
        <div className="ai-vision-item">
          <div className="ai-vision-item-header">
            <span className="ai-vision-vehicle-icon">🚗</span>
            <span className="ai-vision-vehicle-label">Cars</span>
          </div>
          <div className="ai-vision-vehicle-count">
            {vehicles.cars}
          </div>
        </div>

        {/* Bus */}
        <div className="ai-vision-item">
          <div className="ai-vision-item-header">
            <span className="ai-vision-vehicle-icon">🚌</span>
            <span className="ai-vision-vehicle-label">Bus</span>
          </div>
          <div className="ai-vision-vehicle-count">
            {vehicles.bus}
          </div>
        </div>

        {/* Truck */}
        <div className="ai-vision-item">
          <div className="ai-vision-item-header">
            <span className="ai-vision-vehicle-icon">🚚</span>
            <span className="ai-vision-vehicle-label">Truck</span>
          </div>
          <div className="ai-vision-vehicle-count">
            {vehicles.truck}
          </div>
        </div>

        {/* Bike */}
        <div className="ai-vision-item">
          <div className="ai-vision-item-header">
            <span className="ai-vision-vehicle-icon">🏍️</span>
            <span className="ai-vision-vehicle-label">Bike</span>
          </div>
          <div className="ai-vision-vehicle-count">
            {vehicles.bike}
          </div>
        </div>
      </div>

      {/* Confidence and Total */}
      <div className="ai-vision-footer">
        <div className="ai-vision-metric">
          <span className="ai-vision-metric-label">Confidence</span>
          <span className="ai-vision-metric-value confidence">
            {occupancyMode === "simulated" ? "Demo estimate" : "Not measured"}
          </span>
        </div>
        <div className="ai-vision-divider"></div>
        <div className="ai-vision-metric">
          <span className="ai-vision-metric-label">Total Detected</span>
          <span className="ai-vision-metric-value total">
            {totalVehicles}
          </span>
        </div>
      </div>
    </div>
  );
};

export default AIVisionPanel;
