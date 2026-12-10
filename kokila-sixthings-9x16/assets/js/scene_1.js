// Scene 1 NIDRA: the approved Nidra test in the AC look. The scene code is shared with the style tests.
import { startNidra } from "./nidra-scene.js";
export function start() { startNidra("AC", { shift: 0.43, dur: window.__scene.dur, cardEnd: 2.41 }); }
