# Breakpoints

Proposal. What blocks it today: `UIDeviceFamily = [1]` in the built Info.plist (no `TARGETED_DEVICE_FAMILY` in the
project), and `apps/mobile/src/constants/layout.ts`, which reads the window size once.
