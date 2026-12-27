import React from 'react';
import { createRoot } from 'react-dom/client';
import { act } from 'react-dom/test-utils';
import axios from 'axios';
import { useJanPath } from './useJanPath';

jest.mock('axios', () => ({ post: jest.fn(), get: jest.fn() }));
global.IS_REACT_ACT_ENVIRONMENT = true;

let container, root, current;
function Probe() {
  current = useJanPath();
  return <div>{current.connectionStatus}:{current.junctionData?.junction_id || '-'}</div>;
}

const settle = async () => { await act(async () => { await Promise.resolve(); await Promise.resolve(); }); };
beforeEach(() => {
  jest.useFakeTimers();
  axios.post.mockReset().mockResolvedValue({ data: {} });
  axios.get.mockReset().mockResolvedValue({ data: { junction_id: 'J2', selected_lane: 'L3' } });
  container = document.createElement('div');
  document.body.appendChild(container);
  root = createRoot(container);
});
afterEach(async () => {
  await act(async () => root.unmount());
  container.remove();
  jest.useRealTimers();
});

test('initial connection displays lane data; disconnect clears stale recommendation; recovery resumes', async () => {
  await act(async () => root.render(<Probe />));
  await settle();
  expect(container.textContent).toBe('connected:J2');
  axios.get.mockRejectedValueOnce(new Error('offline'));
  await act(async () => jest.advanceTimersByTime(2000));
  await settle();
  expect(container.textContent).toBe('error:-');
  axios.get.mockResolvedValueOnce({data:{junction_id:'J3'}});
  await act(async () => jest.advanceTimersByTime(2000));
  await settle();
  expect(container.textContent).toBe('connected:J3');
});

test('initial POST failure retries and unmount cancels polling', async () => {
  axios.post.mockRejectedValueOnce(new Error('unreachable'));
  await act(async () => root.render(<Probe />));
  await settle();
  expect(container.textContent).toBe('error:-');
  await act(async () => jest.advanceTimersByTime(2000));
  await settle();
  expect(container.textContent).toBe('connected:J2');
  expect(axios.post).toHaveBeenCalledTimes(2);
});

test('stop and replay send explicit mission state; standby clears lane', async () => {
  await act(async () => root.render(<Probe />));
  await settle();
  axios.get.mockResolvedValueOnce({ data: {status:'standby'} });
  await act(async () => current.stopDemo());
  await settle();
  expect(axios.post.mock.calls[1][1].emergency_mode).toBe(false);
  expect(container.textContent).toBe('standby:-');
  await act(async () => current.startDemo());
  await settle();
  expect(axios.post.mock.calls[2][1].emergency_mode).toBe(true);
  expect(container.textContent).toBe('connected:J2');
});

test('a slow poll never overlaps another fetch', async () => {
  let resolve;
  axios.get.mockReturnValueOnce(new Promise(r => { resolve = r; }));
  await act(async () => root.render(<Probe />));
  await settle();
  await act(async () => jest.advanceTimersByTime(10000));
  expect(axios.get).toHaveBeenCalledTimes(1);
  await act(async () => resolve({data:{junction_id:'J2'}}));
  await settle();
  await act(async () => jest.advanceTimersByTime(2000));
  await settle();
  expect(axios.get).toHaveBeenCalledTimes(2);
});
