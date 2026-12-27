import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import AIVisionPanel from './AIVisionPanel';
import LiveLaneVisualizer from './LiveLaneVisualizer';

test('simulated count is not actual detection; unavailable differs from zero', () => {
  const html = renderToStaticMarkup(<AIVisionPanel isActive occupancyMode="simulated" laneOccupancy={{L1:0,L2:null,L3:4}} />);
  expect(html).toContain('SIMULATED COUNTS');
  expect(html).toContain('Unavailable counts');
  expect(html).toContain('Vehicles in known lanes: 4');
  expect(html).not.toContain('Cars');
  expect(html).not.toContain('YOLOv8');
});
test('lane matrix shows unknown data and wrong direction explicitly', () => {
  const html = renderToStaticMarkup(<LiveLaneVisualizer occupancyMode="simulated" laneOccupancy={{L1:0,L2:null,L3:4}} selectedLane="L3" eligibleLaneIds={['L3']} />);
  expect(html).toContain('WRONG DIRECTION');
  expect(html).toContain('ROUTE COMPATIBLE');
  expect(html).toContain('NO COUNT');
});
