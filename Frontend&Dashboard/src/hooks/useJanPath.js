import { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import { API_BASE_URL, POLLING_INTERVAL, AMBULANCE_ID, INITIAL_AMBULANCE_DATA } from '../constants/config';

export const useJanPath = () => {
  const [junctionData, setJunctionData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [connectionStatus, setConnectionStatus] = useState('connecting');
  const [intent, setIntent] = useState({ active: true, sequence: 0 });
  const changeMission = useCallback((active) => {
    setJunctionData(null);
    setLoading(true);
    setConnectionStatus('connecting');
    setIntent(previous => ({ active, sequence: previous.sequence + 1 }));
  }, []);
  const startDemo = useCallback(() => changeMission(true), [changeMission]);
  const stopDemo = useCallback(() => changeMission(false), [changeMission]);

  useEffect(() => {
    let disposed = false;
    let timer;
    let controller;
    let initialized = false;
    const poll = async () => {
      controller = new AbortController();
      const options = { timeout: 5000, signal: controller.signal };
      try {
        if (!initialized) {
          await axios.post(`${API_BASE_URL}/ambulance/update`, {
            ...INITIAL_AMBULANCE_DATA, emergency_mode: intent.active
          }, options);
          initialized = true;
        }
        const { data } = await axios.get(`${API_BASE_URL}/priority-junction/${AMBULANCE_ID}`, options);
        if (disposed) return;
        if (!data?.junction_id) {
          setJunctionData(null);
          setConnectionStatus('standby');
        } else {
          setJunctionData(data);
          setConnectionStatus('connected');
        }
        setError(null);
      } catch (err) {
        if (disposed) return;
        // An old green recommendation is unsafe and misleading after a disconnect.
        setJunctionData(null);
        setConnectionStatus('error');
        setError('Connection lost. Retrying automatically.');
      } finally {
        if (!disposed) {
          setLoading(false);
          timer = setTimeout(poll, POLLING_INTERVAL);
        }
      }
    };
    poll();
    return () => {
      disposed = true;
      clearTimeout(timer);
      controller?.abort();
    };
  }, [intent]);

  return { junctionData, loading, error, connectionStatus, startDemo, stopDemo };
};
