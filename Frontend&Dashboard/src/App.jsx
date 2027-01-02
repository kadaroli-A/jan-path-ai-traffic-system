import React from 'react';
import StatusBar from './components/StatusBar';
import Dashboard from './components/Dashboard';
import { useJanPath } from './hooks/useJanPath';

function App() {
  const { junctionData, loading, connectionStatus, startDemo, stopDemo } = useJanPath();

  return (
    <div className="app-container">
      <StatusBar 
        connectionStatus={connectionStatus} 
        junctionData={junctionData}
      />
      <div className="demo-toolbar">
        <span><strong>SIMULATION ONLY</strong> · Synthetic route · {junctionData?.occupancy_mode === 'video' ? 'Prerecorded YOLO counts' : junctionData?.occupancy_mode === 'simulated' ? 'Simulated counts' : 'Counts inactive'} · No real signal control</span>
        <div className="demo-actions">
          <button disabled={loading || connectionStatus === 'connected'} onClick={startDemo}>Start / replay</button>
          <button disabled={loading || connectionStatus !== 'connected'} onClick={stopDemo}>Stop simulation</button>
        </div>
      </div>
      <main className="main-content">
        <Dashboard 
          junctionData={junctionData}
          loading={loading}
          connectionStatus={connectionStatus}
        />
      </main>
    </div>
  );
}

export default App;
