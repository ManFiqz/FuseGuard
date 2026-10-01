import { useAudioPlayer } from 'expo-audio';
import { useEffect, useRef } from 'react';
import { AppState } from 'react-native';

import { useAuth } from '@/lib/auth-context';
import { getAlerts } from '@/lib/api';

const POLL_INTERVAL_MS = 20000;

// Renders nothing — runs in the background alongside the tabs so a sound can
// play for a newly-opened alert no matter which tab is currently active.
export function AlertSoundWatcher() {
  const { user } = useAuth();
  const player = useAudioPlayer(require('../../assets/sounds/alert.wav'));
  const knownIds = useRef<Set<string> | null>(null);

  useEffect(() => {
    if (!user) {
      knownIds.current = null;
      return;
    }

    let stopped = false;

    async function poll() {
      if (AppState.currentState !== 'active') return;
      try {
        const alerts = await getAlerts('open');
        const ids = new Set(alerts.map((a) => a.id));

        if (knownIds.current === null) {
          // First poll after login/app start — just establish the baseline,
          // don't play a sound retroactively for alerts that already existed.
          knownIds.current = ids;
          return;
        }

        const hasNew = alerts.some((a) => !knownIds.current!.has(a.id));
        knownIds.current = ids;

        if (hasNew && !stopped) {
          try {
            player.seekTo(0);
            player.play();
          } catch {
            // Playback failure shouldn't break polling.
          }
        }
      } catch {
        // Network/API hiccup — just try again on the next tick.
      }
    }

    poll();
    const interval = setInterval(poll, POLL_INTERVAL_MS);
    return () => {
      stopped = true;
      clearInterval(interval);
    };
  }, [user, player]);

  return null;
}
