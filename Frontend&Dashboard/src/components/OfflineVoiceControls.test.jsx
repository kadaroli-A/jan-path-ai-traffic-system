import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import OfflineVoiceControls from './OfflineVoiceControls';

test('offline voice controls only display for a configured active junction', () => {
  expect(renderToStaticMarkup(<OfflineVoiceControls enabled={false} junctionId="J2" />)).toBe('');
  expect(renderToStaticMarkup(<OfflineVoiceControls enabled junctionId={null} />)).toBe('');
  const html = renderToStaticMarkup(<OfflineVoiceControls enabled junctionId="J2" />);
  expect(html).toContain('Speak Tamil');
  expect(html).toContain('Speak Hindi');
  expect(html).toContain('Speak English');
  expect(html).toContain('Stop voice');
  expect(html).toContain('OFFLINE SYNTHETIC VOICE');
});
