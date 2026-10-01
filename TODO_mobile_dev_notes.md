# Mobile dev environment — notes for next session

1. **`API_BASE_URL` in `mobile/src/lib/api.ts` is a hardcoded LAN IP** and
   will break ("Could not reach the FuseGuard server") whenever the dev
   machine's Wi-Fi IP changes (reboot, sleep/wake, DHCP renewal, network
   switch). Already hit this once — fixed by manually updating the IP via
   `ipconfig`.

   Worth doing one of these properly at some point instead of re-editing
   the IP by hand every time:
   - Reserve a static IP for the dev machine in the router's DHCP settings, or
   - Switch `API_BASE_URL` to use the machine's mDNS hostname instead of a
     raw IP (e.g. `http://<pc-name>.local:5000`), if the network supports it.

2. **`expo-audio` needs to be installed** for the new alert-sound watcher
   (`mobile/src/components/alert-sound-watcher.tsx`) to work. Run from the
   `mobile` folder:
   ```
   npx expo install expo-audio
   ```
   Not yet confirmed whether this was run / whether the sound watcher and
   the room-detail breaker-history screen have been tested on-device.

None of these are blocking — just things to revisit.
